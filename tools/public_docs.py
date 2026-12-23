"""Build the reference and release history separately from Windows setup."""
import html
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

API = 'https://api.github.com/repos/rkclayton/agent_b'
FILES = ('README.md', 'SECURITY.md', 'docs/BEHAVIOUR.md', 'LICENSE')
TEMPLATE = Path(__file__).with_name('reference.html')


def get(url):
    with urlopen(Request(url, headers={'User-Agent': 'agent_b-site/1.0'}), timeout=15) as r:
        data = r.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError('Document too large')
        return data.decode('utf-8-sig')


def clean(text):
    # Never render upstream HTML, links or images.
    text = re.sub(r'!?\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'https?://\S+', '', text)
    text = text.replace('**', '').replace(chr(96), '').strip()
    text = re.sub(r'(?<![\w/\\.-])[Aa]gent_b(?![\w\\/-]|\.\w)', 'Agent_b', text)
    return html.escape(text)


def section(doc, heading):
    return doc.split('## ' + heading + '\n', 1)[1].split('\n## ', 1)[0].strip()


def generate(docs, release, recent):
    readme, security, behaviour, license_text = (docs[name] for name in FILES)
    steps = re.findall(r'^\d+\. (.+)', section(readme, 'Install and first run'), re.M)
    if len(steps) < 2 or not any(a['name'] == 'Agent_b-setup.exe' for a in release['assets']):
        raise ValueError('Missing setup instructions or installer')
    warning = security.split('\n\n')[1]
    access = section(security, 'Workspace and shell boundary').split('\n\n')[0]
    approval = section(security, 'Approval and unattended runs').split('\n\n')[0]
    rows = []
    for line in behaviour.splitlines():
        if line.startswith('| '):
            cells = [v.strip() for v in line.strip('|').split('|')]
            if cells[0].startswith(('A run sends its next request', 'A saved job runs', 'A run delegates',
                                    'The update check is on', 'Diagnostics or maintenance is due')):
                rows.append(f'<details><summary>{clean(cells[0])}</summary><p>{clean(cells[1])}</p></details>')
    if len(rows) < 3 or not license_text.startswith('# PolyForm Noncommercial'):
        raise ValueError('Unexpected public document structure')
    parts = dict(security=''.join(f'<p>{clean(x)}</p>' for x in (warning, access, approval)),
                 network='\n'.join(rows))
    template = TEMPLATE.read_text(encoding='utf8')
    reference = re.sub(r'\{\{(\w+)\}\}', lambda m: parts[m[1]], template)
    versions, entries, seen = [], [], set()
    for item in [release, *recent]:
        tag = item['tag_name']
        if item.get('draft') or item.get('prerelease') or tag in seen:
            continue
        if not re.fullmatch(r'v?\d+(?:\.\d+){2,3}', tag):
            continue
        notes = [clean(x.lstrip('-*# ')) for x in (item.get('body') or '').splitlines()]
        if not any(notes):
            continue
        seen.add(tag)
        date = clean(item['published_at'][:10])
        versions.append(f'<a href="/releases/#{tag}">{tag}</a>')
        lines = ''.join(f'<li>{note}</li>' for note in notes if note)
        entries.append(f'<section id="{tag}"><h2>{tag}</h2><time datetime="{date}">{date}</time><ul>{lines}</ul></section>')
        if len(entries) == 6:
            break
    if release['tag_name'] not in seen:
        raise ValueError('The latest release has no usable notes')
    template = TEMPLATE.with_name('releases.html').read_text(encoding='utf8')
    page = template.replace('{{versions}}', '\n        '.join(versions)).replace('{{entries}}', '\n        '.join(entries))
    return {'reference/index.html': reference.encode(), 'releases/index.html': page.encode(),
            'license.txt': license_text.encode()}


def fetch():
    sha = json.loads(get(API + '/commits/main'))['sha']
    if not re.fullmatch('[a-f0-9]{40}', sha):
        raise ValueError('Bad commit ID')
    release = json.loads(get(API + '/releases/latest'))
    recent = json.loads(get(API + '/releases?per_page=12'))
    url = 'https://raw.githubusercontent.com/rkclayton/agent_b/' + sha + '/'
    return generate({name: get(url + name).replace('\r\n', '\n') for name in FILES}, release, recent)

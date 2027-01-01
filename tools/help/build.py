"""Build public/help from tools/help/articles. Standard library only; `shots` also needs Pillow.

  python tools/help/build.py          write the pages and the search index
  python tools/help/build.py shots    refresh screenshots from the newest capture folders first
  python tools/help/build.py check    fail if public/help is stale or a link is broken
"""
import html
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parents[1] / 'public'
OUT = PUBLIC / 'help'
SITE = 'https://agentb.app'
GROUPS = [
    ('Get started', 'install-windows choose-a-model first-chat pair-a-phone install-linux'),
    ('Models and accounts', 'connect-google connect-microsoft keys-and-sign-ins connectors add-a-model'),
    ('Everyday tasks', 'permissions run-as-administrator files-and-folders organize-chats schedules notifications skills memory '
                       'charts read-aloud use-your-phone'),
    ('Fix a problem', 'app-will-not-start model-problems phone-problems update-or-uninstall privacy-and-diagnostics'),
]
ORDER = [slug for _, slugs in GROUPS for slug in slugs.split()]
esc = html.escape


def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def inline(text):
    out = []
    for part in re.split(r'(`[^`]+`)', text):
        if part.startswith('`') and len(part) > 1:
            out.append(f'<code>{esc(part[1:-1])}</code>')
            continue
        part = esc(part, quote=False)
        part = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', part)
        out.append(re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', part))
    return ''.join(out)


def plain(text):
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return re.sub(r'\s+', ' ', re.sub(r'[*`>|]|^\s*(?:-|\d+\.)\s|-{3,}', ' ', text, flags=re.M)).strip()


def figure(name, shots, missing):
    shot = shots.get(name)
    if not shot or not (OUT / 'img' / f'{name}.webp').is_file():
        missing.append(name)
        return ''
    url = f'/help/img/{name}.webp'
    kind = ' class="phone"' if shot.get('phone') else ''
    return (f'<figure{kind}><a href="{url}"><img src="{url}" width="{shot["width"]}" height="{shot["height"]}" '
            f'loading="lazy" alt="{esc(shot["alt"])}"></a></figure>')


def blocks(text, shots, missing):
    """Render the small Markdown subset the articles use."""
    lines, out, i = text.split('\n'), [], 0

    def take(test):
        nonlocal i
        found = []
        while i < len(lines) and test(lines[i]):
            found.append(lines[i])
            i += 1
        return found

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith('```'):
            i += 1
            code = take(lambda s: not s.startswith('```'))
            i += 1
            out.append('<pre tabindex="0"><code>' + esc('\n'.join(code)) + '</code></pre>')
        elif m := re.match(r'(#{2,3}) (.+)', line):
            i += 1
            out.append(f'<h{len(m[1])} id="{slugify(m[2])}">{inline(m[2])}</h{len(m[1])}>')
        elif line.startswith('!shot '):
            i += 1
            out.append(figure(line[6:].strip(), shots, missing))
        elif line.startswith('> '):
            out.append('<blockquote><p>' + inline(' '.join(s[2:] for s in take(lambda s: s.startswith('> ')))) + '</p></blockquote>')
        elif line.startswith('|'):
            rows = [[c.strip() for c in s.strip('|').split('|')] for s in take(lambda s: s.startswith('|'))]
            head = ''.join(f'<th scope="col">{inline(c)}</th>' for c in rows[0])
            body = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in row) + '</tr>' for row in rows[2:])
            out.append(f'<div class="table" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
        elif m := re.match(r'(- |(\d+)\. )', line):
            ordered = bool(m[2])
            rows = take(lambda s: re.match(r'\d+\. ' if ordered else '- ', s))
            start = f' start="{m[2]}"' if ordered and m[2] != '1' else ''
            items = ''.join('<li>' + inline(re.sub(r'^(?:- |\d+\. )', '', s)) + '</li>' for s in rows)
            tag = 'ol' if ordered else 'ul'
            out.append(f'<{tag}{start}>{items}</{tag}>')
        else:
            out.append('<p>' + inline(' '.join(take(lambda s: s.strip() and not re.match(r'#{2,3} |> |\||```|!shot |- |\d+\. ', s)))) + '</p>')
    return '\n'.join(x for x in out if x)


def load(slug):
    head, body = (HERE / 'articles' / f'{slug}.md').read_text(encoding='utf8').replace('\r\n', '\n').split('\n\n', 1)
    article = dict(line.split(': ', 1) for line in head.split('\n'))
    return {**article, 'slug': slug, 'body': body.strip()}


def sidebar(articles, current=''):
    out = []
    for name, slugs in GROUPS:
        links = ''.join(f'<li><a href="/help/{s}/"{" aria-current=page" if s == current else ""}>'
                        f'{esc(articles[s]["title"])}</a></li>' for s in slugs.split())
        out.append(f'<h2>{name}</h2><ul>{links}</ul>')
    return ''.join(out)


SEARCH = '''<form class="help-search" role="search" action="/help/">
      <label for="help-q">Search help</label>
      <input id="help-q" name="q" type="search" autocomplete="off" placeholder="Try Gmail, phone or API key" aria-controls="help-results">
      <p id="help-count" role="status"></p>
      <ol id="help-results" hidden></ol>
    </form>'''


def page(path, title, desc, main):
    template = (HERE / 'page.html').read_text(encoding='utf8')
    values = {'url': SITE + path, 'path': path, 'title': esc(title), 'desc': esc(desc), 'main': main}
    return re.sub(r'\{\{(\w+)\}\}', lambda m: values[m[1]], template)


def render():
    shots = json.loads((HERE / 'shots.json').read_text(encoding='utf8'))
    articles = {slug: load(slug) for slug in ORDER}
    files, index, missing = {}, [], []
    for n, slug in enumerate(ORDER):
        a = articles[slug]
        body = blocks(a['body'], shots, missing)
        toc = ''.join(f'<li><a href="/help/{slug}/#{i}">{t}</a></li>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body))
        related = ''.join(f'<li><a href="/help/{s}/">{esc(articles[s]["title"])}</a></li>' for s in a['related'].split(', '))
        near = ''
        for word, k in (('Previous', n - 1), ('Next', n + 1)):
            if 0 <= k < len(ORDER):
                near += f'<a href="/help/{ORDER[k]}/"><span>{word}</span>{esc(articles[ORDER[k]]["title"])}</a>'
        group = next(name for name, slugs in GROUPS if slug in slugs.split())
        main = f'''<div class="help-layout">
    <div class="help-side">{SEARCH}
      <details class="help-menu" open><summary>All articles</summary><nav aria-label="Help articles">{sidebar(articles, slug)}</nav></details>
    </div>
    <article>
      <p class="crumb"><a href="/help/">Help</a> / {group}</p>
      <h1>{esc(a["title"])}</h1>
      <p class="lead">{esc(a["desc"])}</p>
      <p class="platforms">For {esc(a["on"])}</p>
      <nav class="toc" aria-label="On this page"><h2>On this page</h2><ul>{toc}</ul></nav>
      {body}
      <section class="related"><h2>Related</h2><ul>{related}</ul></section>
      <nav class="near" aria-label="More articles">{near}</nav>
    </article>
  </div>'''
        files[f'{slug}/index.html'] = page(f'/help/{slug}/', a['title'] + ' — Agent_b help', a['desc'], main)
        parts = re.split(r'^#{2,3} (.+)$', re.sub(r'^(?:!shot .*|```)$', '', a['body'], flags=re.M), flags=re.M)
        index.append({'t': a['title'], 'u': f'/help/{slug}/', 'k': a['keys'] + ' ' + a['on'], 'x': a['desc'] + ' ' + plain(parts[0])})
        for heading, text in zip(parts[1::2], parts[2::2]):
            index.append({'t': a['title'], 'h': plain(heading), 'u': f'/help/{slug}/#{slugify(heading)}', 'x': plain(text)})
    groups = ''.join('<section><h2>' + name + '</h2><ul>' + ''.join(
        f'<li><a href="/help/{s}/">{esc(articles[s]["title"])}</a><p>{esc(articles[s]["desc"])}</p></li>' for s in slugs.split())
        + '</ul></section>' for name, slugs in GROUPS)
    desc = 'Set up Agent_b, connect models and accounts, do everyday tasks and fix problems on Windows, Linux, Android and iPhone.'
    files['index.html'] = page('/help/', 'Agent_b help', desc,
                               f'<div class="help-home"><h1>How can we help?</h1>{SEARCH}<div class="help-groups">{groups}</div></div>')
    files['search.json'] = json.dumps(index, ensure_ascii=False, separators=(',', ':'))
    urls = ''.join(f'  <url><loc>{SITE}/help/{s + "/" if s else ""}</loc></url>\n' for s in ['', *ORDER])
    files['sitemap.xml'] = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                            + urls + '</urlset>\n')
    for name in ('help.css', 'help.js'):
        files[name] = (HERE / name).read_text(encoding='utf8')
    return files, missing


def check(files):
    problems = []
    for name, text in files.items():
        path = OUT / name
        if not path.is_file() or path.read_text(encoding='utf8') != text:
            problems.append(f'stale: help/{name}')
    ids = {f'/help/{n[:-10]}': set(re.findall(r'id="([^"]+)"', t)) for n, t in files.items() if n.endswith('index.html')}
    for name, text in files.items():
        if not name.endswith('.html'):
            continue
        for url in set(re.findall(r'(?:href|src)="(/[^"]*)"', text)):
            route, _, anchor = url.partition('#')
            route = route.split('?')[0]
            if route in ids:
                if anchor and anchor not in ids[route]:
                    problems.append(f'{name}: no section {url}')
            elif route not in ('/download/windows', '/download/windows-arm', '/pair') and not (PUBLIC / route.lstrip('/')).exists():
                problems.append(f'{name}: missing {url}')
    for entry in json.loads(files['search.json']):
        route, _, anchor = entry['u'].partition('#')
        if anchor and anchor not in ids[route]:
            problems.append(f'search: no section {entry["u"]}')
    return problems


def take_shots():
    from PIL import Image
    path = HERE / 'shots.json'
    shots = json.loads(path.read_text(encoding='utf8'))
    roots = {'pc': HERE.parents[2] / 'Agent_b', 'android': HERE.parents[2] / 'agent_b-android', 'iphone': Path('Z:/')}
    (OUT / 'img').mkdir(parents=True, exist_ok=True)
    for name, shot in shots.items():
        if shot['from'] == 'reviewed':
            # Published WebP files are committed. Only refresh the approved set on request.
            import os
            if not os.environ.get('AGENTB_APPROVED_SHOTS'):
                continue
            base = Path(os.environ['AGENTB_APPROVED_SHOTS']) / shot['request']
            found = [base / shot['batch'] / shot['file']]
            if not found[0].is_file():
                raise FileNotFoundError(found[0])
        else:
            base = roots[shot['from']] / 'captures' / 'website'
            found = sorted(base.glob('*/' + shot['file'])) if base.is_dir() else []
        if not found:
            print('no capture for', name)
            continue
        with Image.open(found[-1]) as source:
            image = source.convert('RGB')
        if 'crop' in shot:
            image = image.crop(shot['crop'])
        image.thumbnail((1440, 1800))
        image.save(OUT / 'img' / f'{name}.webp', 'WEBP', quality=88, method=6)
        scale = 2 if image.width > 760 or shot.get('phone') else 1
        shot.update(width=image.width // scale, height=image.height // scale, taken=found[-1].parent.name)
    path.write_text(json.dumps(shots, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'shots':
        take_shots()
    pages, waiting = render()
    if mode != 'check':
        for name, text in pages.items():
            target = OUT / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding='utf8', newline='\n')
    errors = check(pages)
    print(f'{len(ORDER)} articles. Waiting for screenshots: {", ".join(waiting) or "none"}')
    if errors:
        sys.exit('\n'.join(errors))

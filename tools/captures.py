import argparse
import hashlib
import html
import io
import json
import logging
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from urllib.request import Request, urlopen

from PIL import Image, ImageOps
if __package__:
    from . import public_docs
else:
    import public_docs

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
STATE = ROOT / '.git' / 'website-captures'
PLATFORMS = ('Windows', 'Android', 'iPhone')
PRIVATE = re.compile(
    r'(?i)(?:[a-z]:\s*[\\/]|\\users\\|/users/|@\s*[\w.-]+\.[a-z]{2,}|'
    r'localhost|(?:\d{1,3}\.){3}\d{1,3}|\b(?:bearer|sk-|ghp_|github_pat_|eyJ)[\w.-]{8,}|'
    r'\b(?:password|secret|token|api key|pairing code)\s*[:=]\s*\S+|'
    r'\b(?:qr code|scan to pair|private key)\b|[a-zA-Z0-9_-]{36,})')
EXT = {'.png', '.jpg', '.jpeg', '.webp'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tree(folder):
    return {p.relative_to(folder).as_posix(): digest(p.read_bytes())
            for p in folder.rglob('*') if p.is_file()}


def save(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2), encoding='utf8')
    tmp.replace(path)


def safe_file(path):
    return path.is_file() and not path.is_symlink() and not path.is_junction()


def read_batch(base):
    # Folder names vary across the three capture producers.
    folders = [p for p in base.iterdir() if p.is_dir() and not p.is_symlink()
               and not p.is_junction() and not p.name.startswith('.')]
    if not folders:
        return
    folder = max(folders, key=lambda p: p.stat().st_mtime_ns)
    index = folder / 'index.txt'
    if not safe_file(index):
        index = folder / 'README.md'
        if not safe_file(index):
            return
    files = [p for p in folder.iterdir() if p.suffix.lower() in EXT and safe_file(p)]
    if time.time() - max(p.stat().st_mtime for p in [index, *files]) < 30:
        return
    lines = index.read_text(encoding='utf-8-sig').splitlines()
    items = []
    for line in lines:
        if index.suffix == '.md':
            # A table row can link multiple resolutions of the same screen.
            cells = line.strip().strip('|').split('|')
            if len(cells) < 2 or not cells[0].strip() or PRIVATE.search(line):
                continue
            variants = [p for p in files if '(' + p.name + ')' in line and p.stat().st_size <= 32000000]
            if variants:
                chosen = max(variants, key=lambda p: p.stat().st_size)
                items.append((cells[0].strip()[:160], chosen.read_bytes()))
            continue
        for p in files:
            if not re.search(r'(?<![\w.-])' + re.escape(p.name) + r'(?![\w.-])', line, re.I):
                continue
            if p.stat().st_size > 32000000 or PRIVATE.search(line):
                logging.warning('Held an oversized or sensitive entry')
                continue
            desc = re.split(re.escape(p.name), line, flags=re.I)[-1].strip(' \t:|–—-[]()*`"')
            if not desc:
                desc = p.stem.replace('_', ' ').replace('-', ' ')
            items.append((desc[:160], p.read_bytes()))
    return items


def prepare(items, directory, platform):
    gallery = []
    for desc, data in items:
        with Image.open(io.BytesIO(data)) as source:
            if source.format not in ('PNG', 'JPEG', 'WEBP') or source.width * source.height > 24000000:
                continue
            img = ImageOps.exif_transpose(source).convert('RGB')
            img.thumbnail((2560, 2880), Image.Resampling.LANCZOS)
            img.info.clear()
        with tempfile.TemporaryDirectory() as tmp:
            test = Path(tmp) / 'check.png'
            img.save(test)
            text = subprocess.check_output(['powershell.exe', '-NoProfile', '-File',
                str(ROOT / 'tools/ocr.ps1'), str(test)], timeout=45,
                creationflags=subprocess.CREATE_NO_WINDOW).decode('utf8')
        if not text.strip() or PRIVATE.search(text):
            logging.warning('%s image held after local text check', platform)
            continue
        buf = io.BytesIO()
        img.save(buf, 'WEBP', quality=92, method=5)
        blob = buf.getvalue()
        name = platform.lower() + '-' + digest(blob)[:20] + '.webp'
        if any(x[0] == name for x in gallery):
            continue
        directory.mkdir(parents=True, exist_ok=True)
        (directory / name).write_bytes(blob)
        gallery.append([name, desc, img.width, img.height])
    return gallery


def insert(path, key, content):
    start, end = f'<!-- {key} -->', f'<!-- end {key} -->'
    before, rest = path.read_text(encoding='utf8').split(start)
    _, after = rest.split(end)
    path.write_text(before + start + content + end + after, encoding='utf8')


def focus(folder, name):
    """Crop a desktop capture to the chat or dialog in it, so it stays readable at page size."""
    try:
        with Image.open(folder / 'assets/captures' / name) as source:
            img = source.convert('RGB')
    except (OSError, ValueError):
        return None
    w, h = img.size
    # Leave out the sidebar, title bar and message box. The threshold skips the faint background etching.
    x, y, right, bottom = (.128, .035, .985, .855) if w > h else (.02, .046, .985, .8)
    left, top = int(w * x), int(h * y)
    area = img.crop((left, top, int(w * right), int(h * bottom))).convert('L').point(lambda v: 255 if v > 60 else 0)
    box = area.getbbox()
    if not box or box[2] - box[0] < w * .15 or box[3] - box[1] < h * .05:
        return None
    pad = int(w * (.012 if w > h else .028))
    img = img.crop((max(0, left + box[0] - pad), max(int(h * (y - .002)), top + box[1] - pad),
                    min(w, left + box[2] + pad), min(h, top + box[3] + pad)))
    return store(folder, img, 'windows')


def store(folder, img, platform):
    buf = io.BytesIO()
    img.save(buf, 'WEBP', quality=92, method=5)
    crop = platform + '-' + digest(buf.getvalue())[:20] + '.webp'
    (folder / 'assets/captures' / crop).write_bytes(buf.getvalue())
    return crop, img.width, img.height


def top_part(folder, name, part):
    try:
        with Image.open(folder / 'assets/captures' / name) as source:
            return store(folder, source.convert('RGB').crop((0, 0, source.width, int(source.height * part))), name.split('-')[0])
    except (OSError, ValueError):
        return None


def picture(row, kind, platform='Windows', folder=None, narrow=None, part=1):
    if not row:
        return ''
    name, desc, width, height = row
    desc = re.sub(r'^\[?[\w-]+\]\s*', '', desc)
    desc = re.sub(r'^Visualization: (.)', lambda m: m[1].upper(), desc)
    url = src = name if name.startswith('/') else '/assets/' + (
        name if name.startswith('windows-') and name.endswith('.png') else 'captures/' + name)
    crop = None
    if folder and '/captures/' in url:
        crop = top_part(folder, name, part) if kind == 'phone-shot' else focus(folder, name)
    if crop:
        src, width, height = '/assets/captures/' + crop[0], crop[1], crop[2]
    w = 240 if kind == 'phone-shot' else 528
    h = round(w*height/width)
    label = html.escape(f'{platform} — {desc}')
    image = f'<img src="{src}" width="{w}" height="{h}" alt="{label}">'
    small = focus(folder, narrow[0]) if folder and narrow else None
    if small:
        image = (f'<picture><source media="(max-width:620px)" srcset="/assets/captures/{small[0]}" '
                 f'width="{small[1]}" height="{small[2]}">{image}</picture>')
    return f'<a class="{kind}" href="{url}">{image}</a>'


def shown(folder):
    pages = ('index.html', 'guide/index.html', 'coding/index.html', 'everyday/index.html', 'mobile/index.html')
    return {name for page in pages
            for name in re.findall(r'/assets/captures/([\w.-]+)', (folder / page).read_text(encoding='utf8'))}


def merge(folder, galleries, platform, fresh):
    """Use the new batch first. Keep an older picture only where the new batch has none for its place."""
    names = {row[0] for row in fresh}
    old = [row for row in galleries.get(platform, []) if row[0] not in names]
    merged = {**galleries, platform: fresh + old}
    render(folder, merged)
    kept = shown(folder)
    merged[platform] = fresh + [row for row in old if row[0] in kept]
    render(folder, merged)
    return merged


# Visualizations by capture tag. Each page shows different ones.
VIEWS = {
    'home views': (('viz-calculator', 'Change the numbers and see the answer move.'),
                   ('viz-chart', 'Turn a week of sales into a chart and a table.')),
    'everyday views': (('viz-compare', 'Compare products side by side.'),
                       ('viz-steps', 'See what is done and what it costs.'),
                       ('viz-diagram', 'Draw how things connect.'),
                       ('viz-wave', 'Explore an idea with sliders.')),
}


# These do not fit one phone-width screen, so phones get the wide picture.
WIDE_ONLY = ('viz-calculator', 'viz-compare')


def views(folder, tagged, key, narrow):
    return ''.join(f'<figure>{picture(tagged[tag], "desktop-image", folder=folder, narrow=narrow(tagged[tag]))}<figcaption>{caption}</figcaption></figure>'
                   for tag, caption in VIEWS[key] if tag in tagged)


def render(folder, galleries):
    # Choose one relevant screenshot per feature. Keep index descriptions in alt text.
    home = folder / 'index.html'
    guide = folder / 'guide/index.html'
    coding = folder / 'coding/index.html'
    everyday = folder / 'everyday/index.html'
    mobile = folder / 'mobile/index.html'
    slots, tagged = {}, {}
    rows = galleries.get('Windows', [])
    # The same screen can come in several sizes. Crop from the largest.
    largest = {}
    for row in rows:
        if row[2] > row[3] and row[2] > largest.get(row[1], (0, 0, 0))[2]:
            largest[row[1]] = row
    tall = {}
    for row in rows:
        if row[2] < row[3] and not any(tag in row[1] for tag in WIDE_ONLY):
            tall.setdefault(re.sub(r'^\[?[\w-]+\]\s*', '', row[1]), row)
    rows = [largest[row[1]] if row[2] > row[3] else row for row in rows]

    def narrow(row):
        return tall.get(re.sub(r'^\[?[\w-]+\]\s*', '', row[1]))

    def desktop(row):
        return picture(row, 'desktop-image', folder=folder, narrow=narrow(row))
    for name, desc, w, h in rows:
        view = re.match(r'^\[?(viz-[\w-]+)\]', desc)
        if view and w > h:
            tagged.setdefault(view[1].lower(), (name, desc, w, h))
        tag = re.match(r'^\[?(guide-(?:model|check|ready|chat|tools)|hero)\]\s*(.*)', desc, re.I)
        if tag:
            key = tag[1].lower()
            if key != 'hero' or w > h:
                slots.setdefault(key, (name, tag[2] or 'Desktop chat', w, h))
        elif w > h and re.search(r'\b(coding|regression|pytest|test results?|code review|diff)\b', desc, re.I):
            slots.setdefault('release', (name, desc, w, h))
        elif w > h and re.search(r'\b(itinerary|budget|weekend|trip|packing)\b', desc, re.I):
            slots.setdefault('daily', (name, desc, w, h))
    for step in ('model', 'check', 'ready', 'chat'):
        key = 'guide-' + step
        help_setup = ('/help/img/setup.webp', 'Choose a model on this computer or connect to a server', 1072, 692)
        fallback = help_setup if step == 'model' and (folder / 'help/img/setup.webp').is_file() else None
        insert(guide, key, picture(slots.get(key, fallback), 'setup-shot', folder=folder))
    code = ('windows-code.png', 'Sample release checklist in chat with recent conversations in the sidebar', 1056, 624)
    trip = ('windows-trip.png', 'Sample weekend budget and packing list in chat', 1056, 624)
    insert(home, 'desktop-code', desktop(slots.get('hero', tagged.get('viz-orbit', code))))
    insert(home, 'home views', views(folder, tagged, 'home views', narrow))
    insert(everyday, 'everyday views', views(folder, tagged, 'everyday views', narrow))
    insert(coding, 'release preview', desktop(slots.get('release', code)))
    insert(everyday, 'daily preview', desktop(slots.get('daily', trip)))

    used_phones = set()
    def phone(page, key, pattern, preferred='Android', part=1):
        selected = ''
        for device in dict.fromkeys([preferred, 'Android', 'iPhone']):
            for row in galleries.get(device, []):
                if row[0] not in used_phones and re.search(pattern, row[1], re.I):
                    selected = picture(row, 'phone-shot', device, folder if part < 1 else None, part=part)
                    used_phones.add(row[0])
                    break
            if selected:
                break
        insert(page, key, selected)

    phone(mobile, 'featured capture', r'home with|chat list|recent chats|conversation list')
    phone(mobile, 'receipt preview', r'receipt|expense tracker|scan document', 'iPhone')
    phone(everyday, 'alert preview', r'notification shade|push notification|notification banner', part=.46)
    phone(coding, 'approval preview', r'awaiting approval|approval request|approve command', 'iPhone')
    used = {row[0] for rows in galleries.values() for row in rows} | shown(folder)
    for p in (folder / 'assets/captures').glob('*.webp'):
        if p.name not in used and re.fullmatch(r'(windows|android|iphone)-[a-f0-9]{20}\.webp', p.name):
            p.unlink()


def fetch_live(path):
    request = Request('https://agentb.app' + path, headers={'User-Agent': 'Agent_b-site/1.0'})
    return urlopen(request, timeout=25)


def deploy(state):
    snapshot = tree(PUBLIC)
    if state.get('uploaded') != snapshot:
        # Use a frozen copy so unrelated files cannot enter a running upload.
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / 'public'
            shutil.copytree(PUBLIC, stage)
            if tree(stage) != state['expected']:
                raise RuntimeError('Site changed during staging')
            cmd = [shutil.which('npx.cmd'), '--offline', 'wrangler', 'pages', 'deploy',
                   'public', '--project-name', 'agentb-app', '--branch', 'main']
            result = subprocess.run(cmd, cwd=tmp, capture_output=True, timeout=300,
                                    creationflags=subprocess.CREATE_NO_WINDOW)
            if result.returncode:
                reason = 'Check Wrangler login' if re.search(b'token|auth|login', result.stdout + result.stderr, re.I) else 'Check Wrangler deployment'
                raise RuntimeError(reason)
        state['uploaded'] = snapshot
        save(STATE / 'state.json', state)
    for attempt in range(4):
        time.sleep(5 + attempt * 5)
        verified = True
        for route in ('', 'mobile/', 'coding/', 'everyday/', 'guide/', 'releases/'):
            local = (PUBLIC / route / 'index.html').read_text(encoding='utf8')
            with fetch_live('/' + route + '?check=' + str(time.time_ns())) as response:
                live = response.read().decode('utf8')
            def screenshots(text):
                return re.findall(r'<img [^>]*src="(/assets/(?:captures/|windows-)[^"]+)"', text)
            if screenshots(local) != screenshots(live) or 'class="phones"' in live:
                verified = False
                break
            if route == 'releases/' and local.split('<section id="')[1].split('"')[0] not in live:
                verified = False
                break
            for url in screenshots(local):
                with fetch_live(url) as response:
                    if digest(response.read()) != snapshot[url.lstrip('/')]:
                        raise RuntimeError('Live image verification failed')
        if verified:
            state['pending'] = False
            save(STATE / 'state.json', state)
            logging.info('Production verified')
            return
    raise RuntimeError('Live page still pending')


def run():
    parser = argparse.ArgumentParser()
    for platform in PLATFORMS:
        parser.add_argument('--' + platform.lower(), type=Path, required=True)
    args = parser.parse_args()
    path = STATE / 'state.json'
    if not path.exists():
        save(path, dict(expected=tree(PUBLIC), gallery={}, seen={}, pending=False))
    state = json.loads(path.read_text())
    if tree(PUBLIC) != state['expected']:
        raise RuntimeError('Unrelated public changes detected. Check site baseline.')
    for platform in PLATFORMS:
        try:
            items = read_batch(getattr(args, platform.lower()))
            if not items:
                logging.info('%s waiting for indexed captures', platform)
                continue
            key = digest(json.dumps([(desc, digest(data)) for desc, data in items]).encode())
            if key == state['seen'].get(platform):
                continue
            with tempfile.TemporaryDirectory() as tmp:
                stage = Path(tmp) / 'public'
                shutil.copytree(PUBLIC, stage)
                gallery = prepare(items, stage / 'assets/captures', platform)
                updated = dict(state['gallery'])
                if gallery:
                    updated = merge(stage, updated, platform, gallery)
                    if tree(PUBLIC) != state['expected']:
                        raise RuntimeError('Public changes during processing')
                    if tree(stage) != state['expected']:
                        shutil.copytree(stage / 'assets/captures', PUBLIC / 'assets/captures', dirs_exist_ok=True)
                        render(PUBLIC, updated)
                        state.update(expected=tree(stage), gallery=updated, pending=True)
                        logging.info('%s ingested %d images', platform, len(gallery))
                state['seen'][platform] = key
                save(path, state)
        except FileNotFoundError:
            logging.info('%s capture source or file unavailable', platform)
        except Exception:
            logging.exception('%s ingestion failed', platform)
    try:
        updates = public_docs.fetch()
    except Exception:
        logging.exception('Keeping last published documentation after sync failure')
    else:
        changed = {name: data for name, data in updates.items()
                   if digest(data) != state['expected'].get(name)}
        if changed:
            if tree(PUBLIC) != state['expected']:
                raise RuntimeError('Site changed while fetching documentation')
            for name, data in changed.items():
                target = PUBLIC / name
                target.parent.mkdir(exist_ok=True)
                tmp = target.with_suffix('.tmp')
                tmp.write_bytes(data)
                tmp.replace(target)
                state['expected'][name] = digest(data)
            state['pending'] = True
            save(path, state)
            logging.info('Updated public documentation: %s', list(changed))
        else:
            logging.info('Public documentation unchanged')
    if state['pending']:
        deploy(state)
    logging.info('Check finished')


if __name__ == '__main__':
    STATE.mkdir(exist_ok=True)
    logging.basicConfig(filename=STATE / 'watch.log', level=logging.INFO,
                        format='%(asctime)s %(levelname)s %(message)s')
    try:
        run()
    except Exception:
        logging.exception('Check failed')
        raise

import captures as c
import ast, os, tempfile, pathlib, shutil, sys, json

# The scheduled task runs while someone uses this PC. Nothing it starts may open a window.
def visible(source):
    out=[]
    for n in ast.walk(ast.parse(source)):
        if isinstance(n, ast.ImportFrom) and n.module=='subprocess': out.append(n.lineno)
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)): continue
        call=(n.func.value.id, n.func.attr)
        if call in (('os','system'),('os','popen'),('os','startfile')): out.append(n.lineno)
        if call[0]=='subprocess' and not any(k.arg=='creationflags' and 'CREATE_NO_WINDOW' in ast.unparse(k.value) for k in n.keywords): out.append(n.lineno)
    return out
assert visible("subprocess.run(['x'])") and not visible("subprocess.run(['x'], creationflags=subprocess.CREATE_NO_WINDOW)")
for path in pathlib.Path('tools').rglob('*.py'):
    assert not visible(path.read_text(encoding='utf8')), f'{path} can open a window'
assert 'pythonw.exe' in pathlib.Path('tools/install-watch.ps1').read_text(encoding='utf8')
print('Passed no visible windows')
with tempfile.TemporaryDirectory() as tmp:
    root=pathlib.Path(tmp)
    c.STATE=root/'state'
    c.STATE.mkdir()
    c.PUBLIC=root/'public'
    shutil.copytree('public', c.PUBLIC)
    sys.argv=['test']
    for platform in c.PLATFORMS:
        base=root/platform
        sys.argv+=['--'+platform.lower(),str(base)]
        (base/'zzz-old').mkdir(parents=True)
        os.utime(base/'zzz-old',(1,1))
        folder=base/'newest'
        folder.mkdir()
        idx=folder/'index.txt'
        idx.write_text('demo.png - Sample & <review> regression test\nprivate.png - C:\\Users\\private')
        for name in ['demo','private']:
            img=folder/(name+'.png')
            shutil.copy('public/assets/chat.png',img)
            os.utime(img,(1,1))
        os.utime(idx,(1,1))
    calls=[]
    def mock(state):
        calls.append(1)
        assert len(state['gallery'])==3, state['gallery']
        assert all(len(x)==1 for x in state['gallery'].values())
        assert state['expected']==c.tree(c.PUBLIC)
        assert 'Sample &amp; &lt;review&gt;' in (c.PUBLIC/'coding/index.html').read_text(encoding='utf8')
        assert 'regression test' in (c.PUBLIC/'coding/index.html').read_text(encoding='utf8')
        assert 'regression test' not in (c.PUBLIC/'everyday/index.html').read_text(encoding='utf8')
        if len(calls)==2:
            state['pending']=False
            c.save(c.STATE/'state.json',state)
    c.deploy=mock
    c.public_docs.fetch=lambda: {}
    assert (c.PUBLIC/'mobile/index.html').is_file()
    for _ in range(3): c.run()
    assert len(calls)==2
    rows=json.loads((c.STATE/'state.json').read_text())['gallery']
    name,_,w,h=rows['Windows'][0]
    rows['Windows']=[[name,'[guide-model] Model picker',w,h]]
    c.render(c.PUBLIC,rows)
    guide=(c.PUBLIC/'guide/index.html').read_text(encoding='utf8')
    assert name in guide.split('<!-- guide-model -->')[1].split('<!-- end guide-model -->')[0]
    assert name not in (c.PUBLIC/'index.html').read_text(encoding='utf8')
    assert (c.PUBLIC/'assets/captures'/name).is_file()
    assert 'Network activity' not in guide and '<h2>Release notes' not in guide
    assert 'figcaption' not in guide
    assert 'class="phones"' not in (c.PUBLIC/'mobile/index.html').read_text(encoding='utf8')
    # A later batch without a hero or guide picture keeps the ones on the page.
    for n in 'abc':
        (c.PUBLIC/'assets/captures'/f'windows-{n*20}.webp').write_bytes(b'x')
    hero,new,old=('windows-'+n*20+'.webp' for n in 'abc')
    before={**rows,'Windows':[[hero,'hero] Desktop chat',1920,1200],[old,'Coding chat',1920,1080]]}
    c.render(c.PUBLIC,before)
    (c.PUBLIC/'assets/captures'/new).write_bytes(b'x')
    after=c.merge(c.PUBLIC,before,'Windows',[[new,'chat-coding] A finished coding chat',1920,1080]])
    assert hero in (c.PUBLIC/'index.html').read_text(encoding='utf8')
    coding=(c.PUBLIC/'coding/index.html').read_text(encoding='utf8')
    assert new in coding and old not in coding and 'Windows — A finished coding chat' in coding
    assert [r[0] for r in after['Windows']]==[new,hero]
    assert not (c.PUBLIC/'assets/captures'/old).exists()
    # A desktop capture is cropped to its content and links to the full window. The largest size is used.
    from PIL import Image, ImageDraw
    for n,scale in (('d',1),('e',2)):
        shot=Image.new('RGB',(960*scale,540*scale),(8,10,12)); ImageDraw.Draw(shot).rectangle([400*scale,150*scale,700*scale,300*scale],fill=(200,200,200))
        shot.save(c.PUBLIC/'assets/captures'/f'windows-{n*20}.webp')
    small,big='windows-'+'d'*20+'.webp','windows-'+'e'*20+'.webp'
    c.render(c.PUBLIC,{'Windows':[[small,'viz-chart] Visualization: a line chart',960,540],[big,'viz-chart] Visualization: a line chart',1920,1080]]})
    home=(c.PUBLIC/'index.html').read_text(encoding='utf8').split('<!-- home views -->')[1].split('<!-- end home views -->')[0]
    assert f'href="/assets/captures/{big}"' in home and f'src="/assets/captures/{big}"' not in home and 'Windows — A line chart' in home
    with Image.open(c.PUBLIC/home.split('src="/')[1].split('"')[0]) as crop: assert 600<crop.width<660 and 300<crop.height<360, crop.size
    assert '<source' not in home
    with Image.new('RGB',(400,900),(8,10,12)) as shot:
        ImageDraw.Draw(shot).rectangle([40,100,360,500],fill=(200,200,200)); shot.save(c.PUBLIC/'assets/captures'/f'windows-{"f"*20}.webp')
    c.render(c.PUBLIC,{'Windows':[[big,'viz-chart] Visualization: a line chart',1920,1080],['windows-'+'f'*20+'.webp','viz-chart] Visualization: a line chart',400,900]]})
    assert '<source media="(max-width:620px)"' in (c.PUBLIC/'index.html').read_text(encoding='utf8')
    print('Passed cropping to content')
    print('Passed keeping pictures a new batch does not replace')
    print('Passed Windows setup screenshot placement')
    print('Passed ingestion, sensitive path, escaping, retry, deduplication')

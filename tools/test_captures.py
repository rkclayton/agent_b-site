import captures as c
import os, tempfile, pathlib, shutil, sys, json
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
    print('Passed keeping pictures a new batch does not replace')
    print('Passed Windows setup screenshot placement')
    print('Passed ingestion, sensitive path, escaping, retry, deduplication')

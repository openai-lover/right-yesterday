"""Adversarial checks against the exact synthetic source. No service, browser, reader score or live API."""
from pathlib import Path
from html.parser import HTMLParser
import json,re,itertools,copy,math,importlib.util
import pipeline
base=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('split_reader',base/'reader-ledger.py')
v=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
def text(n):return (base/n).read_text(encoding='utf-8-sig')
def refuse(f):
    try:f()
    except (AssertionError,ValueError):return
    raise AssertionError('accepted a changed record')
class Refs(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=set();self.scripts=[];self.policy=''
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:assert d['id'] not in self.ids;self.ids.add(d['id'])
        if tag=='script':self.scripts.append(d['src'])
        if d.get('http-equiv')=='Content-Security-Policy':self.policy=d['content']
        if d.get('href') or d.get('src'):
            target=d.get('href') or d.get('src')
            assert target.startswith('data:') or (base/target).is_file()
        assert tag not in ['form','iframe']
def independent(s,day):
    # PO09 only. The purchase date, scope and finish are fixed for these recorded files.
    q,=[o for o in s['orders'] if o['id']=='09']
    assert (q['item'],q['block'],q['wing'],q['finish']) in [('Handle','B','East','Silver'),('Handle','B','East','Gold')]
    groups={}
    for p in s['docs']:
        if p['order']=='09' and p['received']<=day and p['effective']<=2:groups.setdefault(p['effective'],[]).append(p)
    if not groups:return 'Verify'
    pages=groups[max(groups)]
    if len({p['use'] for p in pages})!=1:return 'Verify'
    if any(not any(d['doc']==p['doc'] and d['attached'] is True for d in pages) for p in pages):return 'Verify'
    return {'Display':'Keep','Installation':'Hold'}[pages[0]['use']]
def main():
    if not __debug__:raise RuntimeError('Assertions required')
    full=v.rebuild()
    for n,body in v.scripts(full).items():assert (base/n).read_bytes()==body.encode()
    rs=[json.loads(l) for l in text('postgres.ndjson').splitlines()][1:]
    first=v.first_copy(full)
    assert all(k not in text('reader-records.js') for k in ['"expected"','"caption"','"guide"','"replay"','"comparison"'])
    exposed=Refs();exposed.feed(text('read.html'));exposed.close()
    assert exposed.scripts==['reader-records.js','reader-core.js','reader-ui.js'] and "connect-src 'none'" in exposed.policy
    ui=text('reader-ui.js')
    assert "script.src='reader-after.js'" in ui and 'u=timing.report(active)' in ui
    assert not any(word in ui for word in ['fetch(', 'XMLHttpRequest','WebSocket','sendBeacon','localStorage'])
    assert all(ui.count('data-context="'+k+'" open')==1 for k in ['PO-09','R2'])
    invalid=changes=permutations=0;links=[];keys=set()
    for r in full['files']:
        letter=r['letter'];run=rs[r['case']]
        assert r['sourceKey']==run['checkpoint']['sourceKey']
        paper_ids=[p['source'] for p in r['pages']]
        desired=tuple(paper_ids.index(x) for x in r['expected'])
        assert desired not in keys and set(desired)!=set(range(len(paper_ids)-2,len(paper_ids)))
        keys.add(desired)
        assert [d['row']['computed'] for d in r['days']]==[independent(run['source'],i) for i in [2,3,4]]
        assert all(p in run['source']['docs'] for p in r['pages'])
        for alter in [lambda x:x['messages'][-1].update(id='changed'),lambda x:x['source']['docs'][-1].update(content='changed'),
                lambda x:x['checkpoint']['rows'][8].update(message='changed'),lambda x:x.update(receipt='changed'),
                lambda x:x['source']['docs'][3].update(use='Unknown'),lambda x:x['source']['docs'][3].update(use='Display'),
                lambda x:x['source']['docs'][3].update(attached='false'),lambda x:x['source']['orders'][8].update(wing=''),
                lambda x:x['source'].update(rule='changed')]:
            t=copy.deepcopy(run);alter(t);refuse(lambda:v.focus(t,letter));changes+=1
        for page in r['pages']:
            body=dict(run['source'],docs=[p for p in run['source']['docs'] if p['source']!=page['source']])
            after=independent(body,4); order=next(o for o in body['orders'] if o['id']=='09')
            for order_docs in itertools.permutations(body['docs']):
                assert pipeline.decide(dict(body,docs=order_docs),order,4)['status']==after;permutations+=1
            if page['order']!='09':
                assert after==r['days'][2]['row']['computed'];continue
            exp,=[x for x in r['replay'] if x['removed']==page['source']]
            assert after==exp['status']
            match=exp['comparison']
            if match:
                target=rs[match['line']-2]
                assert all(body[k]==target['source'][k] for k in ['rule','orders','docs'])
                assert match['row'] in target['checkpoint']['rows'] and match['turn'] in target['messages']
                assert match['row']['message']==match['turn']['id']
                links.append((letter,page['source'],match['line']))
        # Only in-memory malformed practice data. Nothing is written or counted as a reader.
        obj=dict(version=2,file=letter,archive=full['sha256'],receipt=r['receipt'],sourceKey=r['sourceKey'],message=r['days'][2]['turn']['id'],
            mode='practice',origin='offline reader',ended='expired',elapsedMs=120000,usedMs=120000,opened={},notes={},selection=[None,None],
            context={'PO-09':0,'R2':0},explanation='',views=0,status=r['days'][2]['row']['computed'],humanRating=None)
        assert v.check_local(obj,full)['humanInterpretation']=='unrated'
        foreign=next(x for x in full['files'] if x['letter']!=letter)
        bad=[dict(archive='changed'),dict(receipt=foreign['receipt']),dict(sourceKey=foreign['sourceKey']),
             dict(message=foreign['days'][2]['turn']['id']),dict(ended='finished'),dict(usedMs=119999),dict(notes={'4':120000}),
             dict(opened={'unknown':0}),dict(selection=r['expected']),dict(humanRating=0),dict(mode='official'),
             dict(version=True),dict(version=2.0),dict(context={}),dict(context={'PO-09':0,'R2':90000}),
             dict(context={'PO-09':False,'R2':0}),dict(explanation='🧪'*261),dict(explanation='\ud900'),dict(selection=[]),
             dict(views=True),dict(elapsedMs=2**54),dict(selection=[{},None]),dict(selection=[paper_ids[0]]*2,opened={paper_ids[0]:1})]
        for patch in bad:refuse(lambda:v.check_local(dict(obj,**patch),full));invalid+=1
        selected=dict(obj,elapsedMs=119999,usedMs=119999,ended='finished',selection=r['expected'],
                      opened={sid:1000 for sid in r['expected']},explanation='[software control]')
        assert v.check_local(selected,full)['bothRolesMatch']
        assert not v.check_local(dict(selected,selection=r['expected'][::-1]),full)['bothRolesMatch']
        refuse(lambda:v.check_local(dict(selected,explanation='\ufeff'),full));invalid+=1
    assert links==[('A','I2-09-D3-1000',2),('C','I2-09-D4-0900',3)]
    refuse(lambda:json.loads('{"a":0,"a":1}',object_pairs_hook=v.no_duplicates))
    assert permutations==264 and changes==27 and invalid==72
    print('PASS 27 altered archive copies and 72 malformed practice inputs rejected. Duplicate JSON keys also rejected.')
    print('PASS 14 cards, 264 document orders after omitting one record. Matched stored inputs on archive lines 2 and 3 only.')
    fresh=[json.loads(l) for l in text('policy-runs.ndjson').splitlines()][1:-1]
    assert len(fresh)==18
    for group,rows,distinct_values in [(rs,161,23),(fresh,322,28)]:
        messages=[m for run in group for m in run['messages']]
        assert len(messages)==rows==len({m['id'] for m in messages})
        assert len({v.encode(m['value']) for m in messages})==distinct_values
        print('PASS',rows,'distinct message IDs with',distinct_values,'different value objects. The count includes repeated synthetic decisions.')
    removed=later=effects=positions=0
    for row in fresh:
        s=row['source']
        for day in [2,3,4]:
            direct=pipeline.evaluate(s,day)
            current=dict(s,docs=[p for p in s['docs'] if p['received']<=day])
            applicable=dict(s,docs=[p for p in current['docs'] if p['effective']<=2])
            removed+=len(s['docs'])!=len(current['docs'])
            later+=len(current['docs'])!=len(applicable['docs'])
            assert direct==pipeline.evaluate(current,day)==pipeline.evaluate(applicable,day)
            positions+=len(direct)
            extra=dict(doc='QA',order='09',effective=2,received=day+1,use='Installation',attached=True,
                time='09:00',source='QA-09-D'+str(day+1)+'-0900',content='Approval QA designates order 09 for installation from day 2.')
            injected=dict(current,docs=current['docs']+[extra])
            assert direct==pipeline.evaluate(injected,day)
            after=independent(injected,day+1)
            assert pipeline.evaluate(injected,day+1)[8]['status']==after
            effects+=after!=independent(current,day+1)
    assert (positions,removed,later,effects)==(918,20,4,26)
    print('PASS 918 full vs date-limited decisions. 20 of 54 date groups had later receipts. Four had a future effective date.')
    print('PASS injecting one next-day approval left current decisions unchanged in 54/54 groups. After receipt the status changed in 26. Python-only probes include Day 5.')
    print('This tests enforcement of cutoff logic over saved inputs. It cannot prove physical isolation of later documents or human comprehension.')
if __name__=='__main__':main()

"""Validate three completed, voluntary browser reports without sending or storing them.
These are unverified local exercises. Consistency checks do not establish who created a report.
"""
import sys,json,statistics,copy
from pathlib import Path
root=Path(__file__).resolve().parent
methods=['Decision trace','Timeline','Transcript']
projects=['Juniper','Harbor','Terrace']
keys=['scope','order','first','missing','last']
def natural(n):return type(n)==int and n>=0
def trace():
    data=map(json.loads,(root/'postgres.ndjson').read_text(encoding='utf-8-sig').splitlines())
    run=next(x for x in data if x.get('case')==7)
    source=[x for x in run['messages'] if x['value']['order']=='09']
    assert [x['value']['status'] for x in source]==['Keep','Verify','Hold']
    return [x['id'] for x in source]
def check(group):
    if not __debug__:raise RuntimeError('Checks require normal Python settings')
    assert len(group)==3 and sorted(x['route'] for x in group)==['A','B','C']
    labels=trace()
    table=[]
    for run in sorted(group,key=lambda x:x['route']):
        assert set(run)=={'type','route','source','results'}
        assert run['type']=='private-reader-v5' and run['source']=='unverified local exercise'
        r='ABC'.index(run['route'])
        assert len(run['results'])==3
        for s,row in enumerate(run['results']):
            m=(s+r)%3;p=(s+2*r)%3
            assert row['trace']==labels and row['method']==methods[m] and row['round']==s+1
            assert row['project']==projects[p] and row['no']==['42','16','81'][p]
            selected=row['selected']
            assert type(selected)==list and len(selected)==6
            opts=[['Keep','Hold','Verify'],[['G3','S8','R5'],['K4','M1','R8'],['N6','A7','R3']][p],
              [['R5','G3','S8'],['R8','K4','M1'],['R3','N6','A7']][p],['Keep','Hold','Verify'],
              ['Day '+str([3,8,14][p]+d) for d in (1,2,3,4)],['Keep','Hold','Verify']]
            for a,b in zip(selected,opts):assert a=='' or a in b
            answers=['Keep',opts[1][0],opts[2][0],'Verify',opts[4][1],'Hold']
            truth=[a==b for a,b in zip(selected,answers)]
            n=sum(bool(x) for x in selected)
            assert row['perQuestion']==truth and row['correct']==sum(truth) and row['answered']==n
            assert natural(row['durationMs']) and row['durationMs']<=120000
            assert natural(row['backgroundEvents']) and natural(row['interactions'])
            assert row['timedOut'] is (row['durationMs']>=120000)
            assert row['interactions']>=len(row['opens'])+n
            seq=keys+['other'+str(i) for i in range(4)]
            order=[1,0,2,3,4,5,6,7,8] if m==0 else [2,5,8,0,1,6,3,7,4]
            seen={k:None for k in keys}
            prev=0
            for e in row['opens']:
                assert natural(e['position']) and 1<=e['position']<=9
                assert e['key']==seq[order[e['position']-1]]
                assert natural(e['ms']) and prev<=e['ms']<=row['durationMs']
                prev=e['ms']
                if e['key'] in keys and seen[e['key']] is None:seen[e['key']]=e['ms']
            assert row['firstOpens']==[dict(key=k,openedMs=v) for k,v in seen.items()]
            full=all(v is not None for v in seen.values())
            assert row['allSources'] is full
            assert row['passed'] is (not row['timedOut'] and full and all(truth))
            table.append(row)
    return table
def summarize(table):
    print('Unverified local observations. No identity or authorship check. Report failures before timing.')
    for label,group in [('First exposure',[x for x in table if x['round']==1]),('Across all rounds',table)]:
        print(label)
        for method in methods:
            rows=[x for x in group if x['method']==method]
            success=[x['durationMs']/1000 for x in rows if x['passed']]
            print(method,'| complete',str(len(success))+'/'+str(len(rows)),'| timeouts',sum(x['timedOut'] for x in rows),
                '| missing answers',sum(6-x['answered'] for x in rows),'| incomplete evidence',sum(not x['allSources'] for x in rows),
                '| tab hides',sum(x['backgroundEvents'] for x in rows),'| median seconds among passes',statistics.median(success) if success else 'none')
    print('Small repeated exercise using the same underlying logic. No general performance inference.')
def load(paths):
    result=[]
    for path in map(Path,paths):
        assert path.is_file() and path.suffix.lower()=='.json' and path.stat().st_size<1024*1024
        result.append(json.loads(path.read_text(encoding='utf-8-sig')))
    return result
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('Pass three completed JSON reports covering A, B and C.')
    try:summarize(check(load(sys.argv[1:])))
    except (AssertionError,ValueError,KeyError,TypeError,IndexError,RecursionError,OSError):
        raise SystemExit('Incomplete or inconsistent local reports. Verify the three routes and captured data revision.')


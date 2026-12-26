"""Rebuild the audit from returned conversation turns. Separate runs cross-check the findings."""
from pathlib import Path
from copy import deepcopy
import json
from cold_rejoin import expected,validate_checkpoint,digest
from policy_original import fixture,decisions,write_report,dbat,put
root=Path(__file__).parent

def test(item,ref):
    c=item['case']
    initi=item['initial']
    assert item['serverAfter']!=item['serverBefore']
    assert [p['exit'] for p in initi]==[0,72,73]
    a,b,d=initi
    data=item['log']
    assert item['externalDispatch']==0
    assert data['sources']==fixture(c)==ref['sources']
    assert digest(data['sources'])==data['sourceKey']==a['artifact']
    facts=[x['value'] for x in data['trace'][:-1]]
    assert facts==list(decisions(data['sources']))==ref['decisions']
    assert all(x['label']==x['value']['id']+' | evidence '+data['sourceKey'] for x in data['trace'][:-1])
    h=digest(dict(sources=data['sourceKey'],records=facts))
    assert h==b['artifact']==data['assessmentKey']==data['trace'][-1]['value']['results']
    turns=data['reviewTrace']
    assert len(turns)==2 and len(item['pair'])==2
    first=expected(facts,h,1)
    assert validate_checkpoint(turns[0],first,facts,h)==1 and turns[0]['value']['checkpoint']==d['artifact']
    last=item['checkpoint']
    assert validate_checkpoint(turns[1],last,facts,h)==len(facts) and last==ref['checkpoint']
    all_workers=initi+item['pair']+[item['repeat'],item['rejected']]
    assert len(set(x['pid'] for x in all_workers))==7
    for x in item['pair']+[item['repeat']]:
        n=len(facts) if x==item['repeat'] else 1
        assert x['loaded']==n and x['final']==len(facts)
        assert x['mockBefore']==(len(last['mock']) if n>1 else 1) and x['mockAfter']==len(last['mock'])
        assert x['key']==digest(last) and x['conversation']==d['conversation'] and x['ack']==turns[1]['id']
    bad=item['rejected']
    assert bad['turnsBefore']==bad['turnsAfter']==3 and bad['exit']!=0
    altered=deepcopy(last);altered['mock'][0]='D2-PO07'
    assert digest(altered)==bad['hash']
    alteredTurn=deepcopy(turns[-1]);alteredTurn['value']['checkpoint']=bad['hash']
    try:validate_checkpoint(alteredTurn,altered,facts,h)
    except ValueError as e:assert 'inconsistent' in str(e)
    else:raise AssertionError('Bad mock entry was accepted')
    return facts

if __name__=='__main__':
    assert __debug__
    meta,*items=map(json.loads,(root/'rejoin.ndjson').read_text(encoding='utf-8-sig').splitlines())
    refs=json.loads((root/'verification.json').read_text(encoding='utf8'))['cases']
    assert len(items)==len(refs)==9 and meta['uid']>0 and meta['interfaces']==['lo'] and not meta['cloudLinked']
    assert meta['sharedInputs']==['run label']
    assert [r['case'] for r in items]==list(range(9))
    total=0
    for j,(row,ref) in enumerate(zip(items,refs)):
        facts=test(row,ref)
        print('PASS',j,row['log']['sources']['case'],len(facts),'trace decisions, 2 concurrent readers / 1 final acknowledgment, invalid action blocked')
        total+=len(facts)
        if j==0:
            db=dbat(':memory:')
            put(db,'records','batch',row['log']['sources'])
            for rec in facts:put(db,'checks',rec['id'],rec)
            for rec in row['checkpoint']['reviews']:put(db,'reviews',rec['id'],rec)
            for key in row['checkpoint']['mock']:put(db,'mock',key,dict(id=key,action='simulated only'))
            write_report(db,root/'trace-audit.md');db.close()
            with (root/'trace-audit.md').open('a',encoding='utf8') as out:
                out.write('\n## Where these decisions came from\n\n')
                out.write('Every row came from the assessment conversation retrieved after a restart of Meko Local. Each decision matches both the input record and a separate saved assessment. The review table reflects the last valid checkpoint before a deliberately incorrect test write.\n\n')
                out.write('|Decision|Meko message ID|\n|---|---|\n')
                for msg in row['log']['trace'][:-1]:out.write('|'+msg['value']['id']+'|'+msg['id']+'|\n')
                out.write('\n[Full evidence](rejoin.ndjson) · [Recovery experiment](proof.html)\n')
    for op in (lambda x:x['pair'][1].update(key='wrong'),lambda x:x['log']['trace'][0]['value'].update(status='Verify'),
            lambda x:x['rejected'].update(exit=0),lambda x:x['repeat'].update(loaded=1),lambda x:x['log']['reviewTrace'][1].update(id='other')):
        value=deepcopy(items[0]);op(value)
        try:test(value,refs[0])
        except AssertionError:continue
        raise AssertionError('Tampered evidence')
    print('PASS',total,'decision versions, 9 server restarts, 18 concurrent workers, 9 repeat reads, 9 invalid receipts blocked, 5 changed records rejected.')
    print('PASS 0 external dispatches. Reusing an opaque label requires the original private Meko context.')
    (root/'proof-data.js').write_text('const PROOF='+json.dumps(dict(meta=meta,records=items),separators=(',',':'))+';',encoding='utf8')


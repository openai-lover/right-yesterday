"""Rebuild or compare the three reading files. Works from stored evidence, no services."""
import argparse, hashlib, json, sys
from pathlib import Path
from postgres_check import check as verify_run

HERE=Path(__file__).resolve().parent
CHOICES=(('A',8),('B',6),('C',7))
def hash_bytes(b):
    return hashlib.sha256(b).hexdigest()
def expect(test,label):
    if not test: raise ValueError(label)
def encode(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def focus(run,letter):
    expect(run['case']==dict(CHOICES)[letter],'case identity')
    summary=verify_run(run)
    src=run['source']
    q=next(x for x in src['orders'] if x['id']=='09')
    pages=[d for d in src['docs'] if d['order']=='09']
    original=next(d for d in pages if d['doc']=='D1')
    incoming=[d for d in pages if d['doc']=='I2']
    pages.sort(key=lambda d:(d['received'],d['time']))
    expect(q=={'block':'B','finish':'Silver','id':'09','item':'Handle','quantity':28,'wing':'East'},'order')
    expect(original['use']=='Display' and original['attached'] and original['effective']==1,'first approval')
    expect(len({d['source'] for d in pages})==len(pages),'individual record identity')
    expect(all(d['received']<=4 and d['order']=='09' for d in pages),'range')
    # The purchase was always on day 2. Observations advance, the purchase date does not.
    data=[]
    for day in summary['days']:
        row=next(d for d in day['records'] if d['po']=='09')
        msg=day['order09']
        v=msg['value']
        expect(row['message']==msg['id'] and row['decision']==v['id'] and v['on']==2 and v['known']<=day['day'],'trace link')
        valid={'R2','PO-09'}|{d['source'] for d in pages if d['received']<=v['known']}
        expect(set(v['evidence'])<=valid,'future source used')
        data.append(dict(row=row,turn=msg))
    expected=([d['source'] for d in incoming])
    if letter=='A':
        expect(len(incoming)==2 and all(d['effective']==2 and d['received']==3 and d['attached'] for d in incoming)
               and {d['use'] for d in incoming}=={'Installation','Display'},'conflicting claims')
        outcomes=['Keep','Verify','Verify']
        guide=['R2 treats display and installation differently.','Two signed I2 copies apply on the purchase date and conflict.','The later arrival cannot break the tie. Stop release and request clarification.']
        caption='An identifier is not a tie-breaker.'
    elif letter=='B':
        expect(len(incoming)==1 and incoming[0]['received']==3 and incoming[0]['effective']==4 and incoming[0]['attached'],'future effect')
        expected.insert(0,original['source'])
        outcomes=['Keep','Keep','Keep']
        guide=['Display samples are exempt under R2.','D1 still covers the day 2 purchase. I2 was received on day 3 but takes effect on day 4.','Day 4 is the review cutoff, not a new purchase. A later instruction does not apply retroactively here.']
        caption='A later review does not move the purchase date.'
    else:
        expect([(d['effective'],d['received'],d['attached']) for d in incoming]==[(2,3,False),(2,4,True)],'recovered evidence')
        outcomes=['Keep','Verify','Hold']
        guide=['R2 requires bronze for installation. The silver order was initially approved for display.','On day 3 a cover alone called for verification. The signed installation copy arrived on day 4, effective from day 2.','Hold for a bronze substitute. Preserve the earlier decision because the signature was not available then.']
        caption='A later signature can change a decision without rewriting history.'
    expect([d['row']['computed'] for d in data]==outcomes and len(expected)==2,'outcome series')
    ids=[d['source'] for d in pages]
    prompts={
        'A':('Page claiming installation','Page claiming display'),
        'B':('Applies to this purchase','Takes effect too late'),
        'C':('Cover without proof','Recovered proof')
    }
    question={
        'A':'Find the two latest approvals with the same effective date. Which one calls for installation and which one calls for display?',
        'B':'Find the approval that covers this purchase and the instruction that starts after it.',
        'C':'Find the cover that left the buyer waiting and the copy that resolved the uncertainty.'
    }
    if letter=='A':
        expected=[next(d['source'] for d in incoming if d['use']==use) for use in ('Installation','Display')]
    distractors=[next(d for d in src['docs'] if d['order']==po) for po in ('07','12')]
    pages.extend(distractors)
    # The mailbox has a fixed, different order per file. Dates and order IDs stay visible.
    layout={'A':(2,4,1,0,3),'B':(2,0,3,1),'C':(1,0,3,2,4)}[letter]
    expect(sorted(layout)==list(range(len(pages))),'page count')
    pages=[pages[i] for i in layout]
    expect(len(set(ids))==len(ids) and len(set(d['source'] for d in pages))==len(pages),'source collision')
    return dict(letter=letter,line=run['case']+2,name=src['case'],case=run['case'],rule=src['rule'],order=q,pages=pages,days=data,
        expected=expected,guide=guide,caption=caption,sourceKey=run['checkpoint']['sourceKey'],pgTrace=run['pgTrace'],
        receipt=run['receipt'],reviewBy=run['actor'],readBy=run['readBy'],prompts=list(prompts[letter]),question=question[letter])
def comparable(src):
    # The run title is not used by the policy. Compare everything else, including order and document positions.
    return {k:v for k,v in src.items() if k!='case'}
def alternate(src,sid):
    from pipeline import decide
    order,=[o for o in src['orders'] if o['id']=='09']
    paper,=[p for p in src['docs'] if p['source']==sid and p['order']=='09']
    reduced=dict(src,docs=[p for p in src['docs'] if p['source']!=paper['source']])
    expect(len(reduced['docs'])==len(src['docs'])-1,'one source only')
    predicted=decide(reduced,order,4)
    return reduced,predicted
def remove_one(r,runs):
    src=runs[r['case']]['source']
    results=[]
    for page in r['pages']:
        if page['order']!='09':continue
        sample,pred=alternate(src,page['source'])
        linked=[]
        for target in runs:
            if comparable(target['source'])!=comparable(sample):continue
            days=verify_run(target)['days']
            row,=[x for x in days[2]['records'] if x['po']=='09']
            msg=days[2]['order09']
            expect(row['computed']==pred['status']==msg['value']['status'] and row['message']==msg['id'],'counterpart state')
            expect(pred['evidence']==msg['value']['evidence'],'counterpart sources')
            linked.append(dict(line=target['case']+2,case=target['case'],sourceKey=target['checkpoint']['sourceKey'],
                receipt=target['receipt'],row=row,turn=msg))
        expect(len(linked)<=1,'unique independent archive match')
        why='No approval valid for this purchase remains. Verify before release.' if not pred['evidence'][2:] else pred['reason']
        results.append(dict(removed=page['source'],status=pred['status'],why=why,remaining=pred['evidence'][2:],
            comparison=linked[0] if linked else None))
    return results
def rebuild():
    raw=(HERE/'postgres.ndjson').read_bytes()
    meta,*runs=map(json.loads,raw.decode('utf-8-sig').splitlines())
    expect(meta['interfaces']==['lo'] and not meta['cloud'] and meta['engine']['socketOnly'],'local evidence')
    expect([r['case'] for r in runs]==list(range(9)),'row order')
    for run in runs:verify_run(run)
    rows=[focus(runs[i],k) for k,i in CHOICES]
    expect({r['days'][-1]['row']['computed'] for r in rows}=={'Hold','Keep','Verify'},'distinct endings')
    expect(len({r['receipt'] for r in rows})==3,'receipt identities')
    for r in rows:r['replay']=remove_one(r,runs)
    return dict(version=2,sha256=hash_bytes(raw),files=rows)
def first_copy(full):
    forms=[]
    for r in full['files']:
        item={key:r[key] for key in ('letter','sourceKey','receipt','rule','order','prompts','question','pages')}
        # The visible recorded decision and reason are the reading task. No keyed selections or review guide here.
        item['days']=[dict(cut=x['row']['cutoff'],state=x['row']['computed'],message=x['turn']['id'],
            reason=x['turn']['value']['reason'],rejected=x['turn']['value']['rejected']) for x in r['days']]
        forms.append(item)
    return dict(version=full['version'],sha256=full['sha256'],files=forms)
def scripts(packed):
    return {'reader-records.js':'const READER_ARCHIVE='+encode(first_copy(packed))+';\n',
            'reader-after.js':'window.READER_AFTER='+encode(packed)+';\n'}
def check_local(obj,archive):
    fields={'version','file','archive','sourceKey','receipt','message','mode','origin','ended','elapsedMs','usedMs','opened','notes','selection','context','explanation','views','status','humanRating'}
    expect(type(obj) is dict and set(obj)==fields and type(obj['version']) is int and obj['version']==2,'report structure')
    r=next((x for x in archive['files'] if x['letter']==obj['file']),None)
    expect(r and obj['archive']==archive['sha256'] and obj['receipt']==r['receipt'] and obj['sourceKey']==r['sourceKey'],'report binding')
    expect(obj['origin']=='offline reader' and obj['mode'] in ('practice','first self-report'),'declared context')
    expect(obj['humanRating'] is None,'manual rating must remain separate')
    expect(type(obj['elapsedMs']) is int and 0<=obj['elapsedMs']<=9007199254740991 and type(obj['usedMs']) is int and obj['usedMs']==min(120000,obj['elapsedMs']),'elapsed time')
    expect(obj['ended']==('expired' if obj['elapsedMs']>=120000 else 'finished'),'time boundary')
    final=r['days'][-1]
    expect(obj['status']==final['row']['computed'] and obj['message']==final['turn']['id'],'verdict')
    expect(type(obj['explanation']) is str and len(obj['explanation'].encode('utf-16-le'))<=1040,'explanation size')
    sources={d['source'] for d in r['pages']}
    def marks(k,allowed):
        expect(type(obj[k]) is dict and set(obj[k])<=allowed,'unexpected event')
        expect(all(type(v) is int and 0<=v<=obj['usedMs'] and v<120000 for v in obj[k].values()),'event outside window')
    marks('opened',sources)
    marks('notes',{'2','3','4'})
    marks('context',{'PO-09','R2'})
    expect(obj['context']=={'PO-09':0,'R2':0},'both opening panels present on initial render')
    expect(type(obj['views']) is int and 0<=obj['views']<=9007199254740991,'views')
    sel=obj['selection']
    expect(type(sel) is list and len(sel)==2 and all(x is None or type(x) is str and x in obj['opened'] for x in sel),'selected role sources')
    chosen=[q for q in sel if q is not None]
    expect(len(set(chosen))==len(chosen),'one role per source')
    # ECMAScript trim characters. JavaScript and the DOM count UTF-16 units.
    trim='\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff'
    note=bool(obj['explanation'].strip(trim))
    if obj['ended']=='finished':expect(len(chosen)==2 and note,'unfinished input')
    return {'file':r['letter'],'mode':obj['mode'],'ended':obj['ended'],'bothRolesMatch':sel==r['expected'],
        'explanationPresent':note,'humanInterpretation':'unrated','identityAndTiming':'self-reported and editable'}
def no_duplicates(pairs):
    expect(len(dict(pairs))==len(pairs),'duplicate JSON property')
    return dict(pairs)
def main():
    if not __debug__:raise ValueError('Use standard Python settings')
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group()
    group.add_argument('--build',action='store_true')
    group.add_argument('--check',type=Path)
    opt=p.parse_args()
    full=rebuild()
    for name,body in scripts(full).items():
        path=HERE/name
        if opt.build:path.write_bytes(body.encode())
        expect(path.read_bytes()==body.encode(),name+' differs from reference')
    if opt.check:
        expect(opt.check.is_file() and opt.check.stat().st_size<=65536,'oversized report')
        print(encode(check_local(json.loads(opt.check.read_text(encoding='utf-8-sig'),object_pairs_hook=no_duplicates),full)))
        return
    print('PASS postgres.ndjson SHA-256',full['sha256'])
    for q in full['files']:
        print('PASS',q['letter'],'source line',q['line'],len(q['pages']),'approval records.',len(q['replay']),'single-record omissions.')
    print('PASS nine dated Meko messages and SQL links, including messages reused at later cutoffs. Three distinct checkpoint receipts.')
    print('The two roles and the optional untimed replay are separate from human evaluation. No participant or live service.')
if __name__=='__main__':main()

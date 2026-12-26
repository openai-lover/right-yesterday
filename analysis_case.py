"""Isolated what-if replays. Only the synthetic order is editable. Meko evidence is read-only."""
from pipeline import decisions,fixture
from pathlib import Path
import json,sys,time
def validate(d):
    # The worksheet has a strict three-field contract.
    if type(d) is not dict or set(d)!={'when','applies','kind'}:
        raise ValueError('Choose one arrival day, one effective day and one variant.')
    if any(type(d.get(k))!=int or d[k] not in [1,2,3,4] for k in ['when','applies']):raise ValueError('Use days 1 to 4.')
    if d.get('kind') not in ['Installation','Display','Missing','Conflict']:raise ValueError('Unsupported variant.')
    return {k:d[k] for k in ['when','applies','kind']}
def simulate(data):
    d=validate(data)
    src=fixture(0)
    src['case']='What-if • local rules'
    doc=src['docs'][-1]
    use='Display' if d['kind']=='Display' else 'Installation'
    available=d['kind']!='Missing'
    doc.update(effective=d['applies'],received=d['when'],attached=available,use=use,source='I2-09-D'+str(d['when'])+'-0900',
        content='Attachment missing. The cover is insufficient.' if not available else 'Approval I2 designates order 09 for '+use.lower()+' from day '+str(d['applies'])+'.')
    if d['kind']=='Conflict':
        src['docs'].append(dict(doc,doc='Z1',use='Display',source='Z1-09-D'+str(d['when'])+'-1100',time='11:00',content='Approval Z1 designates order 09 for display from day '+str(d['applies'])+'.'))
    return dict(type='simulation',sources=src,decisions=list(decisions(src)),parameters=d)
if __name__=='__main__':print(json.dumps(simulate(json.loads(sys.argv[1]))))

"""Contrast panel. Exactly three changed finishes. No change to any approval, receipt date or rule."""
from pipeline import fixture
def panel(n):
    assert 0<=n<18
    data=fixture(n%9)
    if n>=9:
        data['case']='Finish contrast / '+data['case']
        for o in data['orders']:
            if o['id'] in ('07','09','12'):
                o['finish']={'07':'Black','09':'Gold','12':''}[o['id']]
    return data


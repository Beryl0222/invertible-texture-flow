"""读取并核对本地合成资料，不计算产品结果。"""
from pathlib import Path
import hashlib,json,math
import numpy as np

BASE=Path(__file__).resolve().parent

def _finite(value):
    if isinstance(value,dict):
        for v in value.values():_finite(v)
    elif isinstance(value,list):
        for v in value:_finite(v)
    elif isinstance(value,float):
        if not math.isfinite(value):raise ValueError('资料含非有限数值')

def validate():
    d=json.loads((BASE/'data/materials.json').read_text(encoding='utf-8'))
    events=json.loads((BASE/'data/events.json').read_text(encoding='utf-8'))
    _finite(d)
    assert d['metadata']['format_version']==1
    assert isinstance(events,list) and len(events)>5
    assert all(isinstance(e.get('op'),str) for e in events)
    a=np.asarray(d['images']);assert a.shape==(3,7,5,2)
    assert np.asarray(d['valid']).shape==a.shape[:3]
    for lev in d['model']:
        w=np.asarray(lev['mix']);assert w.ndim==2 and w.shape[0]==w.shape[1]
        assert len(lev['actnorm']['scale'])==w.shape[0]
    assert len(set(d['record_ids']))==len(d['record_ids'])
    assert not d['valid'][2][2][2]
    return d,events

if __name__=='__main__':
    d,events=validate()
    raw=(BASE/'data/materials.json').read_bytes()+(BASE/'data/events.json').read_bytes()
    print(json.dumps({'产品':d['metadata']['product'],'资料核对':'通过','操作输入数':len(events),'资料SHA256':hashlib.sha256(raw).hexdigest()},ensure_ascii=False))

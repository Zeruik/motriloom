"""Independent producer for two synthetic v1 examples. Use a fresh output directory."""
import hashlib
import json
from pathlib import Path
import sys


def encode(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()


def digest(obj):
    return hashlib.sha256(encode(obj)).hexdigest()


def seal(d):
    d['digests'] = {k:digest(d[k]) for k in ('main','aux','log','decisions')}
    return d


def make(profile):
    climate = profile=='climate'
    d = dict(schema='motriloom.exchange/1',synthetic=True,profile=profile,
             units=['temperature','m°C','humidity','0.001%'] if climate else ['mass','mg','width','µm'],
             clock='segment-relative',time_unit='ns',policy=dict(max_age_ns=50,max_skew_ns=20,min_lead_ns=5),
             main=[],aux=[],log=[],decisions=[])
    for index,part in enumerate(('train','validation','holdout')):
        base = dict(group=f'B{index}',session='R1',segment='A')
        for n in range(4 if climate else 3):
            tick = 100*(n+1)
            d['decisions'].append(dict(base,split=part,tick=tick,main=n,aux=n))
            for source in ('main','aux'):
                aux = source=='aux'
                lag = (25 if climate else 30) if aux else 10
                if aux and n==2:
                    lag = 51 if climate else 31
                lo = tick-lag
                value = (42000 if aux else 20200) if climate else (400 if aux else 1640)
                d[source].append(dict(base,n=n,lo=lo,hi=lo+1,received=lo+2,ready=lo+3,value=value+n+index))
                visible, known = tick-6,tick-5
                if aux and n==1:
                    known = None if climate else tick+2
                if aux and n==3:
                    known = tick-4
                d['log'].append(dict(base,n=n,source=source,visible=visible,known=known))
    return seal(d)


PINS = {
    'climate':'9592795abde455e010e6668e800a976580ae21fc0b763a80c14b01d93de67714',
    'sorting':'c03fecc776f9ca876556a9fff425dea23365c8bf42e1169a88290384ca6694d6',
}


def generate(out):
    out.mkdir()
    for profile,pin in PINS.items():
        doc=make(profile)
        if digest(doc)!=pin:
            raise ValueError('内置例子与预期不一致 / Example digest mismatch')
        with (out/(profile+'.mlpair')).open('xb') as stream:
            stream.write(encode(doc))


if __name__=='__main__':
    generate(Path(sys.argv[1]))

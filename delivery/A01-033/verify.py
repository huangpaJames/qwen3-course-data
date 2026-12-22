import csv,json,hashlib,statistics as st,sys
from pathlib import Path
d=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def table(p):return list(csv.DictReader(p.read_text(encoding='utf-8-sig').splitlines()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if not __debug__:raise RuntimeError('Run without -O')
m={r['path']:r for r in table(d/'mapping.csv')}
assert set(m)=={p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file()}-{'verify.py','README.md','mapping.csv'}
for k,r in m.items():
 assert sha(d/k)==r['public_sha256']
 if len(sys.argv)>1:assert sha(Path(sys.argv[1])/k)==r['original_sha256']
assert read(d/'freeze.json')=={k:m[v]['original_sha256'] for k,v in [('env','env.json'),('plan','plan.txt')]}
env=read(d/'env.json')
f,q,_=env['quality']
assert q['model_sha256']==env['models']['Q8_0'] and f['text_sha256']==q['text_sha256']
assert abs(100*(float(q['ppl'])/float(f['ppl'])-1)-float(q['ppl_change_pct']))<1e-8 and float(q['ppl_change_pct'])<=5
assert 'offloaded 29/29' in (d/'raw/probe/pg.log').read_text(encoding='utf8')
for n,start in [(512,33),(2048,46)]:
 report=read(d/f'{n}.json')
 rows=table(d/f'{n}.csv')
 assert len(rows)==len(report['screen'])==3
 means=[]
 for j,(r,z) in enumerate(zip(rows,report['screen'])):
    assert r['id']==z['id']==f'A01-{start+j:03d}'
    p=d/'raw'/r['id']
    a,=read(p/'pg.json')
    assert a['build_number']==13361 and a['build_commit']=='96ffc6887' and a['backends']=='CUDA'
    assert (a['n_prompt'],a['n_gen'],a['n_threads'],a['n_batch'],a['n_ubatch'],a['n_gpu_layers'])==(n,128,4 if j==1 else 14,2048,1024 if j==2 else 512,-1)
    assert read(p/'command.json')[3:]==['-p','0','-n','0','-pg',f'{n},128','-r','5','-o','json']+[[],['-t','4'],['-ub','1024']][j]
    x=[v/1e6 for v in a['samples_ns']]
    assert len(x)==5 and x==z['samples']==json.loads(r['samples'])
    g=read(p/'gpu.json')
    t=list(csv.reader((p/'gpu.csv').read_text().splitlines()))
    i=g['idle_count'];mem=[float(v[4]) for v in t]
    assert i>=5 and max(float(v[6]) for v in t[:i])<=20 and len(t)==i+g['active_count']
    assert all(read(p/file)['ac'] for file in ('power.json','end.json'))
    delta=max(mem[i:])-st.mean(mem[:i])
    assert 0<delta==g['delta_mib']<4096
    for k,v in dict(mean=st.mean(x),sd=st.stdev(x),delta=delta).items():assert v==z[k]==float(r[k])
    means.append(st.mean(x))
    print(r['id'],means[-1],st.stdev(x),delta,means[0]/means[-1])
 assert max(means[0]/v for v in means)<1.01 and report['keep']=='default'
print('OK',len(m),'mapped files')

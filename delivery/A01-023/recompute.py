"""Python 3.11+, read-only unless --write is explicitly supplied."""
from pathlib import Path
import csv,json,sys,statistics as st,hashlib,io
d=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
env=read(d/'env.json')
assert env['plan_sha256']==sha(d/'plan.json')
plan=read(d/'plan.json')
assert plan['order']==['AB','BA','AB','BA','AB'] and len(plan['runs'])==10
assert plan['start']['ac'] and read(d/'end.json')['ac']
out=io.StringIO(newline='')
w=csv.writer(out,lineterminator='\n')
w.writerow(['round','order','default_id','selected_id','default_ms','selected_ms','selected_minus_default_ms','default_over_selected'])
series={'A':[],'B':[]}
ids={};timestamps=[];delta=[];idle=[];util=[];temps=[];devices=set()
for i,x in enumerate(plan['runs']):
    k=x['arm'];rid=x['run_id'];pair=i//2+1
    assert k=='ABBAABBAAB'[i] and x['pair']==pair and rid==f'A01-{23+i:03d}'
    p=d/'raw'/rid
    power=read(p/'power.json')
    assert power['ac'] and power['scheme']=='Performance'
    cmd=read(p/'command.json')
    assert cmd==x['argv'] and cmd[3:]==([] if k=='A' else ['-ngl','99','-t','4','-b','512','-ub','512','-v'])+['-p','0','-n','0','-pg','512,128','-r','1','-o','json']
    r,=read(p/'pg.json')
    timestamps.append(r['test_time'])
    assert cmd[2]==r['model_filename'] and cmd[2].endswith('q4.gguf' if k=='A' else 'q8.gguf')
    assert [r[z] for z in ('n_threads','n_gpu_layers','n_batch','n_ubatch')]==([14,-1,2048,512] if k=='A' else [4,99,512,512])
    assert [r[z] for z in ('n_prompt','n_gen','backends','build_number','build_commit')]==[512,128,'CUDA',13361,'96ffc6887']
    if k=='B':assert 'offloaded 29/29' in (p/'pg.log').read_text(encoding='utf8')
    gpu=read(p/'gpu.json')
    trace=list(csv.reader((p/'gpu.csv').read_text().splitlines(),skipinitialspace=True))
    devices.update(t[1] for t in trace)
    n=gpu['idle_count']
    assert gpu['gpu']==r['gpu_info'] and '4060' in gpu['gpu'] and len(trace)==n+gpu['active_count']
    idle.append(st.mean(float(t[4]) for t in trace[:n]))
    util.append(st.mean(float(t[6]) for t in trace[:n]))
    temps.append(max(float(t[7]) for t in trace[n:]))
    delta.append(max(float(t[4]) for t in trace[n:])-idle[-1])
    assert 0<delta[-1]==gpu['delta_mib'] and gpu['idle_mean_mib']==idle[-1]
    ns,=r['samples_ns']
    assert ns==r['avg_ns']>0
    series[k].append(ns/1e6);ids[k]=rid
    if i%2:
        a,b=series['A'][-1],series['B'][-1]
        w.writerow([pair,plan['order'][pair-1],ids['A'],ids['B'],a,b,round(b-a,6),a/b])
assert len(devices)==1 and timestamps==sorted(set(timestamps))
assert read(d/'diagnostic/command.json')==plan['runs'][0]['argv']+['-v']
assert 'offloaded 29/29' in (d/'diagnostic/pg.log').read_text(encoding='utf8')
a,b=series.values()
diff=[v-u for u,v in zip(a,b)]
stats=lambda x:dict(mean=st.mean(x),sample_sd=st.stdev(x),min=min(x),max=max(x))
summary=dict(default_ms=stats(a),selected_ms=stats(b),paired_delta_ms=stats(diff),ratio=st.mean(a)/st.mean(b),increase_pct=100*(st.mean(b)/st.mean(a)-1),idle_mib=idle,idle_util_pct=util,peak_c=temps,delta_mib=delta)
for name,body in [('pairs.csv',out.getvalue()),('summary.json',json.dumps(summary,indent=2))]:
    p=d/name
    if '--write' in sys.argv:
        with p.open('xb') as f:f.write(body.encode())
    assert p.read_bytes()==body.encode()
print(out.getvalue(),summary)

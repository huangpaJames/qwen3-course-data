"""Run once in a fresh m5-a under the Windows course root."""
import sys,ctypes,subprocess,csv,json,hashlib,datetime
from pathlib import Path
sys.path.insert(0,'llama.cpp/scripts')
import gpu_monitor,gpu_sweep,runner
d=Path('m5-a')
old=Path('m4-a')
def read(p):return json.loads(p.read_bytes())
def save(p,x):
    with p.open('x',encoding='utf8') as f:json.dump(x,f,indent=2)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def power():
    buf=ctypes.create_string_buffer(12)
    assert ctypes.windll.kernel32.GetSystemPowerStatus(buf)
    assert buf.raw[0]==1,'AC required'
    return dict(ac=True,battery_pct=buf.raw[2],scheme=subprocess.check_output(['powercfg','/getactivescheme']).decode('gbk',errors='replace').strip().split('(')[-1].rstrip(')'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
def execute(folder,args):
    save(folder/'command.json',args)
    with (folder/'pg.json').open('xb') as out,(folder/'pg.log').open('xb') as log:
        subprocess.run(args,stdout=out,stderr=log,check=True,timeout=300)
plan=[]
for i,arm in enumerate('ABBAABBAAB',23):
    rid=f'A01-{i:03d}'
    for r in [d,old,Path('qwen3-course-data'),Path('m3-local/rehearsal')]:
        assert not (r/'raw'/rid).exists()
    ref=old/'raw'/('A01-021' if arm=='A' else 'A01-022')
    cmd=read(ref/'commands.json')[1]
    assert cmd[cmd.index('-r')+1]=='5'
    cmd[cmd.index('-r')+1]='1'
    plan.append(dict(run_id=rid,arm=arm,pair=(i-23)//2+1,argv=cmd))
assert read(old/'selection.json')['screening']['selected']=='A01-019'
save(d/'plan.json',dict(order=['AB','BA','AB','BA','AB'],start=power(),A='default Q4_K_M',B='selected Q8_0',runs=plan,m4_selection=sha(old/'selection.json'),quality=sha(old/'quality.csv')))
models={}
for row in csv.DictReader((old/'models.csv').open()):
    digest=sha(Path('m3-local/weights')/row['filename'])
    assert digest==row['model_sha256']
    models[row['filename']]=digest
env=gpu_sweep.preflight()
save(d/'env.json',dict(env=env,models=models,plan_sha256=sha(d/'plan.json')))
for item in plan:
    folder=d/'raw'/item['run_id'];folder.mkdir(parents=True)
    save(folder/'power.json',power())
    with gpu_monitor.monitor(folder,{}):execute(folder,item['argv'])
    data,=read(folder/'pg.json')
    assert data['build_number']==13361 and data['backends']=='CUDA' and data['n_prompt']==512 and data['n_gen']==128 and len(data['samples_ns'])==1
    assert data['gpu_info']==read(folder/'gpu.json')['gpu'] and read(folder/'gpu.json')['delta_mib']>0
    if item['arm']=='B':
        assert set(runner.check_offload((folder/'pg.log').read_text(errors='replace'))['layers'])=={'29/29'}
    print(item['run_id'],data['samples_ns'],flush=True)
probe=d/'diagnostic';probe.mkdir()
execute(probe,plan[0]['argv']+['-v'])
assert set(runner.check_offload((probe/'pg.log').read_text(errors='replace'))['layers'])=={'29/29'}
save(d/'end.json',power())

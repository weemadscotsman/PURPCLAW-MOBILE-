# Paired local benchmarks. Commands are supplied by the maintainer, never read from issue text.
import argparse, hashlib, json, statistics, subprocess, time, pathlib
def measure(folder,command):
    start=time.perf_counter_ns()
    run=subprocess.run(command,cwd=folder,check=True,stdout=subprocess.PIPE,timeout=120)
    return (time.perf_counter_ns()-start)/1e6,hashlib.sha256(run.stdout).hexdigest()
def compare(base,candidate,command,repeats=7):
    if not command or repeats<3: raise ValueError('Supply a deterministic command and at least three trials')
    reference=measure(base,command)[1]
    if measure(candidate,command)[1]!=reference:raise ValueError('Warm-up output mismatch')
    times=[[],[]]
    for n in range(repeats):
        for i in ((0,1) if n%2==0 else (1,0)):
            ms,digest=measure((base,candidate)[i],command)
            if digest!=reference:raise ValueError('Output changed, timing rejected')
            times[i].append(round(ms,3))
    a,b=map(statistics.median,times)
    return {'paired_runs':repeats,'median_ms_A':a,'median_ms_B':b,'change_percent':round((b/a-1)*100,2),'ms':times}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('base',type=pathlib.Path)
    p.add_argument('candidate',type=pathlib.Path)
    p.add_argument('command',nargs=argparse.REMAINDER)
    args=p.parse_args()
    print(json.dumps(compare(args.base,args.candidate,args.command),indent=2))

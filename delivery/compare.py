from pathlib import Path
import json,sys,subprocess,statistics,time,os,hashlib
root=Path(__file__).resolve().parents[1]
android=(root/'settings.gradle.kts').exists()
targets=(['app/src/main/java','purpcluster/src/main/java'] if android else ['apps/web','apps/cli','apps/tui','apps/desktop','bin','lib','packages'])
suffix={'.js','.jsx','.ts','.tsx','.mjs','.cjs','.kt','.cpp','.xml','.css'}
def measure(ref):
    # Compare immutable trees with identical path rules, never run base or PR code here.
    raw=subprocess.check_output(['git','ls-tree','-lr','-z',ref,'--',*targets],cwd=root)
    files={}
    for entry in raw.split(b'\0'):
        if not entry:continue
        meta,name=entry.split(b'\t',1)
        path=name.decode('utf-8','replace')
        if Path(path).suffix in suffix and b' blob ' in meta and '/node_modules/' not in path:
            files[path]=int(meta.split()[-1])
    return files
def compare(a,b):
    before,after=measure(a),measure(b)
    if not after:raise SystemExit('No source in candidate')
    delta={p:n-before.get(p,0) for p,n in after.items()}
    return dict(base=a,candidate=b,source_bytes_A=sum(before.values()),source_bytes_B=sum(after.values()),
      file_count_A=len(before),file_count_B=len(after),growth=sorted([(n,p) for p,n in delta.items() if n>0],reverse=True)[:12],
      largest=sorted([(n,p) for p,n in after.items()],reverse=True)[:12])
if __name__=='__main__':
    report=compare(sys.argv[1],sys.argv[2])
    Path('comparison.json').write_text(json.dumps(report,indent=2))
    print('Source bytes A / B',report['source_bytes_A'],report['source_bytes_B'])

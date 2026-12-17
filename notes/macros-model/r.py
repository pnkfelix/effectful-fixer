import subprocess,sys
import os
F=os.environ.get('FIXPT','fixpt')
def t(name,src):
    open('t.fx','w').write(src+'\n')
    r=subprocess.run([F,'eval','t.fx'],capture_output=True,text=True,timeout=120)
    print('##',name); print(src); print('  =>'); print('\n'.join('  '+l[:500] for l in (r.stdout+r.stderr).strip().split('\n')))
exec(open(sys.argv[1]).read())

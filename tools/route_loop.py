import subprocess, os, sys
prio = []
for it in range(12):
    env = dict(os.environ, PRIO=','.join(prio))
    out = subprocess.run(['/usr/bin/python3', 'route.py', sys.argv[1], sys.argv[2]], capture_output=True, text=True, env=env).stdout
    fl = [l for l in out.splitlines() if l.startswith('FAILED_NETS=')][0].split('=', 1)[1]
    fails = [f for f in fl.split(',') if f]
    gfail = [l for l in out.splitlines() if l.startswith('tracks')][0]
    print(it, 'prio', prio, 'fails', fails, gfail[gfail.find('failed'):][:200])
    if not fails: break
    prio = fails + [p for p in prio if p not in fails]

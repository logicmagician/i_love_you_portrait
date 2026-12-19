python3 extract.py && python3 - <<'P'
import json
m=json.load(open('meta.json')); t=open('template.html').read()
t=t.replace('%%DATA%%',open('particles.b64').read()).replace('%%IW%%',str(m['w'])).replace('%%IH%%',str(m['h']))
open('index.html','w').write(t)
P

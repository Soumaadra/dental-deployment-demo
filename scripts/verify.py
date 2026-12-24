import json, time, urllib.request, urllib.parse
from pathlib import Path
import base64, os
from urllib.error import URLError

def fetch(url, auth=False):
    req=urllib.request.Request(url)
    if auth:
        password=os.getenv('GRAFANA_PASSWORD') or Path('.env').read_text().strip().split('=',1)[1]
        req.add_header('Authorization','Basic '+base64.b64encode(('student:'+password).encode()).decode())
    with urllib.request.urlopen(req,timeout=5) as res:
        return json.load(res)

for attempt in range(12):
    try:
        dashboard=fetch('http://127.0.0.1:3000/api/dashboards/uid/dental-demo',True)['dashboard']
        assert len(dashboard['panels'])>=3
        result={}
        for expr in ['up{job="dental-app"}']+[p['targets'][0]['expr'] for p in dashboard['panels']]:
            url='http://127.0.0.1:9090/api/v1/query?'+urllib.parse.urlencode({'query':expr})
            value=fetch(url)['data']['result']
            assert value and float(value[0]['value'][1])>0, expr
            result[expr]=value[0]['value'][1]
        print(dashboard['title'],result)
        Path('evidence/verified-panels.json').write_text(json.dumps(result,indent=2))
        break
    except (URLError,AssertionError):
        if attempt==11: raise
        time.sleep(2)

"""Run the same HTTP checks in Codespaces and CI."""
import json, os, time
from collections import Counter
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = os.getenv('BASE_URL', 'http://127.0.0.1:8000')
counts = Counter()

def check(path, expected, data=None):
    req = Request(base + path, data=data, headers={'Content-Type':'application/json'})
    try:
        response = urlopen(req, timeout=5)
    except HTTPError as exc:
        response = exc
    with response:
        if response.status != expected:
            raise RuntimeError(f'{path}: expected {expected}, received {response.status}')
        counts[expected] += 1
        return json.load(response)

for i in range(60):
    assert check('/health', 200)['database'] == 'ok'
    plan = check('/plans', 201, b'{"treatment":"crowns"}')
    assert plan in check('/plans', 200)
    if i % 5 == 0:
        check('/plans', 400, b'{}')
        check('/missing', 404)
    time.sleep(float(os.getenv('DEMO_INTERVAL','1')))
print('Ismail Adra | HTTP results', dict(counts), 'total', sum(counts.values()))

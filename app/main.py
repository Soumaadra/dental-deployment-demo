"""Synthetic dental planning demo. Never enter patient information."""
import json, logging, os, sqlite3, threading, time
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

logging.basicConfig(level=logging.INFO, format='%(message)s')
COUNTS = defaultdict(int)
DURATION = defaultdict(lambda: [0, 0.0])
LOCK = threading.Lock()
DB = os.environ.get('DB_PATH', 'plans.db')

def connect():
    conn = sqlite3.connect(DB, timeout=10)
    conn.execute('CREATE TABLE IF NOT EXISTS plans (id INTEGER PRIMARY KEY, treatment TEXT NOT NULL)')
    return conn

def metrics():
    lines = ['# HELP dental_requests_total Completed application requests.', '# TYPE dental_requests_total counter',
             '# HELP dental_request_duration_seconds Request duration.', '# TYPE dental_request_duration_seconds summary']
    with LOCK:
        for (method, route, status), count in sorted(COUNTS.items()):
            lines.append(f'dental_requests_total{{method="{method}",route="{route}",status="{status}"}} {count}')
        for route, (count, total) in sorted(DURATION.items()):
            lines.extend([f'dental_request_duration_seconds_count{{route="{route}"}} {count}',
                          f'dental_request_duration_seconds_sum{{route="{route}"}} {total}'])
    return '\n'.join(lines)+'\n'

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.handle_request()

    def do_POST(self):
        self.handle_request()

    def handle_request(self):
        start = time.perf_counter()
        path = urlsplit(self.path).path
        route = path if path in ('/', '/health', '/plans', '/metrics') else 'unmatched'
        status, content_type, payload = 200, 'application/json', {}
        try:
            if self.command == 'GET' and path == '/':
                payload = {'application':'Dental Planning Demo', 'student':'Ismail Adra',
                           'usage':'GET /plans or POST /plans with {"treatment":"crowns"}',
                           'notice':'Synthetic records only'}
            elif self.command == 'GET' and path == '/health':
                with connect() as db:
                    db.execute('SELECT 1').fetchone()
                payload = {'status':'ok', 'database':'ok'}
            elif self.command == 'GET' and path == '/metrics':
                content_type, payload = 'text/plain; version=0.0.4; charset=utf-8', metrics()
            elif self.command == 'GET' and path == '/plans':
                with connect() as db:
                    payload = [{'id':i, 'treatment':t} for i,t in db.execute('SELECT id,treatment FROM plans ORDER BY id')]
            elif self.command == 'POST' and path == '/plans':
                length = int(self.headers.get('Content-Length', '0'))
                if length < 1 or length > 4096:
                    raise ValueError('Body must be 1–4096 bytes')
                data = json.loads(self.rfile.read(length))
                if not isinstance(data, dict):
                    raise ValueError('Expected a JSON object')
                treatment = data.get('treatment')
                if treatment not in ('crowns', 'implants', 'bonding'):
                    raise ValueError('Choose crowns, implants or bonding')
                with connect() as db:
                    cur = db.execute('INSERT INTO plans(treatment) VALUES (?)', (treatment,))
                    payload = {'id':cur.lastrowid, 'treatment':treatment}
                status = 201
            else:
                status, payload = 404, {'error':'Route not found'}
        except (ValueError, UnicodeDecodeError) as exc:
            status, payload = 400, {'error':str(exc)}
        except Exception:
            status, payload = 500, {'error':'Internal server error'}
        duration = time.perf_counter()-start
        if path != '/metrics':
            with LOCK:
                COUNTS[(self.command, route, status)] += 1
                DURATION[route][0] += 1
                DURATION[route][1] += duration
        logging.log(logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO,
                    json.dumps({'student':'Ismail Adra','method':self.command,'route':route,
                                'level':('ERROR' if status >= 500 else 'WARNING' if status >= 400 else 'INFO'),
                                'status':status,'duration_seconds':round(duration,6)}))
        body = (payload if isinstance(payload,str) else json.dumps(payload)).encode()
        self.send_response(status)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0', int(os.environ.get('PORT','8000'))), Handler).serve_forever()

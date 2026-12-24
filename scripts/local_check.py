import os, tempfile, subprocess, sys, threading, json
from pathlib import Path
from urllib.request import urlopen
from http.server import ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import main
with tempfile.TemporaryDirectory() as temp:
    main.DB = temp+'/demo.db'
    def start():
        server=ThreadingHTTPServer(('127.0.0.1',0),main.Handler)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        return server,'http://127.0.0.1:'+str(server.server_port)
    srv,url=start()
    subprocess.run([sys.executable,'scripts/traffic.py'],env=dict(os.environ, BASE_URL=url, DEMO_INTERVAL='0'),check=True)
    print(urlopen(url+'/metrics').read().decode())
    srv.shutdown()
    srv.server_close()
    srv,url=start()
    assert len(json.load(urlopen(url+'/plans')))==60
    print('60 records after reopening SQLite with a new HTTP server')
    srv.shutdown()
    srv.server_close()

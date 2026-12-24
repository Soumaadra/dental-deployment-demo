import json, tempfile, threading, unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from app import main

class ApplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        main.DB = str(Path(cls.temp.name)/'test.db')
        cls.server = ThreadingHTTPServer(('127.0.0.1',0),main.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.base = f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join(); cls.temp.cleanup()
    def request(self,path,data=None):
        req=Request(self.base+path, data=data, headers={'Content-Type':'application/json'})
        try:
            with urlopen(req,timeout=3) as response:
                return response.status,response.read().decode()
        except HTTPError as error:
            return error.code,error.read().decode()
    def test_health(self):
        status,body=self.request('/health')
        self.assertEqual(status,200);self.assertEqual(json.loads(body)['database'],'ok')
    def test_create_and_read(self):
        status,body=self.request('/plans',b'{"treatment":"crowns"}')
        self.assertEqual(status,201)
        created=json.loads(body)
        self.assertIn(created,json.loads(self.request('/plans')[1]))
    def test_invalid_input(self):
        for body in (b'{}', b'[]', b'broken', b'{"treatment":"unknown"}'):
            self.assertEqual(self.request('/plans',body)[0],400)
    def test_missing_route_and_metrics(self):
        self.assertEqual(self.request('/missing')[0],404)
        status,body=self.request('/metrics')
        self.assertEqual(status,200)
        self.assertIn('route="unmatched",status="404"',body)
    def test_database_failure(self):
        old=main.DB
        try:
            main.DB='/missing-directory/database.db'
            self.assertEqual(self.request('/health')[0],500)
        finally:
            main.DB=old

if __name__=='__main__': unittest.main()

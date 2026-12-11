import io, re, sqlite3, tempfile, unittest
from pathlib import Path
from http.cookies import SimpleCookie
from urllib.parse import urlencode
from app import Application

class WebTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'hai.db'
        self.app=Application(self.path,'a-test-password-123456','a'*40,secure=False); self.cookies={}
    def tearDown(self): self.tmp.cleanup()
    def request(self,path='/',method='GET',data=None):
        path,_,query=path.partition('?'); payload=urlencode(data or {}).encode(); response={}
        env={'PATH_INFO':path,'QUERY_STRING':query,'REQUEST_METHOD':method,'CONTENT_LENGTH':str(len(payload)),'CONTENT_TYPE':'application/x-www-form-urlencoded','wsgi.input':io.BytesIO(payload),'HTTP_COOKIE':'; '.join(f'{k}={v}' for k,v in self.cookies.items())}
        def start(s,h): response.update(status=s,headers=h)
        response['body']=b''.join(self.app(env,start))
        for k,v in response['headers']:
            if k=='Set-Cookie':
                c=SimpleCookie(); c.load(v)
                for name,m in c.items(): self.cookies[name]=m.value
        return response
    def field(self,r,k): return re.search(rb'name="'+k.encode()+rb'" value="([^"]+)"',r['body']).group(1).decode()
    def login(self):
        r=self.request('/login'); r=self.request('/login','POST',{'csrf':self.field(r,'csrf'),'password':'a-test-password-123456'}); self.assertTrue(r['status'].startswith('303'))
    def test_auth_and_health(self):
        self.assertTrue(self.request('/')['status'].startswith('303'))
        self.assertEqual(self.request('/health')['body'],b'ok\n')
        self.assertTrue(self.request('/memory/add','POST')['status'].startswith('401'))
        self.login(); self.assertIn(b'Build your capability',self.request('/')['body'])
        r=self.request('/'); self.request('/logout','POST',{'csrf':self.field(r,'csrf')}); self.assertTrue(self.request('/')['status'].startswith('303'))
    def test_memory_csrf_and_escaping(self):
        self.login(); self.assertTrue(self.request('/memory/add','POST',{'topic':'GPIO','body':'LED','csrf':'bad'})['status'].startswith('403'))
        csrf=self.field(self.request('/memory'),'csrf'); self.request('/memory/add','POST',{'csrf':csrf,'topic':'GPIO','body':'<script>LED</script>'})
        r=self.request('/memory?q=LED'); self.assertIn(b'&lt;script&gt;LED',r['body']); self.assertNotIn(b'<script>',r['body'])
        self.request('/memory/delete','POST',{'csrf':csrf,'id':'1'}); self.assertIn(b'No matching notes',self.request('/memory')['body'])
    def test_quiz_and_replay(self):
        self.login(); r=self.request('/quiz?mode=guided&form=A'); data={'csrf':self.field(r,'csrf'),'ticket':self.field(r,'ticket'),'mode':'guided','form':'A','a0':'output','a1':'5','a2':'1010','a3':'0','a4':'100','h0':'1'}
        r=self.request('/quiz','POST',data); self.assertIn(b'5/5',r['body']); self.assertIn(b'1 self-reported hints',r['body']); self.request('/quiz','POST',data)
        with sqlite3.connect(self.path) as db: self.assertEqual(db.execute('select count(*) from attempts').fetchone()[0],1)
        r=self.request('/quiz?mode=human&form=B'); self.assertNotIn(b'Reveal hint',r['body'])
    def test_backup_and_persistence(self):
        self.login(); csrf=self.field(self.request('/memory'),'csrf'); self.request('/memory/add','POST',{'csrf':csrf,'topic':'test','body':'persist'})
        r=self.request('/backup','POST',{'csrf':csrf}); dest=Path(self.tmp.name)/'backup.db'; dest.write_bytes(r['body'])
        with sqlite3.connect(dest) as db: self.assertEqual(db.execute('select body from notes').fetchone()[0],'persist')
        self.app=Application(self.path,'a-test-password-123456','a'*40,secure=False); self.assertIn(b'persist',self.request('/memory')['body'])
    def test_wrong_password(self):
        r=self.request('/login'); self.assertTrue(self.request('/login','POST',{'csrf':self.field(r,'csrf'),'password':'wrong'})['status'].startswith('401'))
    def test_secure_cookie(self):
        self.app.secure=True; r=self.request('/login'); self.assertTrue(any('Secure' in v for k,v in r['headers'] if k=='Set-Cookie'))

if __name__=='__main__': unittest.main()

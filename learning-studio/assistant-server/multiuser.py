"""Invite-only administrator-provisioned accounts, separate SQLite workspaces."""
import os, re, time, hashlib, hmac, secrets, sqlite3, threading, getpass, argparse
from pathlib import Path
from contextlib import closing
from http.cookies import SimpleCookie
from urllib.parse import parse_qs
from app import Application, E

def accounts(root):
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(root/'accounts.db',timeout=10)
    db.executescript('''CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, uid TEXT UNIQUE NOT NULL, salt TEXT NOT NULL, pw TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS sessions(digest TEXT PRIMARY KEY,uid TEXT NOT NULL,expires INTEGER NOT NULL);''')
    return db

def derive(password,salt): return hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=2**14,r=8,p=1,dklen=32).hex()
def provision(root,user,password):
    user=user.strip().lower()
    if not re.fullmatch(r'[a-z0-9][a-z0-9_.-]{2,63}',user) or not 16<=len(password)<=512: raise ValueError('Use a 3–64 character username and a password of 16–512 characters.')
    uid=secrets.token_hex(16); salt=secrets.token_hex(16)
    with closing(accounts(root)) as db, db: db.execute('INSERT INTO users VALUES(?,?,?,?)',(user,uid,salt,derive(password,salt)))
    return uid

def digest(t): return hashlib.sha256(t.encode()).hexdigest()

class MultiUser:
    def __init__(self,root,secret,secure=True):
        self.root=Path(root); self.secret=secret; self.secure=secure; self.lock=threading.Lock(); self.failures=[]
        self.helper=Application(self.root/'_control.db',secrets.token_hex(32),secret,secure)
        with closing(accounts(root)): pass
    def workspace(self,uid):
        if not re.fullmatch('[a-f0-9]{32}',uid): raise ValueError('Invalid account.')
        s=hmac.new(self.secret.encode(),('workspace:'+uid).encode(),hashlib.sha256).hexdigest()
        return Application(self.root/'workspaces'/uid/'hai.db',secrets.token_hex(32),s,self.secure)
    def login(self,start,message='',status='200 OK'):
        h=self.helper; nonce=h.issue('login')
        body=f'<div class="panel login"><h1>HUMANOVA</h1><p>Private human development workspace. Thank you for investing in yourself.</p><p>{E(message)}</p><form method="post" action="/login">{h.csrf_field(nonce)}<label>Username<input name="username" required autocomplete="username" maxlength="64"></label><label>Password<input type="password" name="password" required autocomplete="current-password" maxlength="512"></label><button>Sign in</button></form><p>Accounts are created by your server administrator.</p></div>'
        return h.response(start,h.page('Sign in',body),status,[h.cookie('hai_login',nonce,600)])
    def __call__(self,env,start):
        h=self.helper; path=env.get('PATH_INFO','/'); method=env.get('REQUEST_METHOD','GET'); cookies=SimpleCookie()
        try: cookies.load(env.get('HTTP_COOKIE',''))
        except Exception: pass
        token=cookies['hai_session'].value if 'hai_session' in cookies else ''; uid=None
        if path in ('/health','/brand.svg') and method=='GET': return h(env,start)
        if len(token)<=256 and token:
            with closing(accounts(self.root)) as db:
                row=db.execute('SELECT sessions.uid FROM sessions JOIN users ON users.uid=sessions.uid WHERE digest=? AND expires>?',(digest(token),int(time.time()))).fetchone()
                if row: uid=row[0]
        if path=='/login':
            if method=='GET': return h.redirect(start,'/') if uid else self.login(start)
            if method!='POST': return h.response(start,'Method not allowed','405 Method Not Allowed')
            try:
                n=int(env.get('CONTENT_LENGTH') or '0')
                if not 0<=n<=8192 or not env.get('CONTENT_TYPE','').startswith('application/x-www-form-urlencoded'): raise ValueError()
                f={k:v[-1] for k,v in parse_qs(env['wsgi.input'].read(n).decode(),max_num_fields=10).items()}
            except (ValueError,UnicodeError): return h.response(start,'Invalid form','400 Bad Request')
            nonce=cookies['hai_login'].value if 'hai_login' in cookies else ''
            if not h.valid(nonce,'login',600) or not hmac.compare_digest(f.get('csrf','').encode(),h.sign('csrf:'+nonce).encode()): return self.login(start,'Expired form.','403 Forbidden')
            with self.lock:
                now=time.monotonic(); self.failures=[x for x in self.failures if now-x<60]
                if len(self.failures)>=10: return self.login(start,'Too many attempts; try again later.','429 Too Many Requests')
                user=f.get('username','').strip().lower(); pw=f.get('password','')
                with closing(accounts(self.root)) as db:
                    row=db.execute('SELECT uid,salt,pw FROM users WHERE username=?',(user,)).fetchone()
                result=derive(pw[:512],row[1] if row else '00'*16)
                if not row or len(pw)>512 or not hmac.compare_digest(result,row[2]):
                    self.failures.append(now); return self.login(start,'Incorrect credentials.','401 Unauthorized')
                self.failures=[]
            app=self.workspace(row[0]); new=app.issue('session')
            with closing(accounts(self.root)) as db, db:
                db.execute('DELETE FROM sessions WHERE expires<=? OR digest=?',(int(time.time()),digest(token)))
                db.execute('INSERT INTO sessions VALUES(?,?,?)',(digest(new),row[0],int(time.time())+43200))
            return h.redirect(start,'/',[h.cookie('hai_session',new,43200),h.cookie('hai_login','',0)])
        if not uid: return h.redirect(start,'/login') if method=='GET' else h.response(start,'Sign in required','401 Unauthorized')
        app=self.workspace(uid)
        def wrapped(status,headers,exc_info=None):
            if path=='/logout' and method=='POST' and status.startswith('303'):
                with closing(accounts(self.root)) as db, db: db.execute('DELETE FROM sessions WHERE digest=?',(digest(token),))
            return start(status,headers,exc_info) if exc_info else start(status,headers)
        return app(env,wrapped)

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Provision a private HUMANOVA account'); p.add_argument('username'); p.add_argument('--root',default=os.environ.get('HAI_USERS_DIR','data/accounts')); a=p.parse_args(); pw=getpass.getpass('New password: ')
    if pw!=getpass.getpass('Confirm password: '): raise SystemExit('Passwords differ.')
    provision(a.root,a.username,pw); print('Account created.')

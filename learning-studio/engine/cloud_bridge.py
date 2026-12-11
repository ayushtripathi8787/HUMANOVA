"""Adapter for the existing learning routes. Site sign-in owns authentication."""
from contextlib import closing
import json, secrets
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import app, hai, dynamic_learning, skill_quest

DB = Path('/workspace.db')
studio = app.Application.__new__(app.Application)
studio.db_path, studio.secret = DB, secrets.token_hex(32).encode()
session = studio.issue('session')
studio.page = lambda title, body, token=None: json.dumps(dict(title=title,html=body))

def summary():
    with closing(hai.connect(DB)) as db:
        dynamic_learning.init(db)
        rows=db.execute('SELECT id,slug FROM dynamic_lessons ORDER BY id DESC LIMIT 200').fetchall()
        due=db.execute("SELECT count(*) FROM dynamic_reviews WHERE due<=date('now')").fetchone()[0]
    return json.dumps(dict(lessons=rows,due=due))

def render(method,url,encoded):
    parsed=urlsplit(url)
    fields={k:v[-1] for k,v in parse_qs(encoded,keep_blank_values=True,max_num_fields=100).items()}
    result={}
    def start(status,headers):
        result.update(status=int(status.split()[0]),location=dict(headers).get('Location'))
    with closing(hai.connect(DB)) as db:
        if method=='POST' and parsed.path=='/studio/open':
            slug=fields.get('slug')
            if slug not in dynamic_learning.TOPICS:raise ValueError('Unknown lab')
            dynamic_learning.init(db)
            row=db.execute("SELECT id FROM dynamic_lessons WHERE slug=? AND mode='built-in' ORDER BY id DESC LIMIT 1",(slug,)).fetchone()
            ident=row[0] if row else dynamic_learning.make(db,{'topic':dynamic_learning.TOPICS[slug]['title']})
            return json.dumps(dict(status=303,location=f'/dynamic/view?id={ident}'))
        raw=b''.join(studio.route(db,{'QUERY_STRING':parsed.query},start,parsed.path,method,fields,session))
        if raw:
            try: result.update(json.loads(raw))
            except ValueError: result.update(title='Activity',html=app.E(raw.decode()))
    return json.dumps(result)

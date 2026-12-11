import tempfile, unittest, os
from unittest.mock import patch
from pathlib import Path
from test_cloud import WebTest
import career_coach, integrations, multiuser, hai
from contextlib import closing

class CoachTest(WebTest):
    def test_role_journal_tree(self):
        self.login(); csrf=self.field(self.request('/coach'),'csrf')
        data={'csrf':csrf,'title':'R&D','field':'Embedded systems','goal':'Build firmware','hours':'3','budget':'1000','currency':'INR','access':'Simulator'}
        self.assertIn('303',self.request('/coach/add','POST',data)['status'])
        data['title']='Side project'; self.request('/coach/add','POST',data)
        for i in (1,2): self.request('/coach/event','POST',{'csrf':csrf,'id':i,'kind':'Problem','description':'Debug firmware error','skill':'','outcome':'Failed test'})
        self.assertIn(b'technical debugging',self.request('/coach')['body'])
        r=self.request('/coach/view?id=1'); self.assertIn(b'Dynamic skill evolution tree',r['body']); self.assertIn(b'Next quest',r['body'])
        self.assertIn('400',self.request('/coach/node','POST',{'csrf':csrf,'id':1,'skill':'C programming','prerequisite':'C programming','state':'Learning'})['status'])
        self.request('/coach/delete','POST',{'csrf':csrf,'id':1,'confirm':'1'}); self.assertIn('400',self.request('/coach/view?id=1')['status'])
    def test_material_and_jobs(self):
        self.login(); csrf=self.field(self.request('/coach'),'csrf')
        r=self.request('/coach/material','POST',{'csrf':csrf,'notes':'Digital logic uses AND gates and binary signals to solve practical circuit problems.'}); self.assertIn(b'Candidate concepts',r['body'])
        with patch.dict(os.environ,{'YOUTUBE_API_KEY':'test'}),patch('integrations.fetch',return_value={'items':[{'snippet':{'title':'Example','description':'GPIO input and output'},'contentDetails':{'duration':'PT10M','caption':'true'}}]}):
            r=self.request('/coach/material','POST',{'csrf':csrf,'url':'https://youtu.be/abcdefghijk','lookup':'1'}); self.assertIn(b'PT10M',r['body'])
        with patch('integrations.jobs',return_value=([{'title':'Engineer','salary_min':10,'salary_max':20,'salary_is_predicted':'0','redirect_url':'https://example.com/'}],1)):
            r=self.request('/coach/opportunities','POST',{'csrf':csrf,'country':'in','query':'Engineer'}); self.assertIn(b'Engineer',r['body']); self.assertIn(b'Median midpoint',r['body'])
        with self.assertRaises(ValueError): integrations.video_id('https://evil.example/watch?v=abcdefghijk')

class MultiTest(WebTest):
    def setUp(self):
        super().setUp(); self.root=Path(self.tmp.name)/'users'; self.app=multiuser.MultiUser(self.root,'b'*40,False)
        multiuser.provision(self.root,'alice','alice-password-123456'); multiuser.provision(self.root,'bobby','bobby-password-123456')
    def signin(self,name):
        self.cookies={}; r=self.request('/login'); r=self.request('/login','POST',{'csrf':self.field(r,'csrf'),'username':name,'password':name+'-password-123456'}); self.assertIn('303',r['status'])
    def test_isolation_and_revocation(self):
        self.signin('alice'); csrf=self.field(self.request('/memory'),'csrf'); self.request('/memory/add','POST',{'csrf':csrf,'topic':'Alice secret','body':'private data'}); old=self.cookies.copy(); self.assertIn(b'Alice secret',self.request('/memory')['body'])
        self.request('/logout','POST',{'csrf':csrf}); self.cookies=old; self.assertIn('303',self.request('/memory')['status'])
        self.signin('bobby'); self.assertNotIn(b'Alice secret',self.request('/memory')['body']); self.assertIn('403',self.request('/memory/add','POST',{'csrf':csrf,'topic':'bad','body':'bad'})['status'])
    # Inherited single-user tests intentionally disabled; existing WebTest covers legacy.
    test_auth_and_health=None; test_memory_csrf_and_escaping=None; test_quiz_and_replay=None; test_backup_and_persistence=None; test_wrong_password=None; test_secure_cookie=None

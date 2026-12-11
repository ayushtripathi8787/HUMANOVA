import unittest, sqlite3
from test_cloud import WebTest
import interests as i
import cognition as c

class InterestTest(WebTest):
    def test_interest_flow(self):
        self.login(); page=self.request('/interests'); csrf=self.field(page,'csrf')
        self.assertIn(b'Lawyer',page['body']); self.assertIn(b'Electronics engineer',page['body'])
        f={'csrf':csrf,'consent':'1','primary':'Lawyer','secondary':'Electronics engineer','context':'auto','career_note':'<script>my interest</script>'}
        for key,_,_ in i.QUESTIONS: f['i_'+key]='engineering'
        self.assertTrue(self.request('/interests','POST',dict(f,consent='0'))['status'].startswith('400'))
        self.assertTrue(self.request('/interests','POST',dict(f,primary='invalid'))['status'].startswith('400'))
        self.assertTrue(self.request('/interests','POST',f)['status'].startswith('303'))
        page=self.request('/interests'); self.assertIn(b'6 of 6',page['body']); self.assertIn(b'&lt;script&gt;my interest',page['body'])
        with sqlite3.connect(self.path) as db:
            self.assertEqual(i.active(db),'law'); self.assertEqual(i.profile(db)['suggested'],'engineering')
        assess={'csrf':csrf,'consent':'1'}
        for k,q,opts in c.SURVEY: assess['s_'+k]='0'
        for k,q,opts,ans,*_ in c.TASKS: assess.update({'a_'+k:str((ans+1)%len(opts)),'c_'+k:'1'})
        self.assertTrue(self.request('/cognition','POST',assess)['status'].startswith('303'))
        self.assertIn(b'case files',self.request('/cognition')['body'])
        self.request('/interests','POST',dict(f,context='engineering'))
        self.assertIn(b'test boards',self.request('/cognition')['body'])
        self.assertTrue(self.request('/cognition/practice','POST',{'csrf':csrf,'skill':'logic','context':'law','answer':'0'})['status'].startswith('400'))
        self.assertIn(b'Correct',self.request('/cognition/practice','POST',{'csrf':csrf,'skill':'logic','context':'engineering','answer':'0'})['body'])
        self.request('/interests/delete','POST',{'csrf':csrf})
        with sqlite3.connect(self.path) as db: self.assertIsNone(i.profile(db))
    def test_neutral_and_ambiguous(self):
        self.login(); csrf=self.field(self.request('/interests'),'csrf')
        f={'csrf':csrf,'consent':'1','primary':'Undecided','i_activity':'law','i_problem':'engineering'}
        self.request('/interests','POST',f)
        with sqlite3.connect(self.path) as db:
            self.assertIsNone(i.active(db)); self.assertIsNone(i.profile(db)['suggested'])
        self.request('/interests','POST',dict(f,i_problem='law'))
        with sqlite3.connect(self.path) as db: self.assertEqual(i.active(db),'law')
        self.request('/interests','POST',dict(f,context='neutral',primary='Lawyer'))
        with sqlite3.connect(self.path) as db: self.assertIsNone(i.active(db))
    def test_context_bank(self):
        for domain in i.DOMAINS:
            for task in c.TASKS:
                t=i.contextualize(task,domain)
                self.assertEqual(t[0],task[0]); self.assertIn(t[7],range(len(t[6])))
                self.assertNotEqual(t[5],task[5])

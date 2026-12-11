import sqlite3, unittest
from test_cloud import WebTest
import interests as i
import career_detail as d
import cognition as c

class CareerDetailTest(WebTest):
    def test_catalog(self):
        self.assertEqual(set(d.BRANCHES),set(i.CAREERS))
        self.assertTrue(all(len(v)>=4 for v in d.BRANCHES.values()))
        self.assertEqual(set(d.WORK),set(i.DOMAINS))
        self.assertEqual(set(d.SKILLS),set(i.DOMAINS))
    def test_branch_flow(self):
        self.login(); csrf=self.field(self.request('/interests'),'csrf')
        base={'csrf':csrf,'consent':'1','primary':'Electronics engineer'}
        self.assertTrue(self.request('/interests','POST',base)['status'].startswith('303'))
        page=self.request('/interests/detail'); self.assertIn(b'VLSI / semiconductor design',page['body']); self.assertIn(b'Firmware development',page['body']); self.assertNotIn(b'Criminal law',page['body'])
        detail={'csrf':csrf,'consent':'1','career':'Electronics engineer','branch':'Embedded systems','work':'Firmware development','skill':'Embedded programming','goal':d.GOALS['evidence'],'project_note':'<script>build a prototype</script>','stage':d.STAGES[2],'level':d.LEVELS[1]}
        for invalid in [dict(detail,branch='Criminal law'),dict(detail,career='Lawyer'),dict(detail,consent='0'),dict(detail,project_note='x'*601)]:
            self.assertTrue(self.request('/interests/detail','POST',invalid)['status'].startswith('400'))
        self.assertTrue(self.request('/interests/detail','POST',detail)['status'].startswith('303'))
        page=self.request('/interests'); self.assertIn(b'Embedded systems',page['body']); self.assertIn(b'&lt;script&gt;build a prototype',page['body'])
        self.request('/interests','POST',base)
        with sqlite3.connect(self.path) as db: self.assertEqual(i.profile(db)['detail']['branch'],'Embedded systems')
        f={'csrf':csrf,'consent':'1'}
        for k,_,opts in c.SURVEY: f['s_'+k]='0'
        for k,_,opts,ans,*_ in c.TASKS: f.update({'a_'+k:str((ans+1)%len(opts)),'c_'+k:'1'})
        self.request('/cognition','POST',f)
        page=self.request('/cognition'); self.assertIn(b'Next practice: Evidence',page['body']); self.assertIn(b'timing measurement',page['body'])
        context=self.field(page,'context')
        self.request('/interests/detail','POST',dict(detail,branch='PCB and hardware design'))
        self.assertTrue(self.request('/cognition/practice','POST',{'csrf':csrf,'skill':'evidence','context':context,'answer':'0'})['status'].startswith('400'))
        page=self.request('/cognition'); self.assertIn(b'prototype measurement',page['body'])
        self.assertIn(b'Correct',self.request('/cognition/practice','POST',{'csrf':csrf,'skill':'evidence','context':self.field(page,'context'),'answer':'0'})['body'])
        self.request('/interests','POST',dict(base,primary='Lawyer'))
        self.assertIn(b'Corporate law',self.request('/interests/detail')['body'])
        with sqlite3.connect(self.path) as db: self.assertNotIn('detail',i.profile(db))
        self.request('/interests/delete','POST',{'csrf':csrf})
        with sqlite3.connect(self.path) as db: self.assertIsNone(i.profile(db))
    def test_other_and_override(self):
        self.login(); csrf=self.field(self.request('/interests'),'csrf')
        self.request('/interests','POST',{'csrf':csrf,'consent':'1','primary':'Other','context':'neutral'})
        f={'csrf':csrf,'consent':'1','career':'Other','branch':d.OTHER,'branch_note':'Marine engineering','work_note':'Work on ocean sensors'}
        self.assertTrue(self.request('/interests/detail','POST',f)['status'].startswith('303'))
        with sqlite3.connect(self.path) as db: self.assertEqual(i.current_detail(db),{}); self.assertEqual(i.profile(db)['detail']['branch_note'],'Marine engineering')

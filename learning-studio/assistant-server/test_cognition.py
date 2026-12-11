import sqlite3, unittest
import cognition as c
from test_cloud import WebTest

class CognitiveWebTest(WebTest):
    def test_learning_profile(self):
        self.login(); r=self.request('/cognition'); csrf=self.field(r,'csrf')
        self.assertIn(b'not an IQ test',r['body'])
        f={'csrf':csrf,'consent':'1'}
        for k,q,opts in c.SURVEY: f.update({'s_'+k:'0','x_'+k:'<script>private note</script>'})
        for k,q,opts,ans,*_ in c.TASKS: f.update({'a_'+k:str((ans+1)%len(opts)),'c_'+k:'1','r_'+k:'my reasoning'})
        self.assertTrue(self.request('/cognition','POST',dict(f,consent='0'))['status'].startswith('400'))
        self.assertTrue(self.request('/cognition','POST',f)['status'].startswith('303'))
        r=self.request('/cognition'); self.assertIn(b'&lt;script&gt;private note',r['body']); self.assertIn(b'Next practice: Logic',r['body'])
        r=self.request('/cognition/practice','POST',{'csrf':csrf,'skill':'logic','answer':'0','explanation':'rule applies'}); self.assertIn(b'Correct',r['body'])
        self.assertTrue(self.request('/cognition/practice','POST',{'csrf':csrf,'skill':'logic','answer':'0'})['status'].startswith('400'))
        self.assertIn(b'Next practice: Numeracy',self.request('/cognition')['body'])
        self.request('/cognition/delete','POST',{'csrf':csrf})
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM learner_profiles').fetchone()[0],0)
            self.assertEqual(db.execute('SELECT count(*) FROM learner_practice').fetchone()[0],0)

if __name__=='__main__': unittest.main()

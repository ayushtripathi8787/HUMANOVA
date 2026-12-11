import unittest, sqlite3
from test_cloud import WebTest
import interests as i
import career_detail as d
import future_routes as r
import cognition as c
from contextlib import closing

class FutureRoutesTest(WebTest):
    def base(self,career='Electronics engineer'):
        self.login(); csrf=self.field(self.request('/interests'),'csrf')
        self.request('/interests','POST',{'csrf':csrf,'consent':'1','primary':career})
        return {'csrf':csrf,'consent':'1','career':career,'branch':d.OTHER,'branch_note':'Photonic integrated circuits','related':'engineering','age':'23','access':r.FIELDS['access'][1],'benefit':r.FIELDS['benefit'][0],'budget':r.FIELDS['budget'][0],'exposure':r.FIELDS['exposure'][1],'time':r.FIELDS['time'][0],'evidence_note':'<script>read a datasheet</script>'}
    def test_custom_routes_and_age(self):
        f=self.base()
        self.assertIn(b'Age in years',self.request('/interests/detail')['body'])
        for invalid in [dict(f,age='17'),dict(f,age='121'),dict(f,age='twenty'),dict(f,branch_note=''),dict(f,related='invalid'),dict(f,access='invalid')]:
            self.assertTrue(self.request('/interests/detail','POST',invalid)['status'].startswith('400'))
        self.assertTrue(self.request('/interests/detail','POST',f)['status'].startswith('303'))
        page=self.request('/interests')['body']; self.assertIn(b'Future route explorer: Photonic integrated circuits',page); self.assertIn(b'&lt;script&gt;read a datasheet',page);self.assertNotIn(b'<script>',page)
        self.assertIn(b'Potential salary',page); self.assertIn(b'Potential prototypes',page)
        self.assertLess(page.index(b'Employment / apprenticeship</h3>'),page.index(b'Formal qualification</h3>'))
        for route in r.ROUTES:self.assertIn(r.E(route).encode(),page)
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(i.profile(db)['detail']['age'],23)
            self.assertEqual(i.active(db),'engineering')
        # custom branch used in real practice question
        g={'csrf':f['csrf'],'consent':'1'}
        for k,_,opts in c.SURVEY:g['s_'+k]='0'
        for k,_,opts,ans,*_ in c.TASKS:g.update({'a_'+k:str((ans+1)%len(opts)),'c_'+k:'1'})
        self.request('/cognition','POST',g)
        self.assertIn(b'Photonic integrated circuits',self.request('/cognition')['body'])
        self.request('/interests/delete','POST',{'csrf':f['csrf']})
        with closing(sqlite3.connect(self.path)) as db:self.assertIsNone(i.profile(db))
    def test_other_career_cross_domain(self):
        f=self.base('Other');f.update(related='computing',branch_note='Human-computer interaction',age='',route='Research and innovation')
        self.assertTrue(self.request('/interests/detail','POST',f)['status'].startswith('303'))
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(i.active(db),'computing'); self.assertEqual(i.current_detail(db)['branch_note'],'Human-computer interaction')
            self.assertNotIn('age',i.profile(db)['detail']); self.assertEqual(r.recommend(i.profile(db)['detail'])[0],'Research and innovation')
    def test_recommendation_is_not_age_based(self):
        self.assertEqual(r.recommend({'age':19,'benefit':r.FIELDS['benefit'][0]}),r.recommend({'age':70,'benefit':r.FIELDS['benefit'][0]}))

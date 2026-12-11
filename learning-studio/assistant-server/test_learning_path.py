import unittest, sqlite3
from contextlib import closing
import learning_path as lp
from test_cloud import WebTest

def sample(**kw):
    f=dict(course='Firmware course',goal='Build a controller',field='Embedded systems',status='In progress',access='Simulation / computer',preferred='evening',syllabus='C programming\nDigital logic and electronics',known='C programming',custom_topics='',constraints='Work',currency='INR',video_hours='20',watched_hours='10',speed='2',practice_hours='10',review_hours='5',weeks='12',budget='1000',course_cost='500',extra_cost='300',custom_hours='10',slot_morning='2',slot_afternoon='0',slot_evening='4',slot_commute='2',slot_weekend='2');f.update(kw);return f

class PlanningTest(unittest.TestCase):
    def test_calculation(self):
        a=lp.analyse(lp.validate(sample()));self.assertEqual(a['watching'],5);self.assertEqual(len(a['gaps']),4);self.assertEqual(a['focused'],97);self.assertEqual(a['total'],102);self.assertEqual(a['duration'],13);self.assertFalse(a['feasible']);self.assertTrue(a['affordable'])
    def test_custom_and_budget(self):
        a=lp.analyse(lp.validate(sample(field='Custom field',custom_topics='Topic A\nTopic B\nTopic A',syllabus='Topic A',known='',budget='100')));self.assertEqual(len(a['gaps']),1);self.assertFalse(a['affordable']);self.assertIn('budget',a['advice'])
    def test_invalid_and_zero(self):
        for f in [sample(video_hours='NaN'),sample(watched_hours='21'),sample(speed='0'),sample(field='Custom field')]:
            with self.assertRaises(ValueError): lp.validate(f)
        a=lp.analyse(lp.validate(sample(slot_morning='0',slot_evening='0',slot_weekend='0')));self.assertFalse(a['feasible']);self.assertEqual(a['focus_capacity'],0)
    def test_slot_report(self):
        with closing(sqlite3.connect(':memory:')) as db:
            lp.init(db);i=lp.save(db,sample());d=lp.get(db,i)
            for k,s in [('morning',70),('evening',90)]:
                for _ in range(3):lp.log(db,i,dict(slot=k,minutes='30',score=str(s),task='Recall'))
            self.assertEqual(lp.slot_report(db,i,d)[1],'evening');lp.delete(db,i,{'confirm':'1'});self.assertEqual(db.execute('select count(*) from learning_sessions').fetchone()[0],0)

class PathWebTest(WebTest):
    def test_workflow(self):
        self.assertTrue(self.request('/pathways')['status'].startswith('303'));self.login();csrf=self.field(self.request('/pathways'),'csrf');f=sample(csrf=csrf)
        self.assertTrue(self.request('/pathways/save','POST',f)['status'].startswith('303'));p=self.request('/pathways/view?id=1');self.assertIn(b'Skill gap map',p['body']);self.assertIn(b'Growth through your choices',p['body']);self.assertIn(b'97.0 h',p['body']);self.assertTrue(self.request('/pathways/log','POST',dict(csrf='bad',id=1))['status'].startswith('403'))
        self.assertTrue(self.request('/pathways/log','POST',dict(csrf=csrf,id=1,slot='evening',minutes='30',score='80',task='Recall'))['status'].startswith('303'))
        self.assertTrue(self.request('/pathways/save','POST',dict(f,watched_hours='15'))['status'].startswith('303'));self.assertIn(b'Earlier plan',self.request('/pathways/view?id=2')['body']);self.assertTrue(self.request('/pathways/delete','POST',dict(csrf=csrf,id=1,confirm='1'))['status'].startswith('303'))

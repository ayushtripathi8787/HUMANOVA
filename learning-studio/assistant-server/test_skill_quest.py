import sqlite3, unittest
from contextlib import closing
from test_cloud import WebTest
import skill_quest as q

class QuestTest(WebTest):
    def setup_quest(self, content='Digital logic uses gates to process binary inputs. An AND gate gives a high output when both inputs are high.', **kw):
        self.login(); csrf=self.field(self.request('/quests'),'csrf')
        data=dict(csrf=csrf,course='Digital Electronics',title='Logic gates',skill='Digital Electronics',kind='video',source='https://example.org/video',content=content); data.update(kw)
        r=self.request('/quests/add','POST',data); self.assertTrue(r['status'].startswith('303'),r['body']); return csrf, data
    def act(self,csrf,stage,**kw): return self.request('/quests/act','POST',dict(csrf=csrf,id='1',stage=stage,**kw))
    def test_level_carryover(self):
        self.assertEqual(q.level(0),(1,0,100)); self.assertEqual(q.level(100),(2,0,125)); self.assertEqual(q.level(110),(2,10,125)); self.assertEqual(q.level(225),(3,0,150))
    def test_quest_checked_and_duplicate(self):
        csrf,data=self.setup_quest(); self.assertIn(b'Content analysis',self.request('/quests/lesson?id=1')['body'])
        self.assertTrue(self.act(csrf,'application',answer='0',aided='no')['status'].startswith('400'))
        self.assertIn(b'+5 XP',self.act(csrf,'exposure',confirm='1')['body']); self.assertIn(b'Already completed',self.act(csrf,'exposure',confirm='1')['body'])
        self.assertIn(b'Not quite',self.act(csrf,'recall',answer='0',aided='no')['body']); self.assertIn(b'+20 XP',self.act(csrf,'recall',answer='1',aided='no')['body']); self.assertIn(b'+50 XP',self.act(csrf,'application',answer='0',aided='no')['body'])
        self.assertIn(b'75 lifetime XP',self.request('/quests')['body']); self.assertIn(b'70 from answer-checked',self.request('/quests')['body'])
        self.assertTrue(self.request('/quests/add','POST',dict(data,title='Duplicate',skill='Other'))['status'].startswith('400'))
        self.assertIn(b'1/2 correct attempts',self.request('/quests/lesson?id=1')['body'])
    def test_custom_and_delete(self):
        csrf,data=self.setup_quest('Contracts require careful reading and negotiation. Contracts establish obligations between parties and specify conditions for performance.',skill='<script>law</script>')
        p=self.request('/quests/lesson?id=1')['body']; self.assertIn(b'&lt;script&gt;law',p); self.assertNotIn(b'<script>',p)
        self.act(csrf,'exposure',confirm='1'); self.assertIn(b'No suitable checked task',self.request('/quests/lesson?id=1')['body']);
        self.assertIn(b'+10 XP',self.act(csrf,'reflection',answer='I learned that contract terms can define what each party must do and how disputes could be prevented.')['body'])
        self.assertTrue(self.request('/quests/delete','POST',dict(csrf=csrf,id=1,confirm='1'))['status'].startswith('303'))
        self.assertIn(b'No earned XP',self.request('/quests')['body'])
    def test_protected_and_aided(self):
        self.assertTrue(self.request('/quests')['status'].startswith('303')); csrf,_=self.setup_quest(); self.assertTrue(self.act('bad','exposure',confirm='1')['status'].startswith('403')); self.act(csrf,'exposure',confirm='1'); self.assertIn(b'+10 XP',self.act(csrf,'recall',answer='1',aided='yes')['body']); self.assertIn(b'+20 XP',self.act(csrf,'application',answer='0',aided='yes')['body'])
    def test_project_and_levels(self):
        csrf,_=self.setup_quest(); self.act(csrf,'exposure',confirm='1'); self.act(csrf,'reflection',answer='I can explain the concept and compare two gates using their input and output combinations with examples.'); self.act(csrf,'recall',answer='1',aided='no'); self.act(csrf,'application',answer='0',aided='no'); self.act(csrf,'project',answer='I constructed a logic gate truth table and checked every possible input combination with a simulator then recorded all results carefully.'); self.assertIn(b'Lv. 2',self.request('/quests')['body']); self.assertIn(b'100 lifetime XP',self.request('/quests')['body']); self.assertIn(b'0 / 125 XP',self.request('/quests')['body'])

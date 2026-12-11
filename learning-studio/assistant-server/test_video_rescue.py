import os,sqlite3
from unittest.mock import patch
from test_cloud import WebTest
import video_rescue

class RescueTest(WebTest):
    test_auth_and_health=None; test_memory_csrf_and_escaping=None; test_quiz_and_replay=None; test_backup_and_persistence=None; test_wrong_password=None; test_secure_cookie=None
    def test_local_and_check(self):
        self.assertIn('303',self.request('/rescue/video/binary.mp4')['status'])
        self.login(); r=self.request('/rescue?topic=binary'); self.assertIn(b'<video controls',r['body']); csrf=self.field(r,'csrf')
        r=self.request('/rescue/video/binary.mp4'); self.assertIn(('Content-Type','video/mp4'),r['headers']); self.assertIn(b'ftyp',r['body'][:20])
        self.assertIn('404',self.request('/rescue/video/unknown.mp4')['status'])
        self.assertIn('403',self.request('/rescue/check','POST',{'topic':'binary','answer':'1001'})['status'])
        for a,word in [('10',b'Not quite yet'),('1001',b'Correct.')]:
            r=self.request('/rescue/check','POST',{'csrf':csrf,'topic':'binary','answer':a}); self.assertIn(word,r['body'])
        with sqlite3.connect(self.path) as db: self.assertEqual(db.execute('SELECT correct FROM rescue_attempts ORDER BY id').fetchall(),[(0,),(1,)])
    def test_quest_trigger(self):
        self.login(); csrf=self.field(self.request('/quests'),'csrf'); self.request('/quests/add','POST',{'csrf':csrf,'course':'A','title':'B','skill':'Electronics','kind':'reading','content':'Binary numbers have place values that double with each position to the left.'})
        self.request('/quests/act','POST',{'csrf':csrf,'id':1,'stage':'exposure','confirm':'1'})
        for _ in range(2): self.request('/quests/act','POST',{'csrf':csrf,'id':1,'stage':'recall','answer':'wrong'})
        r=self.request('/quests/lesson?id=1'); self.assertIn(b'Two or more incorrect attempts',r['body']); self.assertIn(b'/rescue?topic=binary',r['body'])
    def test_unknown_and_provider(self):
        self.login(); r=self.request('/rescue?topic=Contract+law'); self.assertIn(b'No local clip',r['body']); csrf=self.field(r,'csrf')
        data=[{'items':[{'id':{'videoId':'abcdefghijk'}},{'id':{'videoId':'ABCDEFGHIJK'}}]},{'items':[{'id':'abcdefghijk','snippet':{'title':'Contract basics','channelTitle':'Example'},'contentDetails':{'duration':'PT2M20S'}},{'id':'ABCDEFGHIJK','contentDetails':{'duration':'PT8M'}}]}]
        with patch.dict(os.environ,{'YOUTUBE_API_KEY':'test'}),patch('integrations.fetch',side_effect=data):
            r=self.request('/rescue/search','POST',{'csrf':csrf,'topic':'Contract law'}); self.assertIn(b'2:20',r['body']); self.assertNotIn(b'ABCDEFGHIJK',r['body'])
        with patch.dict(os.environ,{'YOUTUBE_API_KEY':''}): self.assertIn('400',self.request('/rescue/search','POST',{'csrf':csrf,'topic':'Contract law'})['status'])
    def test_duration(self):
        self.assertEqual(video_rescue.seconds('PT3M20S'),200); self.assertEqual(video_rescue.seconds('PT1H'),3600)

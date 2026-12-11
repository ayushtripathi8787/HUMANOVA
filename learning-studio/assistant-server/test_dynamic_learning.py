import datetime as dt, os, sqlite3, unittest
from unittest.mock import patch
from test_cloud import WebTest
import dynamic_learning as d

class DynamicTest(WebTest):
    test_auth_and_health=None; test_memory_csrf_and_escaping=None; test_quiz_and_replay=None; test_backup_and_persistence=None; test_wrong_password=None; test_secure_cookie=None
    def start(self,topic='Binary',**kwargs):
        self.login(); self.csrf=self.field(self.request('/dynamic'),'csrf')
        data={'csrf':self.csrf,'topic':topic,'difficulty':'foundation',**kwargs}
        return self.request('/dynamic/new','POST',data)
    def test_adaptive_and_review(self):
        r=self.start(); self.assertTrue(r['status'].startswith('303'))
        r=self.request('/dynamic/view?id=1'); self.assertIn(b'Animated concept storyboard',r['body']); self.assertIn(b'Interactive simulation',r['body'])
        self.assertLess(r['body'].index(b'Core explanation'),r['body'].index(b'Animated concept storyboard'))
        r=self.request('/dynamic/check','POST',{'csrf':self.csrf,'id':1,'variant':0,'answer':'10'}); self.assertIn(b'Not quite yet',r['body']); self.assertLess(r['body'].index(b'Animated concept storyboard'),r['body'].index(b'Core explanation'))
        self.assertTrue(self.request('/dynamic/check','POST',{'csrf':self.csrf,'id':1,'variant':0,'answer':'1011'})['status'].startswith('400'))
        r=self.request('/dynamic/check','POST',{'csrf':self.csrf,'id':1,'variant':1,'answer':'12'}); self.assertIn(b'Next spaced review',r['body'])
        self.assertTrue(self.request('/dynamic/check','POST',{'csrf':self.csrf,'id':1,'variant':2,'answer':'111'})['status'].startswith('400'))
        with sqlite3.connect(self.path) as db: db.execute("UPDATE dynamic_reviews SET due='2000-01-01'")
        r=self.request('/dynamic/check','POST',{'csrf':self.csrf,'id':1,'variant':2,'answer':'111'}); self.assertIn(b'Correct.',r['body'])
        with sqlite3.connect(self.path) as db: self.assertEqual(db.execute('SELECT interval_days FROM dynamic_reviews').fetchone()[0],3)
    def test_simulation(self):
        self.start("Ohm's law"); r=self.request('/dynamic/sim','POST',{'csrf':self.csrf,'id':1,'a':'9','b':'3000'}); self.assertIn(b'3 mA',r['body'])
        for a,b in [('9','0'),('NaN','3000')]: self.assertTrue(self.request('/dynamic/sim','POST',{'csrf':self.csrf,'id':1,'a':a,'b':b})['status'].startswith('400'))
        self.assertEqual(d.simulation('digital-logic',{'a':'1','b':'1'})[1],'AND = 1; NAND = 0')
        self.assertIn('5 Hz',d.simulation('frequency',{'a':'0.2'})[1]); self.assertIn('00001001',d.simulation('binary',{'a':'9'})[1]); self.assertIn('Read logic 1',d.simulation('gpio',{})[1])
    def test_auth_delete(self):
        self.assertTrue(self.request('/dynamic')['status'].startswith('303')); self.start(); self.assertTrue(self.request('/dynamic/delete','POST',{'id':1,'confirm':'1'})['status'].startswith('403'))
        self.assertTrue(self.request('/dynamic/delete','POST',{'id':1,'confirm':'1','csrf':self.csrf})['status'].startswith('303')); self.assertTrue(self.request('/dynamic/view?id=1')['status'].startswith('400'))
    def test_custom_consent_validation(self):
        self.assertTrue(self.start('Contract law')['status'].startswith('400'))
        data={'csrf':self.csrf,'topic':'Contract law','difficulty':'example','provider':'1'}
        obj={k:'<script>example</script>' for k in ('plain','analogy','prereq','challenge','value','question','feedback')}; obj.update(answer='yes',steps=['one','two','three'],simulation={'kind':'linear','input_label':'x','output_label':'y','a':2,'b':1})
        with patch.dict(os.environ,{'HAI_TUTOR_URL':'https://example.test/v1/chat/completions','HAI_TUTOR_MODEL':'example'}),patch('dynamic_learning.provider',return_value=d.validate(obj)) as mock:
            self.assertTrue(self.request('/dynamic/new','POST',data)['status'].startswith('400')); mock.assert_not_called()
            data['consent']='1'; self.assertTrue(self.request('/dynamic/new','POST',data)['status'].startswith('303')); mock.assert_called_once()
            r=self.request('/dynamic/view?id=1'); self.assertIn(b'AI-generated, unverified',r['body']); self.assertIn(b'&lt;script&gt;',r['body']); self.assertNotIn(b'<script>',r['body'])
            r=self.request('/dynamic/sim','POST',{'csrf':self.csrf,'id':1,'a':'3'}); self.assertIn(b'= 7',r['body']); self.assertIn(b'AI-proposed numerical relationship',r['body'])
            r=self.request('/dynamic/check','POST',{'csrf':self.csrf,'id':1,'variant':0,'answer':'yes'}); self.assertIn(b'unverified AI feedback',r['body'])
            for _ in range(7): self.assertTrue(self.request('/dynamic/new','POST',data)['status'].startswith('303'))
            self.assertTrue(self.request('/dynamic/new','POST',data)['status'].startswith('400')); self.assertEqual(mock.call_count,8)
        with self.assertRaises(ValueError): d.validate({'plain':'invalid'})
    def test_builtin_variants(self):
        self.start('GPIO',difficulty='application'); r=self.request('/dynamic/view?id=1'); self.assertLess(r['body'].index(b'Interactive simulation'),r['body'].index(b'Core explanation'))
        for n in (0,1): self.request('/dynamic/check','POST',{'csrf':self.csrf,'id':1,'variant':n,'answer':'wrong'})
        r=self.request('/dynamic/view?id=1'); self.assertLess(r['body'].index(b'Check prerequisites'),r['body'].index(b'Core explanation'))

    def test_provider_contract(self):
        import json, io
        from unittest.mock import MagicMock
        obj={k:'example' for k in ('plain','analogy','prereq','challenge','value','question','answer','feedback')}; obj['steps']=['one','two','three']
        response=io.BytesIO(json.dumps({'choices':[{'message':{'content':json.dumps(obj)}}]}).encode())
        opener=MagicMock(); opener.open.return_value=response
        with patch.dict(os.environ,{'HAI_TUTOR_URL':'https://example.test/v1/chat/completions','HAI_TUTOR_MODEL':'example','HAI_TUTOR_KEY':'secret'}),patch('urllib.request.build_opener',return_value=opener):
            self.assertEqual(d.provider('math','example', 'foundation',2)['steps'],['one','two','three']); req=opener.open.call_args.args[0]; self.assertEqual(req.get_header('Authorization'),'Bearer secret'); self.assertIn(b'previous_attempts_on_topic',req.data)
        with self.assertRaises(ValueError): d.validate({**obj,'simulation':{'kind':'exec','input_label':'x','output_label':'y','a':1,'b':0}})
        with self.assertRaises(ValueError): d.validate({**obj,'simulation':{'kind':'linear','input_label':'x','output_label':'y','a':float('nan'),'b':0}})

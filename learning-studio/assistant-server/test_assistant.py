import os, json, sqlite3, unittest
from unittest.mock import patch, MagicMock
from test_cloud import WebTest
from test_coach import MultiTest
import assistant

class AssistantTest(WebTest):
    def test_chat_and_memory(self):
        self.assertIn('303',self.request('/assistant')['status']); self.login()
        r=self.request('/assistant'); self.assertIn(b'NOVA',r['body']); c=self.field(r,'csrf')
        self.assertIn('403',self.request('/assistant/send','POST',{'csrf':'bad','message':'hello'})['status'])
        self.request('/assistant/note','POST',{'csrf':c,'topic':'GPIO','body':'Private <script>note</script>'})
        self.request('/assistant/send','POST',{'csrf':c,'message':'Recall: GPIO','engine':'local'})
        r=self.request('/assistant'); self.assertIn(b'Private &lt;script&gt;note',r['body']); self.assertNotIn(b'<script>note',r['body'])
        self.assertIn('400',self.request('/assistant/clear','POST',{'csrf':c})['status'])
        self.request('/assistant/clear','POST',{'csrf':c,'confirm':'1'}); self.assertNotIn(b'Private &lt;script&gt;note',self.request('/assistant')['body']); self.assertIn(b'GPIO',self.request('/memory')['body'])
        r=self.request('/assistant/voice.js'); self.assertIn(b'SpeechRecognition',r['body']); self.assertTrue(any(k=='Content-Type' and 'javascript' in v for k,v in r['headers']))
    def test_reports_fusion_portfolio(self):
        self.login(); c=self.field(self.request('/assistant'),'csrf')
        data={'csrf':c,'title':'Electronics engineer','field':'Embedded systems','goal':'Build devices','hours':'4','budget':'1000','currency':'INR','access':'Simulator'}
        self.request('/coach/add','POST',data); data.update(title='Python developer',field='Software development'); self.request('/coach/add','POST',data)
        self.request('/assistant/journal','POST',{'csrf':c,'id':'1','kind':'Achievement','description':'Designed a test PCB','skill':'PCB design','outcome':'Simulated successfully'})
        self.request('/assistant/journal','POST',{'csrf':c,'id':'2','kind':'Problem','description':'Debug software error','skill':'','outcome':'Test failed'})
        r=self.request('/assistant/report'); self.assertIn(b'technical debugging',r['body']); self.assertIn(b'8 hours per week',r['body']); self.assertIn(b'Embedded intelligence',self.request('/assistant/fusion')['body'])
        self.request('/assistant/portfolio','POST',{'csrf':c,'id':'1','action':'add'}); self.assertIn(b'Designed a test PCB',self.request('/assistant/portfolio/export')['body']); self.assertIn(b'Self-reported',self.request('/assistant/portfolio/export')['body'])
        self.assertIn('400',self.request('/assistant/portfolio','POST',{'csrf':c,'id':'2','action':'add'})['status'])
        self.request('/coach/delete','POST',{'csrf':c,'id':'1','confirm':'1'}); self.assertNotIn(b'Designed a test PCB',self.request('/assistant/portfolio/export')['body'])
    def test_ai_optin_scope_and_failure(self):
        self.login(); c=self.field(self.request('/assistant'),'csrf'); self.request('/assistant/note','POST',{'csrf':c,'topic':'Private','body':'Never send me'})
        msg={'csrf':c,'message':'Teach me logic','engine':'ai','mode':'Teacher'}
        self.assertIn('400',self.request('/assistant/send','POST',msg)['status'])
        response=MagicMock(); response.__enter__.return_value.read.return_value=json.dumps({'choices':[{'message':{'content':'Try an AND gate.'}}]}).encode()
        with patch.dict(os.environ,{'HAI_TUTOR_URL':'https://example.com/v1/chat/completions','HAI_TUTOR_MODEL':'test'}),patch('assistant.urllib.request.build_opener') as op:
            op.return_value.open.return_value=response
            msg['consent']='1'; self.assertIn('303',self.request('/assistant/send','POST',msg)['status'])
            body=json.loads(op.return_value.open.call_args.args[0].data); context=json.loads(body['messages'][1]['content']); self.assertEqual(set(context),{'mode','message'}); self.assertNotIn('Never send me',str(body))
            msg.update(summary='1',history='1'); self.request('/assistant/send','POST',msg)
            body=json.loads(op.return_value.open.call_args.args[0].data); context=json.loads(body['messages'][1]['content']); self.assertIn('workspace_summary',context); self.assertIn('recent_chat',context); self.assertNotIn('Never send me',str(body))
            op.return_value.open.side_effect=OSError('network error'); self.assertIn('400',self.request('/assistant/send','POST',msg)['status'])
        with sqlite3.connect(self.path) as db: self.assertEqual(db.execute('SELECT count(*) FROM assistant_chat').fetchone()[0],4)
    def test_decision(self):
        self.login(); c=self.field(self.request('/assistant'),'csrf'); d={'csrf':c,'a_name':'Free route','a_hours':'40','a_cost':'0','a_benefit':'Practice','a_risk':'Slow','b_name':'Paid course','b_hours':'20','b_cost':'5000','b_benefit':'Mentor','b_risk':'Cost','weekly':'5','budget':'1000','currency':'INR'}
        r=self.request('/assistant/decision','POST',d); self.assertIn(b'8 minimum weeks',r['body']); self.assertIn(b'Above stated budget',r['body']); d['weekly']='0'; self.assertIn('400',self.request('/assistant/decision','POST',d)['status'])

class AssistantIsolation(MultiTest):
    test_isolation_and_revocation=None
    def test_private_chat(self):
        self.signin('alice'); c=self.field(self.request('/assistant'),'csrf'); self.request('/assistant/send','POST',{'csrf':c,'message':'Alice confidential example'}); self.assertIn(b'Alice confidential example',self.request('/assistant')['body'])
        self.signin('bobby'); self.assertNotIn(b'Alice confidential example',self.request('/assistant')['body']); self.assertIn('403',self.request('/assistant/clear','POST',{'csrf':c,'confirm':'1'})['status'])

# Avoid inherited duplicate regression tests in this module.
for cls in (AssistantTest,):
    for name in ('test_auth_and_health','test_memory_csrf_and_escaping','test_quiz_and_replay','test_backup_and_persistence','test_wrong_password','test_secure_cookie'): setattr(cls,name,None)
# unittest discovery would also load imported base classes; remove them from module namespace.
del WebTest, MultiTest

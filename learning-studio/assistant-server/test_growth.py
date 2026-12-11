import unittest, sqlite3
from test_cloud import WebTest
from contextlib import closing
import growth

class GrowthTest(WebTest):
    def test_growth_empty_and_protected(self):
        self.assertTrue(self.request('/growth')['status'].startswith('303'))
        self.login(); page=self.request('/growth')['body']
        self.assertIn(b'Thank you for investing',page)
        self.assertIn(b'No recorded activity yet',page)
        for name in growth.YEARS:self.assertIn(growth.E(name).encode(),page)
        for _,url,*_ in growth.SOURCES.values():self.assertIn(growth.E(url).encode(),page)
        self.assertIn(b'Years 4',page)
    def test_actual_report(self):
        self.login(); self.request('/growth')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT INTO learner_practice(skill,correct,explanation,created) VALUES('logic',1,'','2026-01-01')")
            db.execute("INSERT INTO attempts(mode,form,score,total,hints,seconds,detail,created) VALUES('human','A',3,5,0,1,'{}','2026-01-01')")
        page=self.request('/growth')['body'];self.assertIn(b'2 practice or quiz sessions',page);self.assertIn(b'<td>3/5</td>',page);self.assertIn(b'<td>1/1</td>',page);self.assertIn(b'2026',page)
    def test_custom_skill_escaped(self):
        self.login();self.request('/growth')
        with closing(sqlite3.connect(self.path)) as db:
            html=growth.render(db,{'skill_note':'<script>custom</script>','branch_note':'New area'},'general')
            self.assertIn('&lt;script&gt;custom&lt;/script&gt;',html);self.assertNotIn('<script>',html)

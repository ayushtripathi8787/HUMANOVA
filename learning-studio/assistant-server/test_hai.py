import unittest
import hai

class TestHAI(unittest.TestCase):
    def setUp(self):
        self.db = hai.connect(':memory:')
    def tearDown(self):
        self.db.close()
    def test_memory(self):
        i = hai.add_note(self.db, 'GPIO', 'Output drives LED')
        self.assertEqual(hai.search_notes(self.db, 'led')[0][0], i)
        self.assertEqual(hai.delete_note(self.db, i), 1)
        self.assertEqual(hai.search_notes(self.db, ''), [])
    def test_empty_note(self):
        with self.assertRaises(ValueError):
            hai.add_note(self.db, ' ', 'test')
    def test_guided(self):
        answers = iter(['?', 'output', '5', '1010', '0', '100'])
        score, hints = hai.run_quiz(self.db, 'guided', 'A', lambda _:next(answers), lambda _:None)
        self.assertEqual((score,hints),(5,1))
        self.assertEqual(self.db.execute('SELECT score,hints FROM attempts').fetchone(),(5,1))
    def test_transfer(self):
        answers = iter(['input','3','1100','1','50'])
        score, hints = hai.run_quiz(self.db, 'human', 'B', lambda _:next(answers), lambda _:None)
        self.assertEqual((score,hints),(5,0))

if __name__ == '__main__':
    unittest.main()

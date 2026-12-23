import os,sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from actuals import *
from model import project,forecast

class CheckActuals(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'actual.csv'

    def read_rows(self,rows):
        self.path.write_text('Месяц;Выручка;Расходы\n'+rows, encoding='utf-8-sig')
        return load_actuals(self.path)

    def test_partial(self):
        result=compare(self.read_rows('3;320000;268000\n01;192000;222000'),forecast(project())['rows'])
        self.assertEqual([x[0] for x in result],[1,3])
        self.assertEqual([x[3] for x in result],[-3120,-4320])

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError,'Строка 3'):
            self.read_rows('01;2;3\n1;4;5')

    def test_fraction(self):
        self.assertEqual(self.read_rows('1;43,03;43.01')[1],(Decimal('43.03'),Decimal('43.01')))

    def test_invalid(self):
        for v in ['','0;1;2','13;3;2','2;5','2;1;3;4','2;;3','2;2;-3','2;NaN;3','3;1.222;5']:
            with self.subTest(v=v), self.assertRaises(ValueError):self.read_rows(v)

    def test_template(self):
        self.assertEqual(encode_csv([(1,)],True).decode('utf-8-sig').splitlines(),['Месяц;Выручка;Расходы','1;;'])

    def test_bad_header(self):
        self.path.write_text('a;b;c\n1;2;3')
        with self.assertRaises(ValueError):load_actuals(self.path)

    def test_oversize(self):
        self.path.write_bytes(b'1'*500001)
        with self.assertRaises(ValueError):load_actuals(self.path)

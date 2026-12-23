import os,sys,unittest,tempfile
sys.path.insert(0,'app')
from model import *

class Cases(unittest.TestCase):
    def setUp(self):self.p=project()
    def test_base(self):
        r=forecast(self.p)
        self.assertEqual((r['revenue'],r['variable'],r['fixed'],r['profit']),(4881900,1551740,1920000,1410160))
    def test_empty(self):
        self.assertEqual(forecast(project(True))['cash'],0)
    def test_rounding(self):
        m=self.p['items'][0];m.update(volume=5,seasonal=False)
        self.p['items'][1]['share']=50
        self.assertEqual(forecast(self.p)['rows'][0]['flows'][2]['units'],3)
    def test_limit_before_link(self):
        self.p['items'][0]['limit']=100
        self.assertEqual(forecast(self.p)['rows'][6]['flows'][2]['units'],45)
    def test_chain(self):
        self.p['items'][2]['parent']=2
        self.assertEqual(forecast(self.p)['rows'][0]['flows'][3]['units'],18)
    def test_month(self):
        self.p['items'][0]['start']=3
        r=forecast(self.p)['rows'][0]
        self.assertEqual(r['profit'],-160000)
    def test_gap(self):
        r=forecast(self.p,'Спад');self.assertEqual(r['gap'],91148)
        self.assertEqual(r['rows'][2]['cash'],-91148)
        self.assertEqual(r['profit'],279940)
    def test_initial_gap(self):
        self.p['reserve']=0
        self.assertEqual(forecast(self.p,'Рост')['gap'],660000)
    def test_growth(self):
        self.assertEqual(forecast(self.p,'Рост')['profit'],1964622)
    def test_custom_identity(self):
        self.p['custom']=[100]*3;self.assertEqual(forecast(self.p,'Свой'),forecast(self.p))
    def test_discount(self):
        r=forecast(self.p);self.assertEqual(r['npv'],D('661100.13'));self.assertEqual(r['first'],7)
    def test_zero_rate(self):
        self.p['rate']=0;self.assertEqual(forecast(self.p)['npv'],750160)
    def test_negative_margin(self):
        for m in self.p['items']:m['price']=0
        self.assertIsNone(forecast(self.p)['threshold'])
    def test_switch(self):
        self.assertEqual(delta(self.p,2),212160)
        self.assertEqual(delta(self.p,1),2550160)
    def test_cycle(self):
        self.p['items'][0]['parent']=2
        with self.assertRaises(ValueError):validate(self.p)
    def test_deletion(self):
        with self.assertRaises(ValueError):remove(self.p,1)
    def test_bounds(self):
        for field,bad in [('share',101),('price',-1),('volume',True),('end',13),('cost',2.2)]:
            p=project();p['items'][0][field]=bad
            with self.assertRaises(ValueError):validate(p)
    def test_csv_json(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'data.json';write(self.p,f);self.assertEqual(self.p,read(f))
            export_csv(self.p,f);self.assertEqual(len(f.read_text(encoding='utf-8-sig').splitlines()),49)
    def test_choice(self):
        self.assertEqual(optimize(self.p,750000)[0][0],{1,3})
        self.assertEqual(optimize(self.p,750000,criterion='profit')[0][0],{1,2,3})
    def test_liquidity(self):
        self.assertEqual(len(optimize(self.p,750000,'Спад')),3)
    def test_too_little(self):
        self.assertFalse(optimize(self.p,349999))
    def test_inactive_parent(self):
        self.p['items'][0]['enabled']=False
        self.assertFalse(optimize(self.p,750000));self.assertEqual(forecast(self.p)['profit'],-1140000)
    def test_equations(self):
        for sc in [*SCENARIOS,'Свой']:
            r=forecast(self.p,sc)
            self.assertEqual(sum(m['margin'] for m in r['summary'].values())-540000,r['profit'])
            self.assertEqual(r['cash'],self.p['reserve']-r['capital']+r['profit'])
if __name__=='__main__':unittest.main()

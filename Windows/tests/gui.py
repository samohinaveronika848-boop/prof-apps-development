import os,sys,tempfile
sys.path.insert(0,'app')
from main import *
app=QApplication([]);app.setStyle('Fusion');app.setStyleSheet(STYLE)
with tempfile.TemporaryDirectory() as folder:
 w=Studio(folder);w.show();app.processEvents()
 assert w.guide.isVisible()
 if "SHOTS" in os.environ:w.grab().save(os.environ["SHOTS"]+"/guide.png")
 for i in range(6):
  assert w.guide.i==i;w.guide.next.click();app.processEvents()
 assert not w.guide.isVisible();w.help.click();assert w.guide.isVisible();w.guide.finish()
 assert w.switch.isChecked() and w.breeze.isVisible()
 w.switch.click();assert not w.motion and not w.breeze.timer.isActive() and w.pause.exists()
 w.switch.click();assert w.motion and w.breeze.timer.isActive() and not w.pause.exists()
 assert w.breeze.testAttribute(Qt.WA_TransparentForMouseEvents)
 w.breeze.timer.stop();w.breeze.frame=3.56
 for width,h in [(1170,920),(390,820)]:
  w.resize(width,h);app.processEvents()
  for i in range(4):
   w.go(i);app.processEvents();app.processEvents()
   if i==1:
    for k in (1,2,0):
     w.series.setCurrentIndex(k);w.graph.pick(5);app.processEvents();assert w.graph.k==k
   print(i,w.width(),w.scroll.widget().width(),w.scroll.viewport().width())
   if 'SHOTS' in os.environ:w.grab().save(os.environ['SHOTS']+'/screen%d_%d.png'%(width,i))
 w.resize(1170,900);app.processEvents();w.go(0)
 d=ModuleEditor(w,w.p,None,3);d.show();app.processEvents()
 d.fields['parent'].setCurrentIndex(1);d.submit();w.commit(d.result_project)
 assert w.p['items'][-1]['parent']==1
 w.undo();assert len(w.p['items'])==3
 w.toggle(0);assert w.r['revenue']==0
 w.undo();w.book.add('A',w.p);w.go(3);w.choose(False);assert w.r['profit']==1410160
 w.go(2);w.search();app.processEvents();assert w.options[0][0]=={1,3}
 if "SHOTS" in os.environ:w.grab().save(os.environ["SHOTS"]+"/choice.png")
 w.use_variant();assert w.r["profit"]==1198000;w.undo()
 w.sc.setCurrentIndex(0);assert w.r['gap']==91148
 ed=PlanEditor(w,w.p);ed.fields['reserve'].setValue(1);ed.submit();w.commit(ed.result_project)
 assert read(w.file)['reserve']==1
 w.go(2);w.inputs[0].setValue(96);assert w.sliders[0].value()==96;w.apply_trial();assert w.scenario=="Свой" and w.page==1
 qr=quarter_rows(w.r);assert sum(a[3] for a in qr)==w.r["profit"] and qr[-1][4]==w.r["cash"]
 w.book.db.close();w.close()
 print('GUI OK')

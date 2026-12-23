"""AgroVista • локальный конструктор хозяйства."""
import os,sys,sqlite3
from datetime import datetime
try:
    from PySide6.QtWidgets import *
    from PySide6.QtCore import Qt,QRectF,QStandardPaths,QTimer,QPointF
    from PySide6.QtGui import QPainter,QColor,QFont,QPainterPath,QPixmap,QPen,QFontDatabase,QIcon
except ImportError:
    from PySide2.QtWidgets import *
    from PySide2.QtCore import Qt,QRectF,QStandardPaths,QTimer,QPointF
    from PySide2.QtGui import QPainter,QColor,QFont,QPainterPath,QPixmap,QPen,QFontDatabase,QIcon
from model import *
from actuals_view import Review

STYLE="""
QWidget{background:#f6f9f4;color:#103f38;font-family:"Segoe UI","DejaVu Sans";font-size:14px}
QLabel{background:transparent}
QPushButton#nav{background:transparent;color:#45655f;border-radius:16px;padding:8px 11px;font-size:13px}
QPushButton#nav:checked{background:#d5eee0;color:#085946}
QPushButton#nav:hover{background:#e2f1e9}
QPushButton#secondary{background:white;border:1px solid #d3e7dd;color:#175b4a}
QPushButton#secondary:hover{background:#edf6ed}
QPushButton#primary:hover{background:#0b5046}
QLabel#eyebrow{font-size:11px;letter-spacing:1.6px;font-weight:bold;color:#397462}
QLabel#hero{font-family:"PT Serif",Georgia,serif;font-size:39px;font-weight:bold;color:#0b463d}
QLabel#tiny{font-size:12px;color:#516c61}
QLabel#amount{font-size:18px;font-weight:bold}
QFrame#card QPushButton{padding:7px 6px;font-size:12px;border-radius:15px}
QFrame#card QPushButton#danger{background:transparent;color:#9a4939}
QFrame#card QPushButton#danger:hover{background:#fff0eb}
QScrollBar:vertical{background:transparent;width:8px}
QScrollBar::handle:vertical{background:#bed9cb;min-height:32px;border-radius:4px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0}
QLabel#brand{font-family:"PT Serif",Georgia,serif;font-size:24px;font-weight:700;color:#194934}
QLabel#title{font-family:"PT Serif",Georgia,serif;font-size:24px;font-weight:700}
QLabel#subtitle{font-size:16px;font-weight:700}
QLabel#muted{color:#516a60;font-size:13px}
QLabel#metric{font-size:22px;font-weight:700}
QLabel#negative{color:#ab4436;font-size:20px;font-weight:700}
QFrame#card{background:white;border:1px solid #dce5d8;border-radius:19px}
QFrame#card QWidget{background:transparent}
QFrame#card QPushButton,QPushButton{background:#e1f1e9;border:0;border-radius:18px;padding:9px 13px;font-weight:600;min-height:20px}
QPushButton:hover,QFrame#card QPushButton:hover{background:#c9e2cd}
QPushButton#primary,QPushButton:checked,QFrame#card QPushButton#primary{background:#116957;color:white}
QPushButton#danger,QFrame#card QPushButton#danger{background:#fff0eb;color:#993a27}
QPushButton#primary{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #148567,stop:1 #075245);border:1px solid #0d6958;padding:8px 12px}
QPushButton#primary:hover{background:#08745a}
QPushButton:pressed,QPushButton#primary:pressed{background:#21584e;color:white}
QPushButton:focus{border:1px solid #d6a64c}
QPushButton:disabled{color:#849487}
QLineEdit,QComboBox,QSpinBox,QListWidget{background:white;border:1px solid #c8d8ca;border-radius:13px;padding:7px;min-height:23px}
QComboBox::drop-down{border:none;width:20px}
QComboBox QAbstractItemView{background:white;selection-background-color:#116957;selection-color:white}
QLineEdit:focus,QComboBox:focus,QSpinBox:focus{border:2px solid #347451}
QTableWidget{background:white;border:1px solid #dbe5d7;gridline-color:#e4ece4;alternate-background-color:#f6faf5;selection-background-color:#dbeed9;selection-color:#163a2c}
QHeaderView::section{background:#e1ebdf;border:0;padding:9px;font-weight:bold}
QScrollArea{border:0}
QCheckBox{spacing:8px;min-height:28px}
QCheckBox::indicator{width:20px;height:20px}
QListWidget::item{padding:10px}
QListWidget::item:selected{background:#d7e9d8;color:#194934}
"""
ASSETS=Path(__file__).resolve().parent

import math,time
THEMES=[
 ('#15855e','#075445','#dff2e4','#fbfff6',['#80ad30','#eab42c','#389a54']),
 ('#118296','#095267','#d8f1f3','#f4fdfc',['#27abb1','#a2bd37','#f5be38']),
 ('#b85c22','#813411','#fff0d3','#fffbef',['#e39c1a','#d66025','#b08518']),
 ('#8158a1','#533575','#efe5fb','#fcf8ff',['#a370bd','#dd8455','#889d46'])
]
def theme(i):
    a,b,pale,_,_=THEMES[i]
    return """
    QPushButton#primary,QPushButton#nav:checked,QFrame#card QPushButton#primary{
      background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 %s,stop:1 %s);
      color:white;border:1px solid %s;border-top-left-radius:18px;border-bottom-right-radius:18px;
      border-top-right-radius:7px;border-bottom-left-radius:7px}
    QPushButton#primary:hover,QPushButton#nav:checked:hover{background:%s}
    QPushButton#primary:pressed,QPushButton#nav:pressed{background:%s}
    QPushButton#petal,QPushButton#secondary{color:%s;background:%s;border:1px solid %s;
      border-top-left-radius:17px;border-bottom-right-radius:17px;border-top-right-radius:6px;border-bottom-left-radius:6px}
    QPushButton#petal:hover,QPushButton#secondary:hover{background:white}
    QPushButton#petal:pressed,QPushButton#secondary:pressed{background:%s;color:white}
    QLabel#hero,QLabel#eyebrow{color:%s}
    """%(a,b,b,a,b,b,pale,a,a,b)

class Breeze(QWidget):
    def __init__(self,window):
        super().__init__(window);self.w=window
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setAutoFillBackground(False)
        self.start=time.monotonic();self.frame=0
        self.timer=QTimer(self);self.timer.timeout.connect(self.tick)
        self.sync()
    def sync(self):
        self.setGeometry(self.w.rect());self.setVisible(self.w.motion)
        if self.w.motion:
            self.raise_();self.timer.start(40)
            if hasattr(self.w,'guide') and self.w.guide.isVisible():self.w.guide.raise_()
        else:self.timer.stop()
    def tick(self):
        if self.w.isMinimized() or not self.w.isVisible() or self.w.guide.isVisible():return
        self.frame=time.monotonic()-self.start;self.update()
    def paintEvent(self,e):
        p=QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing)
            colors=THEMES[self.w.page][4];w,h=self.width(),self.height()
            for j,(delay,x,duration) in enumerate([(0,.85,7.8),(1.2,.10,6.6),(2.3,.73,7.1),(5,.94,6.2),(6.1,.19,7.4)]):
                if self.frame<delay:continue
                t=((self.frame-delay)%16)/duration
                if t>=1:continue
                phase=math.tau*t*1.65+j*1.7
                p.save();p.translate(w*x+min(55,w*.06)*math.sin(phase),-12+(h+28)*t+6*math.sin(phase*2))
                p.rotate(32+54*math.sin(phase)+j*57+110*t)
                p.scale((.42+.58*abs(math.cos(phase*.75)))*(.86+j*.07),.89+j*.07)
                p.setOpacity(min(1,t*12,(1-t)*9)*(.93 if t<.34 else .56))
                leaf=QPainterPath();leaf.moveTo(-13,0);leaf.cubicTo(-4,-12,7,-7,14,0);leaf.cubicTo(4,10,-7,8,-13,0)
                p.fillPath(leaf,QColor(colors[j%3]))
                vein=QPainterPath();vein.moveTo(-16,2);vein.quadTo(-5,-2,11,0)
                p.setPen(QPen(QColor('#fff2b0'),1));p.drawPath(vein);p.drawLine(-4,0,1,-4);p.drawLine(1,0,6,3)
                p.restore()
        finally:p.end()

class Switch(QPushButton):
    def __init__(self,bg,w):
        super().__init__(bg);self.w=w;self.setCheckable(True);self.setChecked(w.motion)
        self.setFixedSize(126,34);self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet('QPushButton{background:rgba(255,255,248,240);color:#14493d;border-radius:16px;padding:0 6px 0 34px;font-size:12px} QPushButton:hover{background:white}')
        self.setText('Листопад');self.setToolTip('Включить или отключить падающие листья')
        self.clicked.connect(w.wind)
    def paintEvent(self,e):
        super().paintEvent(e);p=QPainter(self);p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen);p.setBrush(QColor(THEMES[self.w.page][0] if self.isChecked() else '#91a5a0'))
        p.drawRoundedRect(QRectF(9,9,29,16),8,8);p.setBrush(QColor('white'))
        p.drawEllipse(QPointF(30 if self.isChecked() else 17,17),6,6);p.end()

class Landscape(QWidget):
    atlas=None
    def resizeEvent(self,e):
        if hasattr(self,'switch'):self.switch.move(self.width()-139,10)
        super().resizeEvent(e)
    picture=None
    def __init__(self,mini=False,small=False,index=0):
        super().__init__()
        if Landscape.picture is None:Landscape.picture=QPixmap(str(ASSETS/'valley.png'))
        self.small=small;self.mini=mini;self.index=index
        if Landscape.atlas is None:Landscape.atlas=QPixmap(str(ASSETS/'views.png'))
        self.setMinimumHeight((124 if mini else 264) if small else (175 if mini else 246))
        self.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Minimum)
    def paintEvent(self,event):
        p=QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing);p.setRenderHint(QPainter.SmoothPixmapTransform)
            w,h=self.width(),self.height()
            clip=QPainterPath();clip.addRoundedRect(QRectF(0,0,w,h),23,23);p.setClipPath(clip)
            p.fillRect(self.rect(),QColor('#e5f5dd'))
            if self.small and not self.mini:
                area=QRectF(0,0,w,124)
            else:area=QRectF(w*.22,0,w*.78,h)
            pic=self.picture
            if not self.atlas.isNull():
                pic=self.atlas;strip=pic.height()/4-6
                if self.mini:area=QRectF(w*.35,0,w*.65,h)
                scale=max(area.width()/pic.width(),area.height()/strip)
                sw,sh=area.width()/scale,area.height()/scale
                p.drawPixmap(area,pic,QRectF((pic.width()-sw)*.74,self.index*pic.height()/4+3+(strip-sh)*.52,sw,sh))
            elif not pic.isNull():
                scale=max(area.width()/pic.width(),area.height()/pic.height())
                sw,sh=area.width()/scale,area.height()/scale
                p.drawPixmap(area,pic,QRectF((pic.width()-sw)*.72,(pic.height()-sh)*(.51 if self.mini else .45),sw,sh))
            wave=QPainterPath();wave.moveTo(0,h)
            if self.small and not self.mini:
                wave.lineTo(0,90);wave.cubicTo(w*.37,142,w*.6,73,w,105);wave.lineTo(w,h)
            else:
                x=.56 if self.small else .43
                wave.lineTo(0,0);wave.lineTo(w*(x+.035),0)
                wave.cubicTo(w*(x-.10),h*.39,w*(x+.11),h*.65,w*(x-.018),h)
            wave.closeSubpath();p.fillPath(wave,QColor(THEMES[self.index][3]))
            p.setPen(QPen(QColor('#dce9d9'),1));p.setBrush(Qt.NoBrush);p.drawRoundedRect(QRectF(.5,.5,w-1,h-1),23,23)
        finally:p.end()

class Symbol(QWidget):
    def __init__(self,k,size=42):
        super().__init__();self.k=k;self.setFixedSize(size,size)
    def paintEvent(self,event):
        p=QPainter(self);k=self.k
        try:
            p.setRenderHint(QPainter.Antialiasing);p.scale(self.width()/48,self.height()/48)
            p.setPen(Qt.NoPen)
            if k=='leaf':
                for x,y,dx,dy,color in [(23,41,20,-36,'#117660'),(22,35,-19,-25,'#88b94d')]:
                    path=QPainterPath();path.moveTo(x,y);path.cubicTo(x-3,y+dy*.68,x+dx*.38,y+dy*.82,x+dx,y+dy)
                    path.cubicTo(x+dx,y+dy*.28,x+dx*.66,y+dy*.06,x,y);p.fillPath(path,QColor(color))
                p.setPen(QPen(QColor('#f6f9f4'),1.8));p.drawLine(23,40,36,17);p.drawLine(21,35,10,19);return
            tone=0 if k in ['coins','route'] else 1 if k in ['rise','tea'] else 2
            p.setBrush(QColor(['#dbf2e7','#f8edc9','#e9f2d2'][tone]));p.drawEllipse(0,0,48,48)
            pen=QPen(QColor(['#11735c','#986427','#50732b'][tone]),2);pen.setCapStyle(Qt.RoundCap);pen.setJoinStyle(Qt.RoundJoin);p.setPen(pen);p.setBrush(Qt.NoBrush)
            if k=='coins':
                p.drawRoundedRect(QRectF(12,15,24,18),4,4);p.drawRoundedRect(QRectF(26,21,11,6),2,2);p.drawLine(16,19,21,19)
            elif k=='rise':
                for a in [(12,31,20,23),(20,23,25,27),(25,27,36,16),(28,16,36,16),(36,16,36,23)]:p.drawLine(*a)
            elif k=='fund':
                for a in [(12,34,36,34),(15,30,15,22),(24,30,24,22),(33,30,33,22),(12,18,24,11),(24,11,36,18),(12,18,36,18)]:p.drawLine(*a)
            elif k=='tea':
                p.drawRoundedRect(QRectF(13,20,18,12),4,4);p.drawArc(27,20,9,8,-90*16,180*16)
                for x in [18,23,28]:p.drawLine(x,13,x,16)
                p.drawLine(12,35,34,35)
            elif k=='shop':
                p.drawRoundedRect(QRectF(14,20,20,14),3,3);p.drawArc(19,13,10,13,0,180*16);p.drawLine(20,25,28,25)
            else:
                p.drawEllipse(13,12,22,22);p.drawLine(19,28,23,21);p.drawLine(23,21,29,18);p.drawLine(29,18,25,25);p.drawLine(25,25,19,28)
        finally:p.end()

def rub(n):
    if n is None:return '—'
    return (format(n,',.0f') if n==int(n) else format(n,',.2f')).replace(',',' ').replace('.',',')+' ₽'

def label(text,kind='',wrap=False):
    a=QLabel();a.setTextFormat(Qt.PlainText);a.setText(str(text));a.setObjectName(kind);a.setWordWrap(wrap)
    return a
def button(text,action,kind=''):
    b=QPushButton(text[2:] if text.startswith("+ ") else text);b.setIcon(glyph(text,kind));b.setObjectName(kind or ('petal' if text in ['Экспорт CSV','Свой сценарий','Открыть JSON','Сохранить JSON','Подобрать','Открыть выбранный состав'] else ''));b.setCursor(Qt.PointingHandCursor)
    b.clicked.connect(lambda checked=False:action());b.setAutoDefault(False)
    return b
def row(*widgets):
    l=QHBoxLayout();l.setSpacing(8)
    for w in widgets:
        if w is None:l.addStretch()
        else:l.addWidget(w)
    return l
def card():
    f=QFrame();f.setObjectName('card');v=QVBoxLayout(f);v.setContentsMargins(16,13,16,13);v.setSpacing(8)
    return f,v
def number(x,hi=1000000000,lo=0):
    a=QSpinBox();a.setRange(lo,hi);a.setValue(x);a.setGroupSeparatorShown(True);a.setMinimumWidth(112);return a
def edit(s):
    e=QLineEdit(s);e.setMaxLength(64);return e
class Picker(QComboBox):
    def paintEvent(self,e):
        super().paintEvent(e)
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing);p.setPen(QPen(QColor('#267260'),1.8))
        x=self.width()-12;y=self.height()//2
        p.drawLine(x-4,y-2,x,y+2);p.drawLine(x,y+2,x+4,y-2);p.end()

def combo(names,selected=0):
    c=Picker();c.addItems(names);c.setCurrentIndex(selected);c.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon);c.setMinimumContentsLength(8);return c

def table(headers,data):
    t=QTableWidget(len(data),len(headers));t.setHorizontalHeaderLabels(headers)
    t.verticalHeader().hide();t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows);t.setAlternatingRowColors(True)
    t.setShowGrid(False);t.setWordWrap(False)
    for i,r in enumerate(data):
        t.setRowHeight(i,35)
        for j,s in enumerate(r):
            item=QTableWidgetItem(str(s));item.setToolTip(str(s))
            if j:item.setTextAlignment(Qt.AlignRight|Qt.AlignVCenter)
            if str(s).startswith('-'):item.setForeground(QColor('#a54b37'))
            t.setItem(i,j,item)
    t.resizeColumnsToContents()
    for j in range(len(headers)):t.setColumnWidth(j,min(350,max(72,t.columnWidth(j)+18)))
    t.horizontalHeader().setStretchLastSection(True)
    t.setFixedHeight(min(510,len(data)*35+61));t.setMinimumWidth(100)
    return t

ICONS={"Условия":"2 5 6 5 6 3 10 3 10 7 6 7 6 5|10 5 18 5|2 14 11 14 11 12 15 12 15 16 11 16 11 14|15 14 18 14","С нуля":"4 2 12 2 16 6 16 18 4 18 4 2|10 8 10 14|7 11 13 11","Пример":"10 17 10 8|10 12 6 12 2 9 2 5 6 5 10 8 13 4 18 3 17 9 14 12 10 12","Сохранить":"3 2 14 2 18 6 18 18 2 18 2 2 3 2|6 2 6 7 13 7 13 2|6 18 6 12 14 12 14 18","Назад":"7 4 2 9 7 14|3 9 13 9 16 10 18 13 18 16","Изменить":"2 18 3 13 14 2 18 6 7 17 2 18|11 5 15 9","Выключить":"6 3 6 17|14 3 14 17","Включить":"5 3 17 10 5 17 5 3","Убрать":"2 5 18 5|5 5 6 18 14 18 15 5|8 4 8 2 12 2 12 4|10 8 10 15","Экспорт":"10 2 10 13|5 8 10 13 15 8|2 13 2 18 18 18 18 13","Подобрать":"2 3 18 3 12 10 12 16 8 18 8 10 2 3","Добавить":"2 10 18 10|10 2 10 18"}
def glyph(text,kind):
    data=ICONS.get(text.replace('+ ', '').split(' CSV')[0])
    if not data:return QIcon()
    img=QPixmap(40,40);img.fill(Qt.transparent)
    p=QPainter(img);p.setRenderHint(QPainter.Antialiasing);p.scale(2,2)
    p.setPen(QPen(QColor('#ffffff' if kind=='primary' else '#aa432d' if kind=='danger' else '#116957'),1.85,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin))
    for segment in data.split('|'):
        a=list(map(int,segment.split()))
        for i in range(2,len(a),2):p.drawLine(*a[i-2:i+2])
    p.end();return QIcon(img)

COLORS=['#10846c','#efa83d','#6d83b6','#c86a51','#94b854','#965b90']
class Graph(QWidget):
    def __init__(self,r,detail):
        super().__init__();self.rows=r['rows'];self.detail=detail
        self.setMinimumHeight(190);self.setMinimumWidth(140);self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus);self.setCursor(Qt.PointingHandCursor)
        self.i=0;self.select(0)
    def select(self,k):
        self.k=k;self.val=[x[['profit','cash','revenue'][k]] for x in self.rows];self.pick(self.i)
    def pick(self,i):
        self.i=max(0,min(i,11));self.detail.setText(MONTHS[self.i]+'   •   '+rub(self.val[self.i]));self.update()
    def mouseMoveEvent(self,e):self.pick(int((e.x()-48)*12/max(1,self.width()-54)))
    mousePressEvent=mouseMoveEvent
    def keyPressEvent(self,e):
        if e.key() in (Qt.Key_Right,Qt.Key_Left):self.pick(self.i+(1 if e.key()==Qt.Key_Right else -1))
        else:super().keyPressEvent(e)
    def paintEvent(self,e):
        p=QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing);p.setFont(QFont('Arial',9))
            w=self.width();dx=(w-54)/12;lo=min(0,float(min(self.val)));hi=max(0,float(max(self.val)))
            if hi==lo:hi=1
            y=lambda v:14+144*(hi-float(v))/(hi-lo)
            scale,unit=(1e9,'млрд') if hi-lo>=1e9 else (1e6,'млн') if hi-lo>=1e6 else (1e3,'тыс.') if hi-lo>=1000 else (1,'₽')
            for n in sorted(set([0,lo,hi,(lo+hi)/2])):
                if n and abs(y(n)-y(0))<16:continue
                p.setPen(QColor('#ddeae2'));p.drawLine(48,int(y(n)),w,int(y(n)))
                p.setPen(QColor('#476e63'));p.drawText(1,int(y(n))+4,('%g'%round(n/scale,2)).replace('.',','))
            p.drawText(1,182,unit)
            path=QPainterPath()
            for i,v in enumerate(self.val):
                x=48+(i+.5)*dx;yy=y(v);c=QColor('#cd6246' if v<0 else '#0c846c')
                if i==self.i:p.fillRect(QRectF(x-dx*.46,4,dx*.92,160),QColor(229,179,60,44))
                p.setPen(QColor('#486c62'))
                if dx>=25 or i%2==0:p.drawText(QRectF(x-18,166,36,22),Qt.AlignCenter,MONTHS[i])
                p.setPen(Qt.NoPen);p.setBrush(c)
                if self.k:
                    if i:path.lineTo(x,yy)
                    else:path.moveTo(x,yy)
                    p.drawEllipse(QPointF(x,yy),5 if i==self.i else 3.5,5 if i==self.i else 3.5)
                else:p.drawRoundedRect(QRectF(x-dx*.32,min(y(0),yy),dx*.64,abs(y(0)-yy)),4,4)
            if self.k:
                p.setBrush(Qt.NoBrush);p.setPen(QPen(QColor('#10846c'),2.5));p.drawPath(path)
        finally:p.end()

class Ring(QWidget):
    def __init__(self,shares):
        super().__init__();self.shares=shares;self.setFixedSize(156,156)
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing);start=90*16
        for i,s in enumerate(self.shares):
            p.setPen(QPen(QColor(COLORS[i]),22,Qt.SolidLine,Qt.FlatCap));n=round(5760*s)
            p.drawArc(QRectF(14,14,128,128),start,-n);start-=n
        p.setPen(QColor('#174b40'));p.setFont(QFont('PT Serif',16,QFont.Bold));p.drawText(self.rect(),Qt.AlignCenter,'100 %' if self.shares else '0 ₽');p.end()

class Guide(QWidget):
    def __init__(self,w):
        super().__init__(w);self.w=w;self.setFocusPolicy(Qt.StrongFocus)
        self.setAttribute(Qt.WA_StyledBackground,False);self.box=QFrame(self);self.box.setObjectName('coach')
        self.box.setStyleSheet('QFrame#coach{background:#fffff9;border-radius:20px} QLabel{background:transparent}')
        v=QVBoxLayout(self.box);v.setContentsMargins(17,14,17,14)
        self.step=label('','eyebrow');self.head=label('','subtitle',True);self.body=label('','muted',True)
        for a in (self.step,self.head,self.body):v.addWidget(a)
        self.back=button('←',lambda:self.moveBy(-1));self.next=button('Далее  →',lambda:self.moveBy(1),'primary')
        v.addLayout(row(button('Пропустить',self.finish),None,self.back,self.next))
        for b in self.box.findChildren(QPushButton):b.setStyleSheet('padding:8px 8px;font-size:12px;border-radius:15px')
        self.hide()
    def start(self):
        self.i=0;self.setGeometry(self.w.rect());self.show();self.raise_();self.setFocus();self.place()
    def focusNextPrevChild(self,forward):
        controls=[b for b in self.box.findChildren(QPushButton) if b.isEnabled()]
        now=QApplication.focusWidget()
        j=controls.index(now) if now in controls else -1
        controls[(j+(1 if forward else -1))%len(controls)].setFocus()
        return True
    def moveBy(self,n):
        self.i=max(0,self.i+n)
        if self.i>=6:self.finish()
        else:self.place()
    def finish(self):
        self.hide()
        try:(self.w.folder/'guide-v1').touch()
        except OSError:pass
    def keyPressEvent(self,e):
        if e.key()==Qt.Key_Escape:self.finish()
        elif e.key()==Qt.Key_Left:self.moveBy(-1)
        elif e.key() in (Qt.Key_Right,Qt.Key_Return):self.moveBy(1)
    def place(self):
        if not self.isVisible():return
        w=self.w;self.setGeometry(w.rect())
        a,h,b=[
          (w.nav[0],'Соберите своё хозяйство','В конструкторе откройте «Условия», задайте резерв и расходы. Начните с примера или с пустого проекта.'),
          (w.sc,'Смените сценарий','Выберите вариант спроса, цен и затрат. Сравните результат за год и потребность в деньгах.'),
          (w.nav[1],'Изучите прогноз','Переключайте результат, остаток и выручку. Наведите курсор на месяц, чтобы увидеть точную сумму.'),
          (w.nav[2],'Подберите сочетание','Задайте бюджет и выберите критерий. Программа сравнит доступные комбинации направлений.'),
          (w.save_b,'Сохраните вариант','Создайте отдельную версию перед изменением цен или состава хозяйства.'),
          (w.nav[3],'Вернитесь к проекту','Здесь можно открыть сохранённую версию или перенести проект через JSON. Кнопка «?» повторит обучение.')][self.i]
        self.head.setText(h);self.body.setText(b);self.step.setText('AGROVISTA    /    %d ИЗ 6'%(self.i+1))
        self.back.setEnabled(self.i>0);self.next.setText('Готово' if self.i==5 else 'Далее  →')
        self.hole=QRectF(a.mapTo(w,a.rect().topLeft()).x()-3,a.mapTo(w,a.rect().topLeft()).y()-3,a.width()+6,a.height()+6)
        self.box.setFixedWidth(min(360,w.width()-20));self.box.adjustSize()
        self.box.move(max(10,min(int(self.hole.center().x())-self.box.width()//2,w.width()-self.box.width()-10)),int(self.hole.bottom()+22));self.update()
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing)
        path=QPainterPath();path.addRect(QRectF(self.rect()));path.addRoundedRect(self.hole,15,15);p.fillPath(path,QColor(6,42,37,158))
        x=self.hole.center().x();y=self.box.y();tri=QPainterPath();tri.moveTo(x,y-16);tri.lineTo(x-13,y+1);tri.lineTo(x+13,y+1);tri.closeSubpath();p.fillPath(tri,QColor('#fffff9'));p.end()

class Editor(QDialog):
    def __init__(self,title,parent):
        super().__init__(parent);self.setWindowTitle(title);self.setModal(True)
        self.resize(min(610,parent.width()),min(760,parent.height()))
        lay=QVBoxLayout(self);lay.addWidget(label(title,'title',True))
        scroll=QScrollArea();scroll.setWidgetResizable(True);body=QWidget()
        self.form=QFormLayout(body);self.form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        self.form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        scroll.setWidget(body);lay.addWidget(scroll)
        self.err=label('','',True);self.err.setStyleSheet('color:#a53824');lay.addWidget(self.err)
        lay.addLayout(row(None,button('Отмена',self.reject),button('Применить',self.submit,'primary')))
        self.fields={}
    def add(self,k,text,widget):
        self.fields[k]=widget;self.form.addRow(text,widget);return widget
    def submit(self):
        try:self.save_data()
        except ValueError as ex:self.err.setText(str(ex));return
        self.accept()
    def values(self):
        return {k:(w.value() if isinstance(w,QSpinBox) else w.isChecked() if isinstance(w,QCheckBox) else w.currentData() if isinstance(w,QComboBox) else w.text().strip()) for k,w in self.fields.items()}
    def run(self):return self.exec() if hasattr(self,'exec') else self.exec_()

class ModuleEditor(Editor):
    def __init__(self,parent,p,idx,template=0):
        super().__init__('Новое направление' if idx is None else 'Настройки направления',parent)
        self.result_project=deepcopy(p);items=self.result_project['items']
        m=items[idx] if idx is not None else module(template,max([x['id'] for x in items]+[0])+1)
        if idx is None:
            base=m['name'];n=2
            while any(x['name'].casefold()==m['name'].casefold() for x in items):
                m['name']=base+' '+str(n);n+=1
            items.append(m)
        self.m=m
        self.add('name','Название',edit(m['name']));self.add('unit','Единица продажи',edit(m['unit']))
        c=self.add('parent','Источник объёма',Picker());c.addItem('Свой спрос',0)
        for x in items:
            if x is m:break
            c.addItem(x['name'],x['id'])
        c.setCurrentIndex(c.findData(m['parent']))
        for k,t,hi in [('volume','Объём в обычный месяц',1000000),('share','Доля клиентов источника, %',100),('limit','Лимит продаж в месяц',1000000),
                       ('price','Цена за единицу, ₽',10**9),('cost','Затраты на единицу, ₽',10**9),
                       ('fixed','Постоянные в месяц, ₽',10**9),('capital','Стартовые вложения, ₽',10**9),
                       ('start','Первый месяц продаж',12),('end','Последний месяц продаж',12)]:
            self.add(k,t,number(m[k],hi,int(k in ('start','end'))))
        for k,title in [('seasonal','Применять сезонность'),('enabled','Включить в проект')]:
            w=self.add(k,'',QCheckBox(title));w.setChecked(m[k])
        self.form.addRow(label('Связь означает одну дополнительную продажу у указанной доли клиентов источника. Постоянные расходы начисляются все 12 месяцев, пока направление включено.','muted',True))
        c.currentIndexChanged.connect(self.sync);self.sync()
    def sync(self,*_):
        own=self.fields['parent'].currentData()==0
        self.fields['share'].setEnabled(not own)
        for k in ('volume','seasonal'):self.fields[k].setEnabled(own)
    def save_data(self):
        self.m.update(self.values());validate(self.result_project)

class PlanEditor(Editor):
    def __init__(self,parent,p):
        super().__init__('Условия проекта',parent);self.result_project=deepcopy(p)
        self.add('name','Название',edit(p['name']))
        self.add('overhead','Общие расходы в месяц, ₽',number(p['overhead']))
        self.add('reserve','Деньги до старта, ₽',number(p['reserve']))
        self.add('rate','Ставка за год, %',number(p['rate'],500))
        self.form.addRow(label('Свой сценарий • 100 % соответствует плану','subtitle',True))
        for i,k in enumerate(['Спрос, %','Цена, %','Затраты на единицу, %']):self.add('s'+str(i),k,number(p['custom'][i],500))
        self.form.addRow(label('Сезонный спрос, % от обычного месяца','subtitle',True))
        for i,k in enumerate(MONTHS):self.add('m'+str(i),k,number(p['season'][i],500))
        self.form.addRow(button('Весь год по 100 %',lambda:[self.fields['m'+str(i)].setValue(100) for i in range(12)]))
    def save_data(self):
        v=self.values()
        v['custom']=[v.pop('s'+str(i)) for i in range(3)]
        v['season']=[v.pop('m'+str(i)) for i in range(12)]
        self.result_project.update(v);validate(self.result_project)

class Book:
    def __init__(self,path):
        self.db=sqlite3.connect(str(path))
        self.db.execute('CREATE TABLE IF NOT EXISTS plans (id INTEGER PRIMARY KEY, title TEXT, data TEXT)')
    def add(self,title,p):
        with self.db:
            self.db.execute('INSERT INTO plans(title,data) VALUES(?,?)',(title,json.dumps(validate(p),ensure_ascii=False)))
    def get(self):
        return [(i,t,validate(json.loads(s))) for i,t,s in self.db.execute('SELECT id,title,data FROM plans ORDER BY id DESC')]
    def delete(self,i):
        with self.db:self.db.execute('DELETE FROM plans WHERE id=?',(i,))

TILES=[4,5,6,2,3,7,1,8,9,10,11,12,13]
class Tile(QWidget):
    sheet=None
    def __init__(self,index,size=58):
        super().__init__();self.setFixedSize(size,size);self.index=index
        if Tile.sheet is None:Tile.sheet=QPixmap(str(ASSETS/'tiles.png'))
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing);p.setRenderHint(QPainter.SmoothPixmapTransform)
        path=QPainterPath();area=QRectF(self.rect());path.addRoundedRect(area,13,13);p.setClipPath(path)
        step=self.sheet.width()/4
        p.drawPixmap(area,self.sheet,QRectF(step*(self.index%4)+2,step*(self.index//4)+2,step-4,step-4));p.end()

def picture_for(m):
    return next((TILES[i] for field,j in [('name',0),('unit',1)] for i,c in enumerate(CATALOG) if c[j]==m[field]),13)

def quarter_rows(r):
    out=[]
    for i in range(4):
        rows=r['rows'][3*i:3*i+3]
        rev=sum(x['revenue'] for x in rows);net=sum(x['profit'] for x in rows)
        out.append([str(i+1)+' кв.',rev,rev-net,net,rows[-1]['cash']])
    return out

class Comparison(QWidget):
    def __init__(self,rows):
        super().__init__();self.rows=rows;self.setMinimumHeight(47*len(rows))
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing)
        m=max([1]+[abs(float(x)) for _,x in self.rows]);w=self.width();mid=w/2
        for i,(name,x) in enumerate(self.rows):
            y=47*i;p.setPen(QColor('#164e43'))
            p.drawText(0,y+16,name);p.drawText(QRectF(60,y,w-62,22),Qt.AlignRight|Qt.AlignVCenter,rub(x))
            p.setPen(Qt.NoPen);p.setBrush(QColor('#e8f0ed'));p.drawRoundedRect(QRectF(0,y+25,w,10),5,5)
            n=mid*float(x)/m;p.setBrush(QColor('#10846c' if n>=0 else '#c75634'))
            p.drawRoundedRect(QRectF(mid+min(0,n),y+25,abs(n),10),4,4)
            p.fillRect(QRectF(mid,y+22,1,16),QColor('#67857e'))
        p.end()

class Studio(QWidget):
    def __init__(self,folder):
        super().__init__();QFontDatabase.addApplicationFont(str(ASSETS/'PTF75F.ttf'));QFontDatabase.addApplicationFont(str(ASSETS/'PTF76F.ttf'));self.setWindowIcon(QIcon(str(ASSETS/'brand.png')));self.resize(1160,820);self.setWindowTitle('AgroVista • Конструктор хозяйства')
        self.folder=Path(folder);self.folder.mkdir(parents=True,exist_ok=True)
        self.book=Book(self.folder/'projects.sqlite');self.file=self.folder/'draft.json'
        self.pause=self.folder/"stop-leaves";self.motion=not self.pause.exists()
        self.p=project();self.history=[];self.page=0;self.compact=False
        msg=''
        if self.file.exists():
            try:self.p=read(self.file)
            except (ValueError,OSError) as ex:
                self.file=self.folder/('draft-'+datetime.now().strftime('%Y%m%d%H%M%S')+'.json')
                msg='Не удалось прочитать черновик. Оригинал сохранён. '+str(ex)
        self.setMinimumSize(320,460);self.layout_main=QVBoxLayout(self);self.layout_main.setSizeConstraint(QLayout.SetNoConstraint);v=self.layout_main;v.setSpacing(9)
        self.logo=label('AgroVista','brand');self.mark=label('');self.mark.setFixedSize(36,36);self.mark.setPixmap(self.windowIcon().pixmap(36,36));self.header=QGridLayout();v.addLayout(self.header)
        self.sc=combo([*SCENARIOS,'Свой'],1);self.sc.currentIndexChanged.connect(lambda *_:self.render())
        self.undo_b=button('Назад',self.undo);self.undo_b.setToolTip('Отменить последнее изменение')
        self.save_b=button('Сохранить',self.snapshot,'primary')

        self.help=button('?',lambda:self.guide.start());self.help.setToolTip('Повторить обучение');self.help.setFixedWidth(34);self.help.setStyleSheet('padding:7px 0;border-radius:16px')
        self.nav=[]
        for i,t in enumerate(['Конструктор','Прогноз','Сценарии','Проекты']):
            b=button(t,lambda i=i:self.go(i),"nav");b.setCheckable(True);self.nav.append(b)
        self.cols=3;self.narrow=False
        self.scroll=QScrollArea();self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff);v.addWidget(self.scroll,1)
        self.message=label(msg,'muted',True);v.addWidget(self.message)
        self.render()
        self.guide=Guide(self);self.breeze=Breeze(self)
        if not (self.folder/'guide-v1').exists():QTimer.singleShot(0,self.guide.start)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        if hasattr(self,"breeze"):self.breeze.setGeometry(self.rect())
        if hasattr(self,"guide"):QTimer.singleShot(0,self.guide.place)
        small=self.width()<810
        cols=3 if self.width()>=1050 else 2 if self.width()>=720 else 1
        narrow=self.width()<1100
        if (self.width()<900)!=getattr(self,"stack",False) or small!=self.compact or self.cols!=cols or narrow!=self.narrow:
            self.stack=self.width()<900;self.cols=cols;self.narrow=narrow
            self.compact=small;QTimer.singleShot(0,self.render)
    def wind(self,on):
        self.motion=on;self.breeze.sync()
        try:
            if on:self.pause.unlink(missing_ok=True)
            else:self.pause.touch()
        except OSError:self.message.setText('Не удалось сохранить настройку листопада.')
    def go(self,i):
        self.page=i;self.render()
    def undo(self):
        if self.history:self.commit(self.history.pop(),False)
    def commit(self,q,remember=True):
        validate(q)
        if remember:self.history=(self.history+[deepcopy(self.p)])[-30:]
        self.p=deepcopy(q);self.message.setText('')
        try:write(self.p,self.file)
        except OSError as ex:self.message.setText('Черновик не сохранён. '+str(ex))
        self.render()
    def render(self):
        if getattr(self,"currentTheme",None)!=self.page:
            self.currentTheme=self.page;self.setStyleSheet(theme(self.page))
        while self.header.count():self.header.takeAt(0)
        if hasattr(self,'wrap'):
            self.wrap.hide()
            for b in self.nav:b.setParent(self);b.show()
        for k in range(12):self.header.setColumnStretch(k,0)
        pad=10 if self.compact else 24
        self.layout_main.setContentsMargins(pad,11,pad,6)
        self.undo_b.setEnabled(bool(self.history));self.mark.setVisible(not self.compact)
        self.logo.setStyleSheet('font-size:18px' if self.compact else '')
        self.header.addWidget(self.help,1 if self.compact else 0,11);self.header.addWidget(self.logo,0,1);self.header.addWidget(self.mark,0,0)
        self.header.setHorizontalSpacing(4);self.header.setVerticalSpacing(7)
        self.header.setColumnStretch(2,1)
        self.sc.setFixedWidth(84 if self.compact else 115)
        self.undo_b.setText('↶' if self.compact else 'Назад')
        self.save_b.setText('Сохранить');self.save_b.setIcon(QIcon() if self.compact else glyph('Сохранить','primary'));self.undo_b.setIcon(QIcon() if self.compact else glyph('Назад',''))
        for k,bb in enumerate([self.sc,self.undo_b,self.save_b]):self.header.addWidget(bb,0,8+k)
        if self.narrow:
            wrapper=QWidget();wrapper.setLayout(row(*self.nav));wrapper.layout().setContentsMargins(0,0,0,0)
            self.header.addWidget(wrapper,1,0,1,11)
            if hasattr(self,'wrap'):self.wrap.deleteLater()
            self.wrap=wrapper
        else:
            for j,bb in enumerate(self.nav):self.header.addWidget(bb,0,j+3)
            self.header.setColumnStretch(7,1)
            if hasattr(self,'wrap'):self.wrap.deleteLater();del self.wrap
        for i,b in enumerate(self.nav):
            b.setChecked(self.page==i)
            b.setText((['Состав','Год','Планы','Архив'] if self.compact else ['Конструктор','Прогноз','Сценарии','Проекты'])[i])
            b.setStyleSheet('padding:10px 3px;font-size:12px' if self.compact else '')
        for bb in [self.undo_b,self.save_b]:bb.setStyleSheet('padding:9px 5px;font-size:12px;border-radius:10px' if self.compact else '')
        self.scenario=self.sc.currentText();self.r=forecast(self.p,self.scenario)
        page=QWidget();self.v=QVBoxLayout(page);self.v.setContentsMargins(4,4,4,4);self.v.setSpacing(15)
        [self.design,self.year,self.scenarios,self.archive][self.page]()
        self.v.addStretch();old=self.scroll.takeWidget()
        if old:old.deleteLater()
        self.scroll.setWidget(page)
        if hasattr(self,"guide") and self.guide.isVisible():self.guide.raise_();QTimer.singleShot(0,self.guide.place)
    def landscape(self,title,primary=None):
        mini=self.page!=0
        bg=Landscape(mini,self.compact,self.page);v=QVBoxLayout(bg)
        gap=16 if self.compact else 32
        v.setContentsMargins(gap,112 if self.compact and not mini else 15,10,15);v.setSpacing(8);v.addStretch()
        v.addWidget(label(['МОЁ ХОЗЯЙСТВО', 'ФИНАНСЫ', 'ВАРИАНТЫ', 'КОЛЛЕКЦИЯ'][self.page],'eyebrow'))
        name=label(title,'hero');name.setToolTip(title)
        name.setStyleSheet('font-size:%dpx;font-style:italic'%(24 if self.compact else 38 if mini else 40))
        width=(self.width()-70 if not mini else int(self.width()*.48)) if self.compact else int((self.width()-70)*.386)
        name.setText(name.fontMetrics().elidedText(title,Qt.ElideRight,width*2) if len(title)>42 else title)
        name.setWordWrap(True);name.setMaximumWidth(width);v.addWidget(name)
        if mini and not self.compact:
            v.addWidget(label(['','Доходы и расходы по месяцам','Как изменится результат за год','Примеры и сохранённые версии'][self.page],'muted'))
        if not mini:
            v.addWidget(label('Конструктор агроэкотуризма','muted'))
            v.addSpacing(6)
            buttons=[button('Условия',self.plan,'primary'),button('С нуля',lambda:self.new(True),'secondary'),button('Пример',lambda:self.new(False),'secondary')]
            if self.compact or self.width()<950:
                for x in buttons:x.setIcon(QIcon());x.setStyleSheet('font-size:12px;padding:7px 8px;border-radius:16px')
            v.addLayout(row(*buttons,None))
        v.addStretch();self.v.addWidget(bg)
        if not mini:bg.switch=Switch(bg,self);bg.switch.move(bg.width()-139,10);self.switch=bg.switch
        if primary:self.v.addLayout(row(None,primary))
    def metrics(self,pairs):
        grid=QGridLayout();grid.setSpacing(12)
        for i,(name,x) in enumerate(pairs):
            f,l=card();texts=QVBoxLayout();texts.setSpacing(2)
            texts.addWidget(label(name,'muted'));amount=label(rub(x),'negative' if x<0 else 'metric',True);texts.addWidget(amount)
            r=row(Symbol(['coins','rise','fund'][i],38 if self.compact else 46));r.setSpacing(12);r.addLayout(texts,1);l.addLayout(r)
            n=1 if self.compact else len(pairs)
            grid.addWidget(f,i//n,i%n);grid.setColumnStretch(i%n,1)
        self.v.addLayout(grid)
    def design(self):
        p=self.p;r=self.r;v=self.v
        self.landscape(p['name'])
        self.metrics([('Выручка за год',r['revenue']),('Результат за год',r['profit']),('Сверх резерва',r['gap'])])
        self.catalog=combo([m[0] for m in CATALOG]);self.catalog.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Fixed)
        head=label('Направления','title')
        add=button('+ Добавить',lambda:self.edit_module(None),'primary')
        if self.compact:v.addWidget(head);v.addLayout(row(self.catalog,add))
        else:
            self.catalog.setFixedWidth(248);v.addLayout(row(head,None,self.catalog,add))
        names={m['id']:m['name'] for m in p['items']}
        if not names:v.addWidget(label('Выберите шаблон или «Своё направление» и задайте объём, цену и лимит.','subtitle',True))
        grid=QGridLayout();grid.setSpacing(12)
        for j in range(self.cols):grid.setColumnStretch(j,1)
        for i,m in enumerate(p['items']):
            f,l=card();s=r['summary'][m['id']]
            title=label(m['name'],'subtitle',True)
            k='tea' if 'кафе' in m['name'].lower() else 'shop' if 'магазин' in m['name'].lower() else 'route'
            h=row(Tile(picture_for(m)),title);h.setStretch(1,1);l.addLayout(h)
            source=(names[m['parent']]+' × '+str(m['share'])+' %') if m['parent'] else ('Свой спрос • '+str(m['volume'])+' в месяц')
            l.addWidget(label(source,'muted',True))
            l.addWidget(label(rub(m['price'])+' за '+m['unit']+'   ·   Лимит '+str(m['limit']),'muted',True))
            if m['enabled']:
                l.addLayout(row(label('Продажи за год','tiny'),None,label(str(s['units']),'subtitle')))
                l.addLayout(row(label('Сверх лимита','tiny'),None,label(str(s['lost']),'subtitle')))
                l.addLayout(row(label('Вклад за год','tiny'),None,label(rub(s['margin']),'amount',True)))
                if m['parent'] and not r['summary'][m['parent']]['units']:l.addWidget(label('Нет продаж у источника. Постоянные расходы сохраняются.','muted',True))
            else:l.addWidget(label('Выключено','muted'))
            l.addStretch()
            actions=[button('Изменить',lambda i=i:self.edit_module(i)),button('Выключить' if m['enabled'] else 'Включить',lambda i=i:self.toggle(i)),button('Убрать',lambda i=i:self.drop(i),'danger')]
            for a in actions:
                a.setStyleSheet('padding:6px 5px;font-size:12px;border-radius:14px')
                if (self.width()-60)/self.cols<350:a.setIcon(QIcon())
            l.addLayout(row(*actions))
            grid.addWidget(f,i//self.cols,i%self.cols)
        v.addLayout(grid)
        v.addWidget(label('Вклад учитывает собственные расходы направления. Общие расходы вычитаются один раз для всего проекта.','muted',True))
    def plan(self):
        d=PlanEditor(self,self.p)
        if d.run():self.commit(d.result_project)
    def edit_module(self,i):
        d=ModuleEditor(self,self.p,i,self.catalog.currentIndex())
        if d.run():self.commit(d.result_project)
    def new(self,empty):
        self.commit(project(empty));self.sc.setCurrentIndex(1)
        if empty:self.plan()
    def toggle(self,i):
        q=deepcopy(self.p);q['items'][i]['enabled']=not q['items'][i]['enabled'];self.commit(q)
    def drop(self,i):
        q=deepcopy(self.p)
        try:remove(q,q['items'][i]['id']);self.commit(q)
        except ValueError as ex:QMessageBox.information(self,'Связанные продажи',str(ex))
    def review(self):
        dialog=Review(self,rub)
        try:
            dialog.exec() if hasattr(dialog,'exec') else dialog.exec_()
        finally:
            dialog.deleteLater()
    def year(self):
        r=self.r;v=self.v;self.landscape('Прогноз')
        v.addLayout(row(None,button('План и факт',self.review,'primary'),button('Экспорт CSV',lambda:self.export(True))))
        self.metrics([('Вложения',r['capital']),('Остаток в декабре',r['cash']),('NPV за 12 месяцев',r['npv'])])
        f,l=card();g,t=card()
        self.series=combo(['Результат','Остаток','Выручка']);self.series.setMinimumWidth(140)
        detail=label('','subtitle',True)
        if self.compact:l.addWidget(self.series);l.addWidget(detail)
        else:l.addLayout(row(self.series,None,detail))
        self.graph=Graph(r,detail);l.addWidget(self.graph);self.series.currentIndexChanged.connect(self.graph.select)
        first=MONTHS[r['first']-1] if r['first'] else ('вложений нет' if not r['capital'] else 'дольше года')
        l.addWidget(label('Первое покрытие вложений без дисконта — '+first+'. Порог выручки при прежней структуре — '+rub(r['threshold'])+'.','muted',True))
        t.addWidget(label('Структура выручки','subtitle'))
        parts=sorted([(r['summary'][m['id']]['revenue'],m['name']) for m in self.p['items'] if r['summary'][m['id']]['revenue']>0],reverse=True)
        if len(parts)>6:parts=parts[:5]+[(sum(x for x,_ in parts[5:]),'Прочие')]
        t.addWidget(Ring([float(x/r['revenue']) for x,_ in parts]),0,Qt.AlignHCenter)
        if not parts:t.addWidget(label('Нет продаж за год','muted'))
        for i,(x,name) in enumerate(parts):
            dot=label('●');dot.setStyleSheet('color:'+COLORS[i]);item=label(name,'muted',True);item.setToolTip(rub(x))
            t.addLayout(row(dot,item,None,label(('%0.1f %%'%(100*x/r['revenue'])).replace('.',','))))
        t.addStretch()
        if self.width()<900:v.addWidget(f);v.addWidget(g)
        else:
            pair=row(f,g);pair.setStretch(0,2);pair.setStretch(1,1);v.addLayout(pair)
        v.addWidget(table(['Месяц','Выручка','Переменные','Постоянные','Результат','Остаток'],[[MONTHS[i]]+[rub(x[k]) for k in ('revenue','variable','fixed','profit','cash')] for i,x in enumerate(r['rows'])]))
        v.addWidget(label('Сводка по кварталам','title'))
        qr=quarter_rows(r)
        v.addWidget(Comparison([(a[0],a[3]) for a in qr]))
        v.addWidget(table(['Период','Выручка','Расходы','Результат','Остаток'],[[a[0]]+[rub(x) for x in a[1:]] for a in qr]))
        margin=('%.1f %%'%(100*r['profit']/r['revenue'])).replace('.',',') if r['revenue'] else '—'
        v.addWidget(label('Рентабельность продаж  '+margin+'   ·   Месяцы с убытком  '+str(sum(x['profit']<0 for x in r['rows']))+' из 12','subtitle',True))
        v.addWidget(label('Вложения списываются до января. Остаток учитывает резерв. NPV исключает резерв и остаточную стоимость активов. Налоги, кредиты и амортизация не моделируются.','muted',True))
    def scenarios(self):
        v=self.v;p=self.p
        self.landscape('Сценарии',button('Свой сценарий',self.plan))
        v.addWidget(label('Индексы в процентах от плана. Изменяются спрос независимых направлений, цены и затраты на единицу.','muted',True))
        data=[]
        for name,factors in {**SCENARIOS,'Свой':p['custom']}.items():
            r=forecast(p,name)
            data.append([name,*map(str,factors),rub(r['profit']),rub(r['gap']),rub(r['npv'])])
        v.addWidget(table(['Вариант','Спрос','Цена','Затраты','Результат','Дефицит','NPV'],data))
        v.addWidget(label('Годовой результат относительно нуля','subtitle',True))
        v.addWidget(Comparison([(name,forecast(p,name)['profit']) for name in [*SCENARIOS,'Свой']]))
        self.experiment()
        v.addWidget(label('Что даёт каждое направление','title',True))
        v.addWidget(label('Последний столбец показывает, на сколько изменится результат проекта, если отключить направление. Зависимые точки останутся открытыми.','muted',True))
        data=[]
        for m in p['items']:
            if m['enabled']:
                s=self.r['summary'][m['id']]
                data.append([m['name'],s['units'],s['lost'],rub(s['margin']),rub(-delta(p,m['id'],self.scenario))])
        if data:v.addWidget(table(['Направление','Продано','Сверх лимита','Вклад','При отключении'],data))
        v.addWidget(label('Подбор состава проекта','title',True))
        self.budget=number(p['reserve']);self.objective=combo(['NPV','Результат'])
        self.liquid=QCheckBox('Исключить кассовые разрывы');self.liquid.setChecked(True)
        v.addLayout(row(label('Лимит вложений, ₽'),self.budget,None))
        v.addLayout(row(self.objective,button('Подобрать',self.search,'primary'),None))
        v.addWidget(self.liquid);self.best=label('До 12 включённых направлений. Учитываются зависимости.','muted',True)
        v.addWidget(self.best);self.variants=QListWidget();self.variants.setMinimumHeight(155);self.variants.setWordWrap(True);self.variants.hide()
        v.addWidget(self.variants);self.apply_variant=button('Открыть выбранный состав',self.use_variant);self.apply_variant.hide();v.addWidget(self.apply_variant)
        for sig in [self.budget.valueChanged,self.objective.currentIndexChanged,self.liquid.toggled]:sig.connect(self.reset_search)
        v.addWidget(label('Сравнить другие сочетания можно в разделе проектов. Сохраните каждый состав под отдельным именем.','muted',True))
    def reset_search(self,*_):
        self.variants.hide();self.apply_variant.hide();self.best.setText('Нажмите «Подобрать» для нового расчёта.')
    def search(self):
        self.reset_search();self.variants.clear()
        key=['npv','profit'][self.objective.currentIndex()]
        try:self.options=optimize(self.p,self.budget.value(),self.scenario,self.liquid.isChecked(),key)
        except ValueError as ex:self.best.setText(str(ex));return
        if not self.options:self.best.setText('Нет допустимых сочетаний. Проверьте лимит, резерв и связи.');return
        self.best.setText('Допустимых сочетаний — '+str(len(self.options))+'. Показано до 10 лучших. Пустой проект не рассматривается.'+(' Все варианты убыточны по выбранному критерию.' if self.options[0][1]<0 else ''))
        for ids,score,cap,profit,gap in self.options[:10]:
            names=' + '.join(m['name'] for m in self.p['items'] if m['id'] in ids)
            self.variants.addItem(names+'\n'+self.objective.currentText()+' '+rub(score)+'   •   Вложения '+rub(cap)+'   •   Дефицит '+rub(gap))
        self.variants.show();self.variants.setCurrentRow(0);self.apply_variant.show()
        QTimer.singleShot(0,lambda:self.scroll.ensureWidgetVisible(self.apply_variant))
    def use_variant(self):
        i=self.variants.currentRow()
        if i<0:return
        ids=self.options[i][0];q=deepcopy(self.p)
        for m in q['items']:m['enabled']=m['id'] in ids
        self.page=0;self.commit(q)
    def snapshot(self):
        name,ok=QInputDialog.getText(self,'Сохранить состав','Название версии',QLineEdit.Normal,self.p['name']+' • '+datetime.now().strftime('%d.%m %H:%M'))
        if ok and name.strip():
            self.book.add(name.strip()[:80],self.p);self.go(3);self.message.setText('Версия сохранена')
    def templates(self):
        self.v.addWidget(label('Примеры','title'));grid=QGridLayout()
        base=ASSETS/'examples' if (ASSETS/'examples').exists() else ASSETS.parent/'examples'
        for i,name in enumerate(['Orchard','Apiary','Stay','Cheese']):
            q=read(base/(name+'.json'));a,b=card()
            group=QVBoxLayout();group.addWidget(label(q['name'],'subtitle',True));group.addWidget(label('За год · '+rub(forecast(q,self.scenario)['profit']),'muted',True))
            line=row(Tile(i,62));line.addLayout(group,1)
            open_btn=button('Открыть',lambda q=q:self.open_sample(q))
            if self.compact:b.addLayout(line);b.addWidget(open_btn)
            else:line.addWidget(open_btn);b.addLayout(line)
            n=1 if self.compact else 2;grid.addWidget(a,i//n,i%n)
        self.v.addLayout(grid)
    def open_sample(self,q):
        self.page=0;self.commit(q)
    def experiment(self):
        panel,box=card();box.addWidget(label('Что, если…','title'))
        box.addWidget(label('100 % соответствует плану. Подберите значения и посмотрите, как изменится результат.','muted',True))
        self.inputs=[];self.sliders=[]
        for caption,x in zip(['Спрос','Цена','Затраты на единицу'],self.p['custom']):
            slider=QSlider(Qt.Horizontal);slider.setRange(0,500);slider.setValue(x)
            val=number(x,500);val.setSuffix(' %');val.valueChanged.connect(slider.setValue);slider.valueChanged.connect(val.setValue)
            self.inputs.append(val);self.sliders.append(slider)
            h=row(label(caption,'muted'),slider,val);h.setStretch(1,1);box.addLayout(h)
        self.est=label('','subtitle',True);box.addWidget(self.est)
        for val in self.inputs:val.valueChanged.connect(self.preview)
        self.preview();box.addLayout(row(button('К плану',lambda:[x.setValue(100) for x in self.inputs]),button('Применить',self.apply_trial,'primary'),None))
        self.v.addWidget(panel)
    def preview(self,*_):
        q=dict(self.p,custom=[x.value() for x in self.inputs]);r=forecast(q,'Свой')
        self.est.setText('За год  '+rub(r['profit'])+'   ·   Разница с планом  '+rub(r['profit']-forecast(q)['profit'])+'   ·   Дефицит  '+rub(r['gap']))
    def apply_trial(self):
        q=dict(self.p,custom=[x.value() for x in self.inputs]);self.sc.blockSignals(True);self.sc.setCurrentIndex(3);self.sc.blockSignals(False)
        self.page=1;self.commit(q)
    def archive(self):
        v=self.v;self.landscape('Проекты')
        v.addLayout(row(button('Открыть JSON',self.import_file),button('Сохранить JSON',lambda:self.export(False)),None))
        self.templates()
        v.addWidget(label('Каждая версия пересчитана для выбранного сценария. Первая строка — открытый проект.','muted',True))
        self.saved=self.book.get()
        data=[]
        for i,t,q in [(0,'Текущий',self.p)]+self.saved:
            r=forecast(q,self.scenario)
            data.append([t,rub(r['revenue']),rub(r['profit']),rub(r['profit']-self.r['profit']),rub(r['gap'])])
        self.listing=table(['Версия','Выручка','Результат','К текущему','Дефицит'],data)
        self.listing.setSelectionMode(QAbstractItemView.SingleSelection);v.addWidget(self.listing)
        if self.saved:self.listing.selectRow(1)
        v.addLayout(row(button('Загрузить',lambda:self.choose(False),'primary'),button('Удалить',lambda:self.choose(True),'danger'),None))
        v.addWidget(label('Черновик сохраняется локально. Для переноса используйте JSON. Версии хранятся в базе SQLite на этом устройстве.','muted',True))
    def choose(self,delete):
        j=self.listing.currentRow()
        if j<1:return
        i,t,p=self.saved[j-1]
        if delete:
            if QMessageBox.question(self,'Удаление','Удалить выбранную версию?')==QMessageBox.Yes:self.book.delete(i);self.render()
        else:self.page=0;self.commit(p)
    def export(self,as_csv):
        ext='csv' if as_csv else 'json'
        path,_=QFileDialog.getSaveFileName(self,'Сохранить','AgroVista.'+ext,'Файл (*.'+ext+')')
        if not path:return
        if not path.lower().endswith('.'+ext):path+='.'+ext
        try:(export_csv if as_csv else write)(self.p,path);self.message.setText('Сохранено • '+path)
        except OSError as ex:QMessageBox.warning(self,'Ошибка записи',str(ex))
    def import_file(self):
        path,_=QFileDialog.getOpenFileName(self,'Проект','','JSON (*.json)')
        if path:
            try:q=read(path);self.page=0;self.commit(q)
            except (OSError,ValueError,RecursionError) as ex:QMessageBox.warning(self,'Ошибка чтения',str(ex))

if __name__=='__main__':
    app=QApplication(sys.argv);app.setApplicationName('AgroVista');app.setWindowIcon(QIcon(str(ASSETS/'brand.png')));app.setStyle('Fusion');app.setStyleSheet(STYLE)
    folder=QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)
    win=Studio(folder);win.show()
    sys.exit(app.exec() if hasattr(app,'exec') else app.exec_())

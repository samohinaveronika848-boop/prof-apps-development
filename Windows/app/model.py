"""Модель AgroVista. Никаких внешних данных или сторонних зависимостей."""
import csv
import json
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_CEILING
from pathlib import Path
from copy import deepcopy

MONTHS = 'Янв Фев Мар Апр Май Июн Июл Авг Сен Окт Ноя Дек'.split()
SEASON = [40,45,65,90,120,145,160,150,115,85,50,45]
# Название, единица, объём, лимит, цена, расходы на единицу, постоянные, вложение
CATALOG = [
    ('Экскурсии','билет',400,500,700,140,65000,350000),
    ('Фермерское кафе','обед',120,180,650,290,32000,220000),
    ('Магазин продуктов','набор',90,110,950,510,18000,90000),
    ('Глэмпинг','домик × ночь',55,90,4200,1400,60000,2100000),
    ('Сыроварня','кг',250,400,1650,940,85000,900000),
    ('Мастер-классы','место',65,80,1500,440,28000,140000),
    ('Пасека','банка мёда',140,220,780,280,29000,260000),
    ('Прокат велосипедов','прокат',90,150,600,100,19000,140000),
    ('Доставка по подписке','коробка',80,160,2300,1600,22000,80000),
    ('Корпоративные выезды','группа',5,9,45000,22000,38000,120000),
    ('Площадка для событий','день',6,12,25000,7000,37000,460000),
    ('Партнёрские продажи','комиссия',40,100,400,50,4500,10000),
    ('Своё направление','ед.',0,100,0,0,0,0)]
FIELDS = ('name','unit','volume','limit','price','cost','fixed','capital')
SCENARIOS = {'Спад':(70,95,115),'План':(100,100,100),'Рост':(125,105,105)}
def module(i,ident):
    return dict(zip(FIELDS,CATALOG[i]),id=ident,parent=0,share=30,start=1,end=12,enabled=True,seasonal=True)

def project(empty=False):
    p=dict(version=1,name='Новый проект' if empty else 'Яблоневый сад',overhead=0 if empty else 45000,
           reserve=0 if empty else 750000,rate=12,season=SEASON.copy(),custom=[90,100,110],items=[])
    if not empty:
        p['items']=[module(i,i+1) for i in range(3)]
        p['items'][1].update(parent=1,share=45)
        p['items'][2].update(parent=1,share=25)
    return p

def validate(p):
    def require(ok,message):
        if not ok: raise ValueError(message)
    def integer(x,lo=0,hi=1000000000):
        require(type(x) is int and lo<=x<=hi,f'Ожидается целое число от {lo} до {hi}')
    def title(x):
        require(type(x) is str and 0<len(x.strip())<=64 and x.isprintable(),'Введите название длиной до 64 знаков')
    require(type(p) is dict and p.get('version')==1,'Нужен проект AgroVista версии 1')
    title(p.get('name'))
    for k in ('overhead','reserve'):integer(p.get(k))
    integer(p.get('rate'),0,500)
    for k,n in [('season',12),('custom',3)]:
        a=p.get(k)
        require(type(a) is list and len(a)==n,'Проверьте длину ряда параметров')
        for x in a:integer(x,0,500)
    items=p.get('items')
    require(type(items) is list and len(items)<=50,'Допускается до 50 направлений')
    ids=set();names=set()
    for m in items:
        require(type(m) is dict,'Ошибка структуры направления')
        title(m.get('name'));title(m.get('unit'))
        integer(m.get('id'),1);integer(m.get('parent'))
        require(m['id'] not in ids and m['name'].strip().casefold() not in names,'Повтор названия или кода направления')
        require(m['parent']==0 or m['parent'] in ids,'Источник продаж должен находиться выше в списке')
        ids.add(m['id']);names.add(m['name'].strip().casefold())
        for k in ('enabled','seasonal'):require(type(m.get(k)) is bool,'Ошибка переключателя')
        for k in ('volume','limit'):integer(m.get(k),0,1000000)
        for k in ('price','cost','fixed','capital'):integer(m.get(k))
        integer(m.get('share'),0,100);integer(m.get('start'),1,12);integer(m.get('end'),m['start'],12)
    return p

def read(path):
    if Path(path).stat().st_size>500000:raise ValueError('Файл превышает 500 КБ')
    return validate(json.loads(Path(path).read_text(encoding='utf-8-sig')))

def write(p,path):
    path=Path(path)
    text=json.dumps(validate(p),ensure_ascii=False,indent=2)
    temp=path.with_suffix(path.suffix+'.tmp')
    temp.write_text(text,encoding='utf-8')
    temp.replace(path)

def forecast(p,scenario='План'):
    validate(p)
    demand,price,cost=p['custom'] if scenario=='Свой' else SCENARIOS[scenario]
    items=p['items']
    def total(key):return sum(m[key] for m in items if m['enabled'])
    investment=total('capital')
    cash=low=p['reserve']-investment
    cumulative=-investment
    rows=[];summary={m['id']:dict(units=0,lost=0,revenue=D(0),variable=D(0),margin=D(0)) for m in items}
    npv=D(-investment);first=None
    for month,s in enumerate(p['season'],1):
        flows={}
        for m in items:
            active=m['enabled'] and m['start']<=month<=m['end']
            if m['parent']:
                raw=D(flows[m['parent']]['units']*m['share'])/100
            else:
                raw=D(m['volume']*demand*(s if m['seasonal'] else 100))/10000
            potential=int(raw.to_integral_value(rounding=ROUND_HALF_UP)) if active else 0
            units=min(potential,m['limit'])
            rev=D(units*m['price']*price)/100
            var=D(units*m['cost']*cost)/100
            f=dict(units=units,lost=potential-units,revenue=rev,variable=var,margin=rev-var-(m['fixed'] if m['enabled'] else 0))
            flows[m['id']]=f
            for k,v in f.items():summary[m['id']][k]+=v
        rev=sum((f['revenue'] for f in flows.values()),D(0))
        var=sum((f['variable'] for f in flows.values()),D(0))
        fixed=p['overhead']+total('fixed')
        profit=rev-var-fixed
        cumulative+=profit
        cash+=profit;low=min(low,cash)
        if cumulative>=0 and first is None and investment:first=month
        npv+=profit/(1+D(p['rate'])/100)**(D(month)/12)
        rows.append(dict(month=month,revenue=rev,variable=var,fixed=fixed,profit=profit,cash=cash,flows=flows))
    totals={k:sum(r[k] for r in rows) for k in ('revenue','variable','fixed','profit')}
    contribution=totals['revenue']-totals['variable']
    threshold=(D(totals['fixed'])*totals['revenue']/contribution).to_integral_value(rounding=ROUND_CEILING) if contribution>0 else None
    return dict(**totals,capital=investment,cash=cash,gap=max(0,-low),npv=npv.quantize(D('0.01'),rounding=ROUND_HALF_UP),
                first=first,threshold=threshold,rows=rows,summary=summary)

def remove(p,ident):
    if any(m['parent']==ident for m in p['items']):raise ValueError('Сначала смените источник у связанных направлений')
    p['items']=[m for m in p['items'] if m['id']!=ident]

def delta(p,ident,scenario='План'):
    q=deepcopy(p)
    next(m for m in q['items'] if m['id']==ident)['enabled']=False
    return forecast(p,scenario)['profit']-forecast(q,scenario)['profit']

def export_csv(p,path):
    with open(path,'w',encoding='utf-8-sig',newline='') as fh:
        writer=csv.writer(fh,delimiter=';')
        writer.writerow(['Сценарий','Месяц','Выручка','Переменные','Постоянные','Результат','Остаток денег'])
        for name in [*SCENARIOS,'Свой']:
            for r in forecast(p,name)['rows']:
                writer.writerow([name,MONTHS[r['month']-1]]+[str(r[k]).replace('.',',') for k in ('revenue','variable','fixed','profit','cash')])

def optimize(p,budget,scenario='План',no_gap=True,criterion='npv'):
    """Ранжировать замкнутые подмножества включённых модулей."""
    validate(p)
    candidates=[m for m in p['items'] if m['enabled']]
    if len(candidates)>12:raise ValueError('Оставьте включёнными не более 12 направлений для перебора')
    result=[]
    for mask in range(1,1<<len(candidates)):
        group=[m for i,m in enumerate(candidates) if mask & (1<<i)]
        if sum(m['capital'] for m in group)>budget:continue
        ids={m['id'] for m in group}
        if any(m['parent'] and m['parent'] not in ids for m in group):continue
        r=forecast(dict(p,items=group),scenario)
        if no_gap and r['gap']>0:continue
        result.append((ids,r[criterion],r['capital'],r['profit'],r['gap']))
    return sorted(result,key=lambda x:(-x[1],x[2],len(x[0])))

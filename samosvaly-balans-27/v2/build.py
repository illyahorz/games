import json,re,io,base64,html,os,statistics as st
from PIL import Image
from shots import SH,P1S,P2S
C='/tmp/ib/r26/final/critic/';e=html.escape
c1={x['место']:x for x in json.load(open(C+'claude.json'))['уровни']}
c2={x['место']:x for x in json.load(open(C+'claude-2.json'))['уровни']}
def lst(f):
    d=json.load(open(f));
    if isinstance(d,dict):
        for k in('levels','уровни'):
            if k in d:return d[k]
    return d
a1={int(x['k']):x for x in lst(C+'astra.json')}
a2={int(x.get('k') or x.get('place') or x.get('место')):x for x in lst(C+'astra-2.json')} if os.path.exists(C+'astra-2.json') else {}
EN=['ease','interest','fairness','start','end','label'];RU=['легкость','интерес','честность','начало','конец','подпись'];HD=['Лёгкость','Интерес','Честность','Начало','Конец','Подпись верна']
def ty(t):
    'без тире и стрелок'
    t=re.sub(r'(\d+(?:,\d+)?)[–—-](\d+(?:,\d+)?)%',r'от \1 до \2%',t)
    t=re.sub(r'(\d+)[–—](\d+)-(\w+)',r'с \1 по \2-\3',t)
    t=re.sub(r'(\d+(?:,\d+)?)[–—](\d+(?:,\d+)?)',r'\1…\2',t)
    t=re.sub(r'\s+[—–]\s+',', ',t).replace('—',', ').replace('–',' ')
    return re.sub(r'\s*(→|⇒|->)\s*',', стало ',t)
SP=[('Цена — ','Цена: '),('на 30–31-м появилась','на ходах 30 и 31 появилась'),('на 10–13-м','на ходах с 10 по 13'),('на 12–18-й','на ходы с 12 по 18'),('на 8–10-м','на местах с 8 по 10'),('на 7–10-м почти','на ходах с 7 по 10 почти'),('стена 31–34 убрана','стена на ходах с 31 по 34 убрана')]
def fix(t):
    for a,b in SP:t=t.replace(a,b)
    return ty(re.sub(r'(\d+)[–—](\d+)(?!\d|%|-\w)',r'с \1 по \2',t))
E=lambda t:e(fix(str(t)),quote=False)
f=lambda v:str(int(v+.5));f1=lambda v:f'{v:.1f}'.replace('.',',')
def img(p,w):
    i=Image.open(p).convert('RGB')
    if i.width>w:i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS)
    b=io.BytesIO();i.save(b,'JPEG',quality=78);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
TAG={'проба1':'первая проба, ещё старше','было':'было','стало':'стало'}
extra=json.load(open('astra2_shots.json')) if os.path.exists('astra2_shots.json') else {}
for k,v in extra.items():SH.setdefault(int(k),[]).extend(tuple(x) for x in v)
def fig(t,p,c):
    return f'<figure class="{"now" if t=="стало" else "old"}"><img loading="lazy" src="{img(p,420)}" alt="{e(c)}"><figcaption><b>{TAG[t]}.</b> {E(c)}</figcaption></figure>'
tr=lambda d:' / '.join(f(d[a]) for a in('цвет','ход','средний'))
# кривая
X=lambda i:46+(i-1)*37.5;Y=lambda v:300-(v-30)*4.2
CL={'Лёгкий':'Л','Средний':'Ср','Сложный':'Сл'};CC={'Лёгкий':'e','Средний':'m','Сложный':'h'}
W1=[c2[i]['было']['победы']['ход'] for i in range(1,28)];W2=[c2[i]['стало']['победы']['ход'] for i in range(1,28)]
svg=[f'<svg viewBox="0 0 1060 372" role="img" aria-label="Победы игрока, который считает на один ход, по 27 местам. Было и стало">']
for i in range(1,28):
    k=c2[i]['класс'];svg.append(f'<rect x="{X(i)-18.75:.1f}" y="48" width="37.5" height="252" fill="{ {"Лёгкий":"#eaf3e6","Средний":"#fcfaf5","Сложный":"#f8e9e2"}[k] }"/>')
for v in range(30,91,10):svg.append(f'<line x1="27" x2="1040" y1="{Y(v)}" y2="{Y(v)}" stroke="#e2dccd"/><text x="22" y="{Y(v)+4}" text-anchor="end" class="ax">{v}</text>')
ln=lambda w:' '.join(f'{X(i+1):.1f},{Y(v):.1f}' for i,v in enumerate(w))
svg.append(f'<polyline points="{ln(W1)}" fill="none" stroke="#8b8f90" stroke-width="2" stroke-dasharray="5 4"/><polyline points="{ln(W2)}" fill="none" stroke="#2a78d6" stroke-width="2.5"/>')
for i in range(1,28):
    a,b=W1[i-1],W2[i-1];svg.append(f'<circle cx="{X(i):.1f}" cy="{Y(a):.1f}" r="3.5" fill="#8b8f90" stroke="#fff"/><circle cx="{X(i):.1f}" cy="{Y(b):.1f}" r="5" fill="#2a78d6" stroke="#fff" stroke-width="2"/>')
    L=W2[i-2] if i>1 else b;R=W2[i] if i<27 else b
    if b>=L and b>=R:dx,dy,an=(0,-11,'middle') if not(a>b and a-b<6) else (12,4,'start')
    elif b<=L and b<=R:dx,dy,an=0,21,'middle'
    elif L>b:dx,dy,an=9,-6,'start'
    else:dx,dy,an=-9,-6,'end'
    svg.append(f'<text x="{X(i)+dx:.1f}" y="{Y(b)+dy:.1f}" text-anchor="{an}" class="v">{f(b)}</text>')
    svg.append(f'<text x="{X(i):.1f}" y="318" text-anchor="middle" class="n">{i}</text><text x="{X(i):.1f}" y="335" text-anchor="middle" class="ax">{CL[c2[i]["класс"]]}</text>')
    svg.append(f'<rect class="hit" x="{X(i)-18.75:.1f}" y="48" width="37.5" height="290" fill="transparent" data-t="{i}. {e(c2[i]["название"])} ({c2[i]["класс"].lower()}): было {f(a)}%, стало {f(b)}%"/>')
svg.append('<g class="ax"><line x1="30" x2="58" y1="24" y2="24" stroke="#2a78d6" stroke-width="2.5"/><circle cx="44" cy="24" r="5" fill="#2a78d6"/><text x="66" y="28">стало</text><line x1="126" x2="154" y1="24" y2="24" stroke="#8b8f90" stroke-width="2" stroke-dasharray="5 4"/><circle cx="140" cy="24" r="3.5" fill="#8b8f90"/><text x="162" y="28">было</text><text x="230" y="28">Побед из 100 партий</text><text x="30" y="360">Под номером места: Л лёгкий, Ср средний, Сл сложный. Чем выше точка, тем легче уровень.</text></g></svg>')
# таблица
A2=lambda i:a2.get(i);sc=lambda x:[x['ratings'][k] for k in EN]
rows='';cards=''
for i in range(1,28):
    x=c2[i];n=x['стало'];o=x['было'];s=[x['оценки'][k] for k in RU];so=[c1[i]['оценки'][k] for k in RU];z=sc(a2[i]) if i in a2 else None;zo=sc(a1[i])
    cell=lambda q:f'<td class="s{" d" if z and abs(s[q]-z[q])>=3 else ""}">{s[q]} / {z[q] if z else "нет"}</td>'
    au=n['автодоезд_машин']['ход']
    rows+=f"<tr><td class=\"num\">{i}</td><th><a href=\"#u{i}\">{x['название']}</a></th><td>{x['класс']}</td><td>{x['машин']} / {x['мелких_25_50']}</td><td>{x['ходов']}</td><td>{f(n['партия_сек'])}</td><td>{f(n['от_последнего_выбора_до_победы_сек'])}</td><td>{tr(n['победы'])}</td><td>{f(n['худшие_4_хода']['ход'])}, ходы с {n['худшие_4_с_хода']['ход']} по {n['худшие_4_с_хода']['ход']+3}</td><td>{f(n['поражения_к_ходу_14']['ход'])}</td><td>{f(n['стоянка_полна_за_10']['ход'])}</td><td>{au['медиана']} / {au['p90']}</td>"+''.join(cell(q) for q in range(6))+f"<td class=\"p\">{P2S.get(i,'не играли')}</td><td class=\"p\">{P1S.get(i,'не играли')}</td></tr>\n"
    def srow(t,v,w):return f'<tr><th>{t}</th>'+''.join(f'<td class="{"up" if b>a else "dn" if b<a else ""}"><span class="o">{a}</span> <b>{b}</b></td>' if w else f'<td>{a}</td>' for a,b in zip(v,w or v))+'</tr>'
    st_=f'<div class="tw"><table class="mini"><thead><tr><th>Оценка: серым было, жирным стало</th>'+''.join(f'<th>{h}</th>' for h in HD)+f'</tr></thead><tbody>{srow("Claude",so,s)}{srow("Astra" if z else "Astra, только было",zo,z)}</tbody></table></div>'
    P=[('Победы по цвету / на один ход / средний, %',tr(o['победы']),tr(n['победы'])),('Худшие 4 хода подряд, % поражений',f(o['худшие_4_хода']['ход']),f(n['худшие_4_хода']['ход'])),('Проиграли к 14-му ходу, %',f(o['поражения_к_ходу_14']['ход']),f(n['поражения_к_ходу_14']['ход'])),('Проиграли в последних шести ходах, %',f(o['поражения_в_последних_6']['ход']),f(n['поражения_в_последних_6']['ход'])),('Стоянка полна в первые десять ходов, %',f(o['стоянка_полна_за_10']['ход']),f(n['стоянка_полна_за_10']['ход'])),('Ходы без полной выгрузки, %',f(o['без_полной_выгрузки']),f(n['без_полной_выгрузки'])),('Впереди ни одной подходящей машины, раз за партию',f1(o['ни_одной_машине_некуда_раз_за_партию']),f1(n['ни_одной_машине_некуда_раз_за_партию'])),('Решений, которые меняют исход, за партию',f(o['настоящих_решений_за_партию']),f(n['настоящих_решений_за_партию'])),('Едут сами в конце, машин',o['автодоезд_машин']['ход']['медиана'],n['автодоезд_машин']['ход']['медиана']),('Длина партии, секунд',f(o['партия_сек']),f(n['партия_сек'])),('От последнего выбора до победы, секунд',f(o['от_последнего_выбора_до_победы_сек']),f(n['от_последнего_выбора_до_победы_сек'])),('То же по замеру Astra, секунд',f(a2[i]['oldTime']['tail']),f(a2[i]['autoMedians']['tail']))]
    nt='<table class="mini"><thead><tr><th>Числа</th><th>Было</th><th>Стало</th></tr></thead><tbody>'+''.join(f'<tr><th>{q}</th><td>{a}</td><td><b>{b}</b></td></tr>' for q,a,b in P)+'</tbody></table>'
    y=a2.get(i,{});ar=y.get('review','')
    at=f"{E(ar)}</p><p><b>Просьба Astra выполнена:</b> {y['fixStatus'].lower()}."
    pics=''.join(fig(*q) for q in SH.get(i,[]))
    play=[p for p in(f'вторая проба: {P2S[i]}' if i in P2S else '',f'первая проба: {P1S[i]}' if i in P1S else '') if p]
    h={26:'На новой очереди оба прошли уровень руками с первой попытки, без помощи.',20:'На новой очереди Claude проиграл на 15-м ходу, вторую попытку выиграл без помощи. Astra его не проверяла.',12:'На новой очереди проиграли оба, по одной попытке: Claude на 22-м ходу, Astra на 29-м.',16:'На новой очереди Claude проиграл на 30-м ходу, у Astra победа без помощи. У каждого одна попытка.',24:'На новой очереди у Astra поражение на 21-м ходу, одна попытка. Claude не играл.'}.get(i,'')
    cards+=f'''<section class="card" id="u{i}"><h3>{i}. {x['название']} <span class="cl {CC[x['класс']]}">{x['класс']}</span></h3>{st_}
<div class="two"><div><h4>Было</h4><p><b>Claude.</b> {E(x_['ощущение'] if (x_:=c1[i]) else '')} <i>Просил:</i> {E(c1[i]['править'])}</p><p><b>Astra.</b> {E(a1[i]['review'])}</p>{nt}</div>
<div><h4>Стало</h4><p><b>Claude.</b> {E(x['ощущение'])}</p><p><b>Лучше.</b> {E(x['лучше'])}</p><p><b>Хуже.</b> {E(x['хуже'])}</p><p><b>Просьба выполнена:</b> {E(x['править_выполнено']).rstrip('.')}.</p><p><b>Astra.</b> {at}</p><h4>Что осталось</h4><p>{E(x['осталось'])}</p><p>{('Живые пробы на старых очередях, лёгкость и интерес: '+'; '.join(play)+'.') if play else 'В живых пробах уровень не играли.'} {h}</p></div></div>
{f'<div class="shots">{pics}</div>' if pics else '<p class="q">Снимков нет: этот уровень руками никто не играл.</p>'}</section>'''
T=open('text.html').read()
import parts
ol=lambda l,t='ol':f'<{t}>'+''.join(f'<li>{fix(x)}</li>' for x in l)+f'</{t}>'
T=T.replace('{{SUM}}',ol(parts.SUM)).replace('{{DIFF}}',parts.DIFF).replace('{{TODO}}',ol(parts.TODO)).replace('{{NOT}}',ol(parts.NOT,'ul')).replace('{{NAV}}',''.join(f'<a href="#u{i}">{i}</a>' for i in range(1,28)))
page=T.replace('{{SVG}}',''.join(svg)).replace('{{ROWS}}',rows).replace('{{CARDS}}',cards)
open('index.html','w').write(page)
vis=html.unescape(re.sub(r'<style.*?</style>|<script.*?</script>|<[^>]+>',' ',page,flags=re.S))
print('КБ',len(page)//1024,'тире/стрелки',[(m[0],vis[max(0,m.start()-40):m.start()+30]) for m in re.finditer(r'[—–→←↑↓⇒>]',vis)][:20],'многоточия',[vis[max(0,m.start()-30):m.start()+20] for m in re.finditer('…',vis)][:20],'внешних',len(re.findall(r'src="(?!data:)',page)),'astra2',len(a2),'скобки',vis.count('{{'))

import parts,json,re,io,base64,html,os
from PIL import Image
from shots import SH,P1S,P2S
C='/tmp/ib/r26/final/critic/';e=html.escape
J=lambda f:{x['место']:x for x in json.load(open(C+f))['уровни']}
c1=J('claude.json');c2=J('claude-2.json');c4=J('claude-5.json')
def ast(f):return {int(x['k']):x for x in json.load(open(C+f))}
a1=ast('astra.json');a2=ast('astra-2.json');a3=ast('astra-3.json')
CHG=[i for i in c4 if c4[i]['менялся_после_второго_круга']];LATE=[i for i in c4 if c4[i]['менялся_после_astra']];FIN=[i for i in c4 if c4[i]['менялся_в_финале']]
EN=['ease','interest','fairness','start','end','label'];RU=['легкость','интерес','честность','начало','конец','подпись'];HD=['Лёгкость','Интерес','Честность','Начало','Конец','Подпись верна']
def ty(t):
    t=re.sub(r'(\d+(?:,\d+)?)[–—-](\d+(?:,\d+)?)%',r'от \1 до \2%',t)
    t=re.sub(r'(\d+)[–—](\d+)-(\w+)',r'с \1 по \2-\3',t)
    t=re.sub(r'(\d+(?:,\d+)?)[–—](\d+(?:,\d+)?)',r'\1…\2',t)
    t=re.sub(r'\s+[—–]\s+',', ',t).replace('—',', ').replace('–',' ')
    t=t.replace('по от ','от ')
    return re.sub(r'\s*(→|⇒|->)\s*',', стало ',t)
SP=[('Цена — ','Цена: '),('на 30–31-м появилась','на ходах 30 и 31 появилась'),('на 10–13-м','на ходах с 10 по 13'),('на 12–18-й','на ходы с 12 по 18'),('на 8–10-м','на местах с 8 по 10'),('на 7–10-м почти','на ходах с 7 по 10 почти'),('стена 31–34 убрана','стена на ходах с 31 по 34 убрана'),
 ('на 31–32-м гибнут','на ходах 31 и 32 гибнут'),('за 19–20-й','за ходы 19 и 20'),('за 25–26-й','за ходы 25 и 26'),('на 29–30-м','на ходах 29 и 30'),('перед 29–31-м','перед ходами с 29 по 31'),('на 12–18-м','на ходах с 12 по 18'),('п.п.','пункта'),('теряется 8–11% дошедших','теряется от 8 до 11% дошедших')]
def fix(t):
    for a,b in SP:t=t.replace(a,b)
    return ty(re.sub(r'(\d+)[–—](\d+)(?!\d|%|-\w)',r'с \1 по \2',t))
E=lambda t:e(fix(str(t)),quote=False)
f=lambda v:'нет' if v is None else str(int(v+.5));f1=lambda v:f'{v:.1f}'.replace('.',',')
def img(p,w):
    i=Image.open(p).convert('RGB')
    if i.width>w:i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS)
    b=io.BytesIO();i.save(b,'JPEG',quality=76);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
for k,v in json.load(open('astra2_shots.json')).items():SH.setdefault(int(k),[]).extend(tuple(x) for x in v)
TAG={'раньше':'До последней правки','проба1':'Первая проба, ещё старше','было':'В начале','стало':'Второй круг','после':'Сейчас','сейчас':'Сейчас'};ORD={'раньше':.5,'проба1':3,'было':2,'стало':1}
def fig(t,p,c):
    k={'стало':'mid','после':'now','сейчас':'now'}.get(t,'old')
    return f'<figure class="{k}"><img loading="lazy" src="{img(p,400)}" alt="{e(c)}"><figcaption><b>{TAG[t]}.</b> {E(c)}</figcaption></figure>'
tr=lambda d:' / '.join(f(d[a]) for a in('цвет','ход','средний'))
CL={'Лёгкий':'Л','Средний':'Ср','Сложный':'Сл'};CC={'Лёгкий':'e','Средний':'m','Сложный':'h'};CLS={i:c4[i]['класс'] for i in c4}
BG={"Лёгкий":"#eaf3e6","Средний":"#fcfaf5","Сложный":"#f8e9e2"};GR='#8b8f90';BL='#2a78d6';OR='#eb6834';RD='#b3261e'
X=lambda i:46+(i-1)*37.5;Y=lambda v:300-(v-30)*4.2
# кривая
W1=[c2[i]['было']['победы']['ход'] for i in range(1,28)];WM=[c2[i]['стало']['победы']['ход'] for i in range(1,28)];W2=[c4[i]['после']['победы']['ход'] for i in range(1,28)]
svg=['<svg viewBox="0 0 1060 372" role="img" aria-label="Победы игрока, который считает на один ход, по 27 местам. В начале, во втором круге и сейчас">']
for i in range(1,28):svg.append(f'<rect x="{X(i)-18.75:.1f}" y="48" width="37.5" height="252" fill="{BG[CLS[i]]}"/>')
for v in range(30,91,10):svg.append(f'<line x1="27" x2="1040" y1="{Y(v)}" y2="{Y(v)}" stroke="#e2dccd"/><text x="22" y="{Y(v)+4}" text-anchor="end" class="ax">{v}</text>')
ln=lambda w:' '.join(f'{X(i+1):.1f},{Y(v):.1f}' for i,v in enumerate(w))
svg.append(f'<polyline points="{ln(W1)}" fill="none" stroke="{GR}" stroke-width="2" stroke-dasharray="5 4"/>')
BIG=[i for i in CHG if abs(WM[i-1]-W2[i-1])>=4]
for i in BIG:svg.append(f'<line x1="{X(i):.1f}" x2="{X(i):.1f}" y1="{Y(WM[i-1]):.1f}" y2="{Y(W2[i-1]):.1f}" stroke="{OR}" stroke-width="2"/>')
svg.append(f'<polyline points="{ln(W2)}" fill="none" stroke="{BL}" stroke-width="2.5"/>')
for i in range(1,28):
    a,b=W1[i-1],W2[i-1];svg.append(f'<circle cx="{X(i):.1f}" cy="{Y(a):.1f}" r="3.5" fill="{GR}" stroke="#fff"/>')
    if i in BIG:svg.append(f'<circle cx="{X(i):.1f}" cy="{Y(WM[i-1]):.1f}" r="5" fill="#fff" stroke="{OR}" stroke-width="2.5"/>')
    svg.append(f'<circle cx="{X(i):.1f}" cy="{Y(b):.1f}" r="5" fill="{BL}" stroke="#fff" stroke-width="2"/>')
    L=W2[i-2] if i>1 else b;R=W2[i] if i<27 else b
    if b>=L and b>=R:dx,dy,an=(0,-11,'middle') if not(a>b and a-b<6) else (12,4,'start')
    elif b<=L and b<=R:dx,dy,an=0,21,'middle'
    elif L>b:dx,dy,an=9,-6,'start'
    else:dx,dy,an=-9,-6,'end'
    svg.append(f'<text x="{X(i)+dx:.1f}" y="{Y(b)+dy:.1f}" text-anchor="{an}" class="v">{f(b)}</text><text x="{X(i):.1f}" y="318" text-anchor="middle" class="n">{i}</text><text x="{X(i):.1f}" y="335" text-anchor="middle" class="ax">{CL[CLS[i]]}</text>')
    svg.append(f'<rect class="hit" x="{X(i)-18.75:.1f}" y="48" width="37.5" height="290" fill="transparent" data-t="{i}. {e(c4[i]["название"])} ({CLS[i].lower()}): в начале {f(a)}%, второй круг {f(WM[i-1])}%'+(f', сейчас {f(b)}%' if i in CHG else ', с тех пор не менялся')+'"/>')
svg.append(f'<g class="ax"><line x1="30" x2="58" y1="24" y2="24" stroke="{BL}" stroke-width="2.5"/><circle cx="44" cy="24" r="5" fill="{BL}"/><text x="66" y="28">сейчас</text><circle cx="140" cy="24" r="5" fill="#fff" stroke="{OR}" stroke-width="2.5"/><text x="152" y="28">второй круг, где заметно изменилось</text><line x1="396" x2="424" y1="24" y2="24" stroke="{GR}" stroke-width="2" stroke-dasharray="5 4"/><circle cx="410" cy="24" r="3.5" fill="{GR}"/><text x="432" y="28">в начале</text><text x="510" y="28">Побед из 100 партий, игрок на один ход</text><text x="30" y="360">Под номером места: Л лёгкий, Ср средний, Сл сложный. Чем выше точка, тем легче уровень.</text></g></svg>')
# обрывы: столбик сейчас, кружок второй круг
def cliff(new,old,lim,limfor,ttl,tip,ymax):
    H=200;YC=lambda v:240-v*H/ymax
    s=[f'<svg viewBox="0 0 1060 312" role="img" aria-label="{ttl}">']
    for v in range(0,ymax+1,10):s.append(f'<line x1="27" x2="1040" y1="{YC(v)}" y2="{YC(v)}" stroke="#e2dccd"/><text x="22" y="{YC(v)+4}" text-anchor="end" class="ax">{v}</text>')
    for i in range(1,28):
        a,b=old(i),new(i);x=X(i);sh=abs(a-b)>=1.5
        fl=BL if limfor(i) else '#9bb7d9'
        s.append(f'<path d="M{x-9:.1f} {YC(0)}V{YC(b)+4:.1f}q0 -4 4 -4h10q4 0 4 4V{YC(0)}z" fill="{fl}"/>')
        if limfor(i):s.append(f'<line x1="{x-18.75:.1f}" x2="{x+18.75:.1f}" y1="{YC(lim)}" y2="{YC(lim)}" stroke="{RD}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        if sh:s.append((f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{YC(a)+5:.1f}" y2="{YC(b)-1:.1f}" stroke="{OR}" stroke-width="2"/>' if a-b>1.5 else '')+f'<circle cx="{x:.1f}" cy="{YC(a):.1f}" r="4.5" fill="#fff" stroke="{OR}" stroke-width="2.5"/>'+(f'<text x="{x:.1f}" y="{YC(a)-9:.1f}" text-anchor="middle" class="v">{f(a)}</text>' if a>b else ''))
        s.append(f'<text x="{x:.1f}" y="{YC(0)-6}" text-anchor="middle" class="w">{f(b)}</text><text x="{x:.1f}" y="258" text-anchor="middle" class="n">{i}</text><text x="{x:.1f}" y="275" text-anchor="middle" class="ax">{CL[CLS[i]]}</text><rect class="hit" x="{x-18.75:.1f}" y="30" width="37.5" height="250" fill="transparent" data-t="{tip(i,a,b)}"/>')
    return s
o1=lambda i,k,m:c4[i][k][m]
sv2=cliff(lambda i:o1(i,'обрыв','ход')['два_подряд'],lambda i:o1(i,'обрыв_второй_круг','ход')['два_подряд'],20,lambda i:True,'Два самых тяжёлых хода подряд, игрок на один ход',lambda i,a,b:f"{i}. {e(c4[i]['название'])}: сейчас ходы {o1(i,'обрыв','ход')['два_подряд_с']} и {o1(i,'обрыв','ход')['два_подряд_с']+1} забирают {f1(b)}% дошедших, во втором круге худшая пара забирала {f1(a)}%",40)
sv2.append(f'<g class="ax"><rect x="30" y="8" width="14" height="14" rx="3" fill="{BL}"/><text x="50" y="20">сейчас</text><circle cx="116" cy="15" r="5" fill="#fff" stroke="{OR}" stroke-width="2.5"/><text x="128" y="20">второй круг</text><line x1="222" x2="246" y1="15" y2="15" stroke="{RD}" stroke-width="1.5" stroke-dasharray="6 4"/><text x="252" y="20">предел 20</text><text x="350" y="20">Сколько из 100 дошедших забирают два самых тяжёлых соседних хода, игрок на один ход</text><text x="30" y="300">Чем ниже столбик, тем ровнее уровень.</text></g></svg>')
sv3=cliff(lambda i:o1(i,'обрыв','цвет')['процент'],lambda i:o1(i,'обрыв_второй_круг','цвет')['процент'],20,lambda i:CLS[i]!='Сложный','Самый тяжёлый ход, игрок по цвету',lambda i,a,b:f"{i}. {e(c4[i]['название'])}: сейчас ход {o1(i,'обрыв','цвет')['ход']} забирает {f1(b)}% дошедших, во втором круге худший ход забирал {f1(a)}%",40)
sv3.append(f'<g class="ax"><rect x="30" y="8" width="14" height="14" rx="3" fill="{BL}"/><text x="50" y="20">лёгкие и средние</text><rect x="176" y="8" width="14" height="14" rx="3" fill="#9bb7d9"/><text x="196" y="20">сложные, предела нет</text><circle cx="350" cy="15" r="5" fill="#fff" stroke="{OR}" stroke-width="2.5"/><text x="362" y="20">второй круг</text><line x1="456" x2="480" y1="15" y2="15" stroke="{RD}" stroke-width="1.5" stroke-dasharray="6 4"/><text x="486" y="20">предел 20</text><text x="580" y="20">То же про один самый тяжёлый ход, игрок «по цвету»</text><text x="30" y="300">«По цвету» значит: берёт любую машину, чей цвет сейчас нужен, и не считает дальше.</text></g></svg>')
ps=lambda v:' и '.join(f1(t) for t in v)
def pt(y):
    z=y.get('конец_по_замеру_напарника');return f"<br><span class=\"q sm\">замер напарника {' / '.join(f1(t) for t in z['стало'])}</span>" if z else ''
def pend(y):
    z=y.get('конец_по_замеру_напарника');n=y['после']['от_последнего_выбора_до_победы_сек']
    return f"<p><b>Конец партии.</b> Последняя правка сокращала именно его. По замеру напарника от последнего выбора до победы теперь {ps(z['стало'])} секунды на двух экранах, до правки было {ps(z['было'])}. Там касания идут почти без пауз. При спокойной игре, по замеру Claude, секунд: сейчас {f(n)}, до правки {f(y['мой_хвост_до_правки'])}.</p>" if z else ''
# таблица и карточки
rows='';cards=''
for i in range(1,28):
    y=c4[i];n=y['после'];g=y['обрыв']['ход'];gc=y['обрыв']['цвет'];late=i in LATE;ch=i in CHG
    s=[y['оценки'][k] for k in RU];z=[a3[i]['ratings'][k] for k in EN];sm=[c2[i]['оценки'][k] for k in RU];zm=[a2[i]['ratings'][k] for k in EN];st='*' if late else ''
    au=n['автодоезд_машин']['ход']
    pair=lambda d:f"{f(d['два_подряд'])}, ходы {d['два_подряд_с']} и {d['два_подряд_с']+1}"
    cell=lambda q:f'<td class="s{" d" if abs(s[q]-z[q])>=3 else ""}">{s[q]} / {z[q]}{st}</td>'
    rows+=f"<tr><th><span class=\"num\">{i}</span> <a href=\"#u{i}\">{y['название']}</a></th><td>{y['класс']}</td><td>{y['машин']} / {y['мелких_25_50']}</td><td>{f(n['партия_сек'])}</td><td>{f(n['от_последнего_выбора_до_победы_сек'])}{pt(y)}</td><td>{tr(n['победы'])}</td><td>{f1(g['процент'])}, ход {g['ход']}</td><td>{pair(g)}</td><td>{f1(gc['процент'])}, ход {gc['ход']}</td><td>{pair(gc)}</td><td>{f(g['двух_отмен_хватает'])}</td><td>{f(n['поражения_к_ходу_14']['ход'])}</td><td>{f(n['стоянка_полна_за_10']['ход'])}</td><td>{au['медиана']} / {au['p90']}</td>"+''.join(cell(q) for q in range(6))+f"<td class=\"p\">{parts.HAND.get(i,'не играли')}</td><td class=\"p\">{P2S.get(i,'не играли')}</td><td class=\"p\">{P1S.get(i,'не играли')}</td></tr>\n"
    def srow(t,v,w):return f'<tr><th>{t}</th>'+''.join(f'<td class="{"up" if b>a else "dn" if b<a else ""}"><span class="o">{a}</span> <b>{b}</b></td>' for a,b in zip(v,w))+'</tr>'
    st_=f'<div class="tw"><table class="mini"><thead><tr><th>Серым второй круг, жирным сейчас</th>'+''.join(f'<th>{h}</th>' for h in HD)+f'</tr></thead><tbody>{srow("Claude",sm,s)}{srow("Astra, до последней правки" if late else "Astra",zm,z)}</tbody></table></div>'
    def col(d,b,t,hz):
        o=b['ход'];oc=b['цвет'];return [tr(d['победы']),f"{f1(o['процент'])} (ход {o['ход']})",f"{f(o['два_подряд'])} (ходы {o['два_подряд_с']} и {o['два_подряд_с']+1})",f"{f1(oc['процент'])} (ход {oc['ход']})",f"{f(oc['два_подряд'])} (ходы {oc['два_подряд_с']} и {oc['два_подряд_с']+1})",f(o['двух_отмен_хватает']) if 'двух_отмен_хватает' in o else 'не считали',f(d['поражения_к_ходу_14']['ход']),f(d['поражения_в_последних_6']['ход']),f(d['стоянка_полна_за_10']['ход']),f(d['без_полной_выгрузки']),f(d['настоящих_решений_за_партию']),d['автодоезд_машин']['ход']['медиана'],f(d['партия_сек']),f(d['от_последнего_выбора_до_победы_сек']),t]
    NM=['Победы по цвету / на один ход / средний, %','Самый тяжёлый ход, % дошедших','Два тяжёлых хода подряд, % дошедших','Самый тяжёлый ход, игрок «по цвету»','Два хода подряд, игрок «по цвету»','Двух отмен хватает, % поражений','Проиграли к 14-му ходу, %','Проиграли в последних шести ходах, %','Стоянка полна в первые десять ходов, %','Ходы без полной выгрузки, %','Решений, которые меняют исход, за партию','Едут сами в конце, машин','Длина партии, секунд','От последнего выбора до победы, секунд','То же по замеру Astra, секунд']
    K0=col(c2[i]['было'],y['обрыв_в_начале'],f(a2[i]['oldTime']['tail']),0);K1=col(c2[i]['стало'],y['обрыв_второй_круг'],f(a2[i]['autoMedians']['tail']),0);K2=col(n,y['обрыв'],'не меряли' if late else f(a3[i]['autoMedians']['tail']),0)
    nt='<table class="mini"><thead><tr><th>Числа</th><th>В начале</th>'+('<th>Второй круг</th>' if ch else '')+'<th>Сейчас</th></tr></thead><tbody>'+''.join(f'<tr><th>{q}</th><td>{K0[j]}</td>'+(f'<td>{K1[j]}</td>' if ch else '')+f'<td><b>{K2[j]}</b></td></tr>' for j,q in enumerate(NM))+'</tbody></table>'
    now=f"<p><b>Claude.</b> {E(y['ощущение'])}</p>"+(f"<p><b>Обрыв</b> {E(y['обрыв_словами'])}.</p>" if ch else '')+f"<p><b>Лучше.</b> {E(y['лучше'])}</p><p><b>Хуже.</b> {E(y['хуже'])}</p><p><b>Осталось.</b> {E(y['осталось'])}</p>"+pend(y)
    now+=f"<p><b>Astra{', по очереди до последней правки' if late else ''}.</b> {E(a3[i]['review'])}</p><p><b>Руками.</b> {parts.H4.get(i,'На нынешней очереди никто не играл, уровень только посчитан.')}</p>"
    x=c2[i];K=y['класс'];kl=f"{K}, раньше {x['класс'].lower()}" if K!=x['класс'] else K
    when='очередь менялась после второго круга' if ch else 'со второго круга не менялся'
    pr=[p for p in(f'вторая проба: {P2S[i]}' if i in P2S else '',f'первая проба: {P1S[i]}' if i in P1S else '') if p]
    hist=f"<details><summary>Как было раньше</summary><div class=\"two\"><div><h4>В начале</h4><p><b>Claude.</b> {E(c1[i]['ощущение'])} <i>Просил:</i> {E(c1[i]['править'])}</p><p><b>Astra.</b> {E(a1[i]['review'])}</p><p>{('Живые пробы на старых очередях, лёгкость и интерес: '+'; '.join(pr)+'.') if pr else 'В живых пробах уровень не играли.'}</p></div><div><h4>Второй круг</h4>"+(f"<p><b>Claude.</b> {E(x['ощущение'])}</p><p><b>Лучше.</b> {E(x['лучше'])}</p><p><b>Хуже.</b> {E(x['хуже'])}</p>" if ch else '<p><b>Claude.</b> Отзыв выше написан во втором круге и остаётся в силе.</p>')+f"<p><b>Astra.</b> {E(a2[i]['review'])}</p><p>{parts.H2.get(i,'')}</p></div></div></details>"
    pics=''.join(fig(*q) for q in sorted(SH.get(i,[]),key=lambda q:ORD.get(q[0],0)))
    cards+=f'''<section class="card" id="u{i}"><h3>{i}. {y['название']} <span class="cl {CC[K]}">{kl}</span> <span class="q sm">{when}</span></h3>{st_}<div class="fin"><h4>Сейчас</h4>{now}</div><div class="tw">{nt}</div>
{f'<div class="shots">{pics}</div>' if pics else '<p class="q">Снимков нет: этот уровень руками никто не играл.</p>'}{hist}</section>'''
T=open('text.html').read()
ol=lambda l,t='ol':f'<{t}>'+''.join(f'<li>{x}</li>' for x in l)+f'</{t}>'
for a,b in(('SUM',ol(parts.SUM)),('DIFF',parts.DIFF),('CLOSED',ol(parts.CLOSED,'ul')),('OPEN',ol(parts.OPEN)),('NOT',ol(parts.NOT,'ul')),('BUILD',parts.BUILD),('NAV',''.join(f'<a href="#u{i}">{i}</a>' for i in range(1,28))),('SVG',''.join(svg)),('SVG2',''.join(sv2)),('SVG3',''.join(sv3)),('ROWS',rows),('CARDS',cards)):T=T.replace('{{'+a+'}}',b)
open('index.html','w').write(T)
vis=html.unescape(re.sub(r'<style.*?</style>|<script.*?</script>|<[^>]+>',' ',T,flags=re.S))
print('КБ',len(T)//1024,'тире/стрелки',[(m[0],vis[max(0,m.start()-40):m.start()+30]) for m in re.finditer(r'[—–→←↑↓⇒>]',vis)][:20],'многоточия',[vis[max(0,m.start()-30):m.start()+20] for m in re.finditer('…',vis)][:20],'внешних',len(re.findall(r'src="(?!data:)',T)),'скобки',vis.count('{{'),'ждём',vis.count('ждём'),'по от',vis.count('по от'),'None',vis.count('None'))
print([vis[max(0,m.start()-35):m.start()+25] for m in re.finditer(r'\d-\d',vis)][:10])

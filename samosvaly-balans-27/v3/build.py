import parts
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
c3={x['место']:x for x in json.load(open(C+'claude-3.json'))['уровни']};CHG=[i for i in c3 if c3[i]['менялся']]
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
f=lambda v:'ждём' if v is None else str(int(v+.5));f1=lambda v:f'{v:.1f}'.replace('.',',')
def img(p,w):
    i=Image.open(p).convert('RGB')
    if i.width>w:i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS)
    b=io.BytesIO();i.save(b,'JPEG',quality=78);return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
TAG={'проба1':'первая проба, ещё старше','было':'в начале','стало':'второй круг','после':'после доводки'}
extra=json.load(open('astra2_shots.json')) if os.path.exists('astra2_shots.json') else {}
for k,v in extra.items():SH.setdefault(int(k),[]).extend(tuple(x) for x in v)
def fig(t,p,c):
    return f'<figure class="{ {"стало":"mid","после":"now"}.get(t,"old") }"><img loading="lazy" src="{img(p,420)}" alt="{e(c)}"><figcaption><b>{TAG[t]}.</b> {E(c)}</figcaption></figure>'
tr=lambda d:' / '.join(f(d[a]) for a in('цвет','ход','средний'))
# кривая
X=lambda i:46+(i-1)*37.5;Y=lambda v:300-(v-30)*4.2
LAB={}
CL={'Лёгкий':'Л','Средний':'Ср','Сложный':'Сл'};CC={'Лёгкий':'e','Средний':'m','Сложный':'h'}
CLS={i:c3[i]['класс'] for i in c3}
W1=[c2[i]['было']['победы']['ход'] for i in range(1,28)];WM=[c2[i]['стало']['победы']['ход'] for i in range(1,28)];W2=[c3[i]['после']['победы']['ход'] for i in range(1,28)]
BG={"Лёгкий":"#eaf3e6","Средний":"#fcfaf5","Сложный":"#f8e9e2"}
svg=[f'<svg viewBox="0 0 1060 372" role="img" aria-label="Победы игрока, который считает на один ход, по 27 местам. В начале, во втором круге и сейчас">']
for i in range(1,28):svg.append(f'<rect x="{X(i)-18.75:.1f}" y="48" width="37.5" height="252" fill="{BG[CLS[i]]}"/>')
for v in range(30,91,10):svg.append(f'<line x1="27" x2="1040" y1="{Y(v)}" y2="{Y(v)}" stroke="#e2dccd"/><text x="22" y="{Y(v)+4}" text-anchor="end" class="ax">{v}</text>')
ln=lambda w:' '.join(f'{X(i+1):.1f},{Y(v):.1f}' for i,v in enumerate(w))
svg.append(f'<polyline points="{ln(W1)}" fill="none" stroke="#8b8f90" stroke-width="2" stroke-dasharray="5 4"/>')
for i in CHG:svg.append(f'<line x1="{X(i):.1f}" x2="{X(i):.1f}" y1="{Y(WM[i-1]):.1f}" y2="{Y(W2[i-1]):.1f}" stroke="#eb6834" stroke-width="2"/>')
svg.append(f'<polyline points="{ln(W2)}" fill="none" stroke="#2a78d6" stroke-width="2.5"/>')
for i in range(1,28):
    a,b=W1[i-1],W2[i-1];svg.append(f'<circle cx="{X(i):.1f}" cy="{Y(a):.1f}" r="3.5" fill="#8b8f90" stroke="#fff"/>')
    if i in CHG:svg.append(f'<circle cx="{X(i):.1f}" cy="{Y(WM[i-1]):.1f}" r="5" fill="#fff" stroke="#eb6834" stroke-width="2.5"/>')
    svg.append(f'<circle cx="{X(i):.1f}" cy="{Y(b):.1f}" r="5" fill="#2a78d6" stroke="#fff" stroke-width="2"/>')
    L=W2[i-2] if i>1 else b;R=W2[i] if i<27 else b
    if b>=L and b>=R:dx,dy,an=(0,-11,'middle') if not(a>b and a-b<6) else (12,4,'start')
    elif b<=L and b<=R:dx,dy,an=0,21,'middle'
    elif L>b:dx,dy,an=9,-6,'start'
    else:dx,dy,an=-9,-6,'end'
    dx,dy,an=LAB.get(i,(dx,dy,an))
    svg.append(f'<text x="{X(i)+dx:.1f}" y="{Y(b)+dy:.1f}" text-anchor="{an}" class="v">{f(b)}</text>')
    svg.append(f'<text x="{X(i):.1f}" y="318" text-anchor="middle" class="n">{i}</text><text x="{X(i):.1f}" y="335" text-anchor="middle" class="ax">{CL[CLS[i]]}</text>')
    svg.append(f'<rect class="hit" x="{X(i)-18.75:.1f}" y="48" width="37.5" height="290" fill="transparent" data-t="{i}. {e(c2[i]["название"])} ({CLS[i].lower()}): в начале {f(a)}%, второй круг {f(WM[i-1])}%'+(f', сейчас {f(b)}%' if i in CHG else ', с тех пор не менялся')+'"/>')
svg.append('<g class="ax"><line x1="30" x2="58" y1="24" y2="24" stroke="#2a78d6" stroke-width="2.5"/><circle cx="44" cy="24" r="5" fill="#2a78d6"/><text x="66" y="28">сейчас</text><circle cx="140" cy="24" r="5" fill="#fff" stroke="#eb6834" stroke-width="2.5"/><text x="152" y="28">второй круг, 12 изменённых уровней</text><line x1="386" x2="414" y1="24" y2="24" stroke="#8b8f90" stroke-width="2" stroke-dasharray="5 4"/><circle cx="400" cy="24" r="3.5" fill="#8b8f90"/><text x="422" y="28">в начале</text><text x="500" y="28">Побед из 100 партий, игрок на один ход</text><text x="30" y="360">Под номером места: Л лёгкий, Ср средний, Сл сложный. Чем выше точка, тем легче уровень.</text></g></svg>')
# обрывы
YC=lambda v:240-v*6.2
B1=[c3[i]['обрыв_второй_круг']['ход']['процент'] for i in range(1,28)];B2=[c3[i]['обрыв']['ход']['процент'] for i in range(1,28)]
sv2=['<svg viewBox="0 0 1060 312" role="img" aria-label="Самый тяжёлый ход каждого уровня: сколько дошедших до него партий он забирает">']
for v in(0,10,20,30):sv2.append(f'<line x1="27" x2="1040" y1="{YC(v)}" y2="{YC(v)}" stroke="#e2dccd"/><text x="22" y="{YC(v)+4}" text-anchor="end" class="ax">{v}</text>')
sv2.append(f'<line x1="27" x2="1040" y1="{YC(15)}" y2="{YC(15)}" stroke="#b3261e" stroke-width="1.5" stroke-dasharray="6 4"/><text x="30" y="{YC(15)-6}" class="ax">предел 15</text>')
for i in range(1,28):
    a,b=B1[i-1],B2[i-1];x=X(i)
    sv2.append(f'<path d="M{x-9:.1f} {YC(0)}V{YC(b)+4:.1f}q0 -4 4 -4h10q4 0 4 4V{YC(0)}z" fill="#2a78d6"/>')
    if i in CHG:sv2.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{YC(a)+5:.1f}" y2="{min(YC(b)-1,YC(a)+99):.1f}" stroke="#eb6834" stroke-width="2"/><circle cx="{x:.1f}" cy="{YC(a):.1f}" r="5" fill="#fff" stroke="#eb6834" stroke-width="2.5"/><text x="{x:.1f}" y="{YC(a)-10:.1f}" text-anchor="middle" class="v">{f(a)}</text>')
    sv2.append(f'<text x="{x:.1f}" y="{YC(0)-6}" text-anchor="middle" class="w">{f(b)}</text><text x="{x:.1f}" y="258" text-anchor="middle" class="n">{i}</text><text x="{x:.1f}" y="275" text-anchor="middle" class="ax">{CL[CLS[i]]}</text>')
    sv2.append(f'<rect class="hit" x="{x-18.75:.1f}" y="30" width="37.5" height="250" fill="transparent" data-t="{i}. {e(c2[i]["название"])}: сейчас ход {c3[i]["обрыв"]["ход"]["ход"]} забирает {f1(b)}% дошедших'+(f', во втором круге ход {c3[i]["обрыв_второй_круг"]["ход"]["ход"]} забирал {f1(a)}%' if i in CHG else ', уровень не менялся')+'"/>')
sv2.append('<g class="ax"><rect x="30" y="8" width="14" height="14" rx="3" fill="#2a78d6"/><text x="50" y="20">сейчас</text><circle cx="116" cy="15" r="5" fill="#fff" stroke="#eb6834" stroke-width="2.5"/><text x="128" y="20">второй круг, 12 изменённых уровней</text><text x="370" y="20">Сколько из 100 дошедших партий забирает самый тяжёлый ход, игрок на один ход</text><text x="30" y="300">Чем ниже столбик, тем ровнее уровень.</text></g></svg>')
# таблица
A2=lambda i:a2.get(i);sc=lambda x:[x['ratings'][k] for k in EN]
rows='';cards=''
for i in range(1,28):
    x=c2[i];n=x['стало'];o=x['было'];s=[x['оценки'][k] for k in RU];so=[c1[i]['оценки'][k] for k in RU];z=sc(a2[i]) if i in a2 else None;zo=sc(a1[i])
    y3=c3[i];ch=i in CHG
    cell=lambda q:f'<td class="s{" d" if z and abs(s[q]-z[q])>=3 else ""}">{s[q]} / {z[q] if z else "нет"}</td>'
    def numc(n,mn,cl):
        au=n['автодоезд_машин']['ход'];o1=cl['ход']
        return f"<td>{x['машин']} / {mn}</td><td>{x['ходов']}</td><td>{f(n['партия_сек'])}</td><td>{f(n['от_последнего_выбора_до_победы_сек'])}</td><td>{tr(n['победы'])}</td><td>{f1(o1['процент'])}, ход {o1['ход']}</td><td>{f(o1['два_подряд'])}, ходы {o1['два_подряд_с']} и {o1['два_подряд_с']+1}</td><td>{f(o1['двух_отмен_хватает'])}</td><td>{f(n['худшие_4_хода']['ход'])}, ходы с {n['худшие_4_с_хода']['ход']} по {n['худшие_4_с_хода']['ход']+3}</td><td>{f(n['поражения_к_ходу_14']['ход'])}</td><td>{f(n['стоянка_полна_за_10']['ход'])}</td><td>{au['медиана']} / {au['p90']}</td>"
    pl=f'<td class="p"{" rowspan=2" if ch else ""}>{P2S.get(i,"не играли")}</td><td class="p"{" rowspan=2" if ch else ""}>{P1S.get(i,"не играли")}</td>'
    rs=' rowspan="2"' if ch else ''
    rows+=f"<tr class=\"{'q2' if ch else ''}\"><th{rs}><span class=\"num\">{i}</span> <a href=\"#u{i}\">{x['название']}</a></th><td class=\"p\">{'второй круг' if ch else 'второй круг, не менялся'}</td><td>{x['класс']}</td>{numc(x['стало'],x['мелких_25_50'],y3['обрыв_второй_круг'])}"+''.join(cell(q) for q in range(6))+pl+"</tr>\n"
    if ch:
        s3=[y3['оценки'][k] for k in RU]
        rows+=f"<tr class=\"q3\"><td><b>после доводки</b></td><td>{y3['класс']}</td>{numc(y3['после'],y3['мелких_25_50'],y3['обрыв'])}"+''.join(f'<td class="s {"up" if b_>a_ else "dn" if b_<a_ else ""}">{b_}</td>' for a_,b_ in zip(s,s3))+"</tr>\n"
    def srow(t,v,w):return f'<tr><th>{t}</th>'+''.join(f'<td class="{"up" if b>a else "dn" if b<a else ""}"><span class="o">{a}</span> <b>{b}</b></td>' if w else f'<td>{a}</td>' for a,b in zip(v,w or v))+'</tr>'
    r3=''
    if ch:r3=''.join(f'<td class="{"up" if b_>a_ else "dn" if b_<a_ else ""}"><b>{b_}</b></td>' for a_,b_ in zip(s,s3));r3='<tr class="q3"><th>Claude, после доводки</th>'+r3+'</tr>'
    st_=f'<div class="tw"><table class="mini"><thead><tr><th>Оценка: серым в начале, жирным второй круг</th>'+''.join(f'<th>{h}</th>' for h in HD)+f'</tr></thead><tbody>{srow("Claude",so,s)}{r3}{srow(("Astra, по прежней версии" if ch else "Astra") if z else "Astra, только было",zo,z)}</tbody></table></div>'
    P=[('Победы по цвету / на один ход / средний, %',tr(o['победы']),tr(n['победы'])),('Худшие 4 хода подряд, % поражений',f(o['худшие_4_хода']['ход']),f(n['худшие_4_хода']['ход'])),('Проиграли к 14-му ходу, %',f(o['поражения_к_ходу_14']['ход']),f(n['поражения_к_ходу_14']['ход'])),('Проиграли в последних шести ходах, %',f(o['поражения_в_последних_6']['ход']),f(n['поражения_в_последних_6']['ход'])),('Стоянка полна в первые десять ходов, %',f(o['стоянка_полна_за_10']['ход']),f(n['стоянка_полна_за_10']['ход'])),('Ходы без полной выгрузки, %',f(o['без_полной_выгрузки']),f(n['без_полной_выгрузки'])),('Впереди ни одной подходящей машины, раз за партию',f1(o['ни_одной_машине_некуда_раз_за_партию']),f1(n['ни_одной_машине_некуда_раз_за_партию'])),('Решений, которые меняют исход, за партию',f(o['настоящих_решений_за_партию']),f(n['настоящих_решений_за_партию'])),('Едут сами в конце, машин',o['автодоезд_машин']['ход']['медиана'],n['автодоезд_машин']['ход']['медиана']),('Длина партии, секунд',f(o['партия_сек']),f(n['партия_сек'])),('От последнего выбора до победы, секунд',f(o['от_последнего_выбора_до_победы_сек']),f(n['от_последнего_выбора_до_победы_сек'])),('То же по замеру Astra, секунд',f(a2[i]['oldTime']['tail']),f(a2[i]['autoMedians']['tail']))]
    if ch:
        n3=y3['после'];V3=[tr(n3['победы']),f(n3['худшие_4_хода']['ход']),f(n3['поражения_к_ходу_14']['ход']),f(n3['поражения_в_последних_6']['ход']),f(n3['стоянка_полна_за_10']['ход']),f(n3['без_полной_выгрузки']),f1(n3['ни_одной_машине_некуда_раз_за_партию']),f(n3['настоящих_решений_за_партию']),n3['автодоезд_машин']['ход']['медиана'],f(n3['партия_сек']),f(n3['от_последнего_выбора_до_победы_сек']),'не меряли']
    o0=y3['обрыв_в_начале']['ход'];o1=y3['обрыв_второй_круг']['ход'];o3=y3['обрыв']['ход']
    P=[('Самый тяжёлый ход, % дошедших',f"{f1(o0['процент'])} (ход {o0['ход']})",f"{f1(o1['процент'])} (ход {o1['ход']})"),('Два тяжёлых хода подряд, % дошедших',f(o0['два_подряд']),f(o1['два_подряд'])),('Двух отмен хватает, % поражений','не считали',f(o1['двух_отмен_хватает']))]+P
    if ch:V3=[f"{f1(o3['процент'])} (ход {o3['ход']})",f(o3['два_подряд']),f(o3['двух_отмен_хватает'])]+V3
    nt='<table class="mini"><thead><tr><th>Числа</th><th>В начале</th><th>Второй круг</th>'+('<th>После доводки</th>' if ch else '')+'</tr></thead><tbody>'+''.join(f'<tr><th>{q}</th><td>{a}</td><td>{b if ch else "<b>"+str(b)+"</b>"}</td>'+(f'<td><b>{V3[j_]}</b></td>' if ch else '')+'</tr>' for j_,(q,a,b) in enumerate(P))+'</tbody></table>'
    y=a2.get(i,{});ar=y.get('review','')
    at=f"{E(ar)}</p><p><b>Просьба Astra выполнена:</b> {y['fixStatus'].lower()}."
    pics=''.join(fig(*q) for q in SH.get(i,[]))
    play=[p for p in(f'вторая проба: {P2S[i]}' if i in P2S else '',f'первая проба: {P1S[i]}' if i in P1S else '') if p]
    h=parts.H2.get(i,'');h3=parts.H3.get(i,'')
    N3=''
    if ch:N3=f"""<div class="fin"><h4>После доводки</h4><p>{E(y3['ощущение'])}</p><p><b>Обрыв</b> {E(y3['обрыв_словами'])}.</p><p><b>Лучше.</b> {E(y3['лучше'])}</p><p><b>Хуже.</b> {E(y3['хуже'])}</p><p><b>Осталось.</b> {E(y3['осталось'])}</p>{'<p><b>Руками.</b> '+h3+'</p>' if h3 else ''}</div>"""
    K=y3['класс'];kl=f"{K}, раньше {x['класс'].lower()}" if K!=x['класс'] else K
    cards+=f'''<section class="card" id="u{i}"><h3>{i}. {x['название']} <span class="cl {CC[K]}">{kl}</span></h3>{st_}{N3}<div class="tw">{nt}</div>
<div class="two"><div><h4>В начале</h4><p><b>Claude.</b> {E(c1[i]['ощущение'])} <i>Просил:</i> {E(c1[i]['править'])}</p><p><b>Astra.</b> {E(a1[i]['review'])}</p></div>
<div><h4>Второй круг{', до доводки' if ch else ', с тех пор уровень не менялся'}</h4><p><b>Claude.</b> {E(x['ощущение'])}</p><p><b>Лучше.</b> {E(x['лучше'])}</p><p><b>Хуже.</b> {E(x['хуже'])}</p><p><b>Просьба выполнена:</b> {E(x['править_выполнено']).rstrip('.')}.</p><p><b>Astra{', по прежней версии' if ch else ''}.</b> {at}</p>{'' if ch else '<p><b>Осталось.</b> '+E(x['осталось'])+'</p>'}<p>{('Живые пробы на старых очередях, лёгкость и интерес: '+'; '.join(play)+'.') if play else 'В живых пробах уровень не играли.'} {h}</p></div></div>
{f'<div class="shots">{pics}</div>' if pics else '<p class="q">Снимков нет: этот уровень руками никто не играл.</p>'}</section>'''
T=open('text.html').read()
ol=lambda l,t='ol':f'<{t}>'+''.join(f'<li>{fix(x)}</li>' for x in l)+f'</{t}>'
T=T.replace('{{SUM}}',ol(parts.SUM)).replace('{{DIFF}}',parts.DIFF).replace('{{TODO}}',ol(parts.TODO)).replace('{{NOT}}',ol(parts.NOT,'ul')).replace('{{BUILD}}',parts.BUILD).replace('{{NAV}}',''.join(f'<a href="#u{i}">{i}</a>' for i in range(1,28)))
page=T.replace('{{SVG}}',''.join(svg)).replace('{{SVG2}}',''.join(sv2)).replace('{{ROWS}}',rows).replace('{{CARDS}}',cards)
open('index.html','w').write(page)
vis=html.unescape(re.sub(r'<style.*?</style>|<script.*?</script>|<[^>]+>',' ',page,flags=re.S))
print('КБ',len(page)//1024,'тире/стрелки',[(m[0],vis[max(0,m.start()-40):m.start()+30]) for m in re.finditer(r'[—–→←↑↓⇒>]',vis)][:20],'многоточия',[vis[max(0,m.start()-30):m.start()+20] for m in re.finditer('…',vis)][:20],'внешних',len(re.findall(r'src="(?!data:)',page)),'astra2',len(a2),'скобки',vis.count('{{'))

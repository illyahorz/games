'use strict';
// Группа A: общее для роликов, где зону выбирают вторым касанием.
// Подключать после shared.js.
focusZone=()=>{};            // штатную золотую цель не показываем, у роликов свой показ
const A=(()=>{
  let pick=null;             // {i, ids, at, id, chosenAt}
  const ink='#17344a',gold='#ffc93a';
  const since=t=>clock-t;
  const ramp=(t,ms=260)=>smooth(clamp(since(t)/ms));
  // Пружинка: 0, перелёт, 1.
  const spring=(t,ms=420)=>{const u=clamp(since(t)/ms);return u>=1?1:u<=0?0:1-Math.exp(-5*u)*Math.cos(u*8.2)*(1-u)};
  function reset(){pick=null}
  function box(id){
    const g=grid(),cells=game.zones[id].cells;
    let l=1e9,r=0,t=1e9,b=0;
    for(const p of cells){const x=p%game.w,y=Math.floor(p/game.w);l=Math.min(l,x);r=Math.max(r,x+1);t=Math.min(t,y);b=Math.max(b,y+1)}
    const x=g.x+l*g.cw,y=g.y+t*g.ch,w=(r-l)*g.cw,h=(b-t)*g.ch;
    return {x,y,w,h,cx:x+w/2,cy:y+h/2};
  }
  let sandPattern,sandOf;
  function sand(){
    if(sandOf!==field.sand){
      sandOf=field.sand;
      sandPattern=ctx.createPattern(field.sand.canvas,'no-repeat');
      sandPattern.setTransform(new DOMMatrix().scale(.5));
    }
    return sandPattern;
  }
  // Первое касание: машина выбрана и ждёт.
  function* choose(i,t){
    yield* glideTo(()=>truckPoint(i));
    hold(i);
    pick={i,ids:choicesOf(i),at:clock,id:null,chosenAt:Infinity};
    say(t);
    yield* press();yield* lift(120);
    // Палец уходит с экрана, чтобы не отвлекать от целей.
    hideFinger();yield 300;
  }
  // Второе касание: at — место, куда жмём.
  function* take(id,at){
    const p=asPoint(at);
    finger={x:p.x+(p.x>W/2?-34:34),y:p.y+74,press:0,alpha:0,size:1};
    yield* glideTo(at);
    finger.press=1;pick.id=id;pick.chosenAt=clock;
    yield 260;
    unhold();send(pick.i,id);
    yield* lift();hideFinger();
  }
  const out=(ms=300)=>1-ramp(pick.chosenAt,ms);
  // Кольцо под выбранной машиной.
  function ring(k){
    if(!k)return;
    const p=truckPose(pick.i),r=43+1.5*Math.sin(since(pick.at)*.007);
    ctx.save();ctx.globalAlpha*=k;ctx.beginPath();ctx.roundRect(p.x-r*.72,p.y-r+2,r*1.44,r*2-4,15);
    ctx.lineWidth=6;ctx.strokeStyle='#17344a66';ctx.stroke();
    ctx.lineWidth=3.2;ctx.strokeStyle=gold;ctx.stroke();ctx.restore();
  }
  // Плитка: настоящая форма зоны, поднятая над рисунком.
  function tile(id,k,{lift=9,sx=1,sy=1,number=1.2,rim='#fff',n,dx=0,dy=0}={}){
    if(k<=0)return;
    const b=box(id),q=targets.all[id];
    const ax=mix(1,sx,k),ay=mix(1,sy,k),cx=b.cx+dx*k,cy=b.cy+dy*k-lift*k;
    ctx.save();ctx.lineJoin='round';
    ctx.save();ctx.translate(cx,cy+6*k);ctx.scale(ax,ay);ctx.translate(-b.cx,-b.cy);
    ctx.globalAlpha*=clamp(k*2-1);
    ctx.shadowColor='#0d2430aa';ctx.shadowBlur=8*k;ctx.shadowOffsetY=4*k;
    ctx.fillStyle='#17344a';ctx.fill(q.path);ctx.restore();
    ctx.save();ctx.translate(cx,cy);ctx.scale(ax,ay);ctx.translate(-b.cx,-b.cy);
    ctx.globalAlpha*=clamp(k*1.6);
    ctx.fillStyle=sand();ctx.fill(q.path);
    ctx.lineWidth=5;ctx.strokeStyle=ink;ctx.stroke(q.path);
    ctx.lineWidth=2.6;ctx.strokeStyle=rim;ctx.stroke(q.path);ctx.restore();
    const l=zoneLabel(id);
    const s=mix(1.17,number,k),half=(7+String(n??q.n).length*5)*s+1;
    plate(n??q.n,q.c,clamp(cx+(l.x-b.cx)*ax,picture.x+half,picture.x+picture.w-half),cy+(l.y-b.cy)*ay,s);
    ctx.restore();
  }
  // Таблички соседних зон возвращаем поверх контуров и плиток.
  function others(k=1){
    ctx.save();ctx.globalAlpha*=k;
    for(const q of groups)if(!pick.ids.includes(q.id)){const l=zoneLabel(q.id);plate(q.n,q.c,l.x,l.y,1.17)}
    ctx.restore();
  }
  return {others,reset,box,sand,choose,take,out,ring,tile,ramp,spring,since,ink,gold,get pick(){return pick}};
})();

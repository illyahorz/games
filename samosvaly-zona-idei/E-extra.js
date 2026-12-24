// Состояния получаем ходами первого уровня. Учитываем и ручной выбор зоны.
function eReplay(path){
  const g=levels[0];
  let s=demoInitial(g);
  for(const a of path.split(' ')){
    const [m,id]=a.split(':');
    s=Rules.apply(g,s,m,[],id===undefined?undefined:+id);
  }
  return s;
}
function eCut(path){
  const init=Rules.initial;
  Rules.initial=()=>path?eReplay(path):demoInitial(levels[0]);
  li=undefined;load(0);Rules.initial=init;
  for(const q of targets.all)if(!q.n)q.lastCount=0;
  finger=null;
}
function eLight(ids){
  onPicture(()=>{
    dimExcept(ids,.23);
    for(const id of ids)strokeZone(id,'#ffca36',4+Math.sin(clock/165),8);
  });
}
function ePoint(id){
  const p=zoneLabel(id);
  return {x:p.x,y:p.y};
}
function eFlag(id,n,from=id,t=1,c='B'){
  const a=ePoint(from),b=ePoint(id);
  const x=mix(a.x,b.x,t),y=mix(a.y,b.y,t)-14-54*Math.sin(t*Math.PI);
  const d=x>W-52?-1:1;
  ctx.save();ctx.translate(x,y);ctx.scale(d,1);
  ctx.lineJoin='round';ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(0,-42);
  ctx.lineWidth=6;ctx.strokeStyle='#173448';ctx.stroke();
  ctx.lineWidth=2;ctx.strokeStyle='white';ctx.stroke();
  ctx.beginPath();ctx.moveTo(0,-41);ctx.lineTo(38,-41);ctx.lineTo(32,-29);ctx.lineTo(38,-17);ctx.lineTo(0,-17);ctx.closePath();
  ctx.lineWidth=5;ctx.strokeStyle='#173448';ctx.stroke();ctx.lineWidth=2;ctx.strokeStyle='white';ctx.stroke();
  ctx.fillStyle=paint[c];ctx.fill();ctx.restore();
  if(n)text(n,x+16*d,y-29,16,'white',4,'#173448');
}
function eRing(p,r=32){
  ctx.beginPath();ctx.arc(p.x,p.y,r,0,tau);
  ctx.strokeStyle='#213948';ctx.lineWidth=6;ctx.stroke();
  ctx.strokeStyle='#ffdc56';ctx.lineWidth=3;ctx.stroke();
}
function* eTap(p,ms=650){
  yield* glideTo(p,ms);yield* press(220);finger.press=0;hideFinger();
}
function* eEnd(ms=9600){yield Math.max(450,ms-age())}

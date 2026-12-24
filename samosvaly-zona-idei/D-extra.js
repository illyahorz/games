// Общие слои группы D. Подключается после shared.js.
const demoHidden=new Set();
{
  const numbers=regionNumbers,rims=hints;
  regionNumbers=(plates=groups)=>numbers(plates.filter(q=>!demoHidden.has(q.id)));
  hints=(...a)=>{
    const all=groups;groups=all.filter(q=>!demoHidden.has(q.id));
    const r=rims(...a);groups=all;return r;
  };
}
// Готовый песок зоны, насыпанный снизу на долю part.
function sandPart(id,part){
  if(part<=0)return;
  const z=game.zones[id],g=grid(),top=g.y+z.top*g.ch,bottom=g.y+z.bottom*g.ch+2;
  ctx.save();ctx.clip(targets.all[id].path);
  const y=mix(bottom,top-2,part);
  ctx.beginPath();ctx.moveTo(g.x,bottom);
  for(let x=g.x;x<=g.x+g.w;x+=6)ctx.lineTo(x,y+(part<1?1.5*Math.sin(x*.4):0));
  ctx.lineTo(g.x+g.w,bottom);ctx.clip();
  const c=field.sand.canvas;ctx.drawImage(c,0,0,c.width/2,c.height/2);ctx.restore();
}
// Круглый дорожный знак с номером очереди.
function queueSign(x,y,n,on,k=1){
  ctx.save();ctx.translate(x,y);ctx.scale(k,k);
  round(-1.5,8,3,13,1,'#7a4a1f');
  oval(0,1.5,12.5,12.5,'#0d243055');
  oval(0,0,12,12,'#fffbee');oval(0,0,10,10,on?'#2f8f4e':'#8b8f8d');
  text(String(n),0,.5,14,'#fffbee');
  ctx.restore();
}
// Полосатый шлагбаум. open от 0 до 1.
function gateBar(x,y,open,length=44,side=1){
  ctx.save();ctx.translate(x,y);
  round(-4,-3,8,16,3,'#456075');
  ctx.scale(side,1);ctx.rotate(-open*1.3);
  for(let i=0;i<5;i++)round(i*length/5,-3,length/5+.4,6,i===4?3:0,i%2?'#fff9dc':'#f57a21');
  oval(0,0,4.5,4.5,'#17445a');oval(0,0,2.6,2.6,open>.5?'#7fdc8a':'#ff6a3c');
  ctx.restore();
}
const pulse=(ms=900)=>.5+.5*Math.sin(clock/ms*tau);

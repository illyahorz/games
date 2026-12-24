// Подсказки для уровня «Первый снег». Только рисование поверх игры.
function cHint(kind,i,id,opacity,selected=false,car=null){
  if(opacity<=0)return;
  const g=grid(),z=game.zones[id],l=targets.all[id].label;
  const p=lane(i),x=p.x,y=p.y-31*truckScale;
  const end=g.x+z.windows[0].x*g.cw,bottom=g.y+g.h;
  const pulse=.5+.5*Math.sin(clock*.006);
  ctx.save();
  ctx.globalAlpha=opacity;
  ctx.lineCap=ctx.lineJoin='round';
  function edge(width,ink){ctx.lineWidth=width;ctx.strokeStyle=ink;ctx.stroke()}
  function bright(){
    edge(7,'#16394d');edge(4,'#ffbb13');edge(1.5,'#fffee1');
  }
  if(kind==='arrow'){
    // Стрелка идёт от кабины до самой таблички, минуя парковочные места.
    const tip=l.y+16;
    ctx.beginPath();ctx.moveTo(x,y);
    ctx.bezierCurveTo(x,y-100,l.x,tip+62,l.x,tip+13);
    edge(13,'#16394d');edge(8,'#ffca25');
    ctx.beginPath();ctx.moveTo(l.x,tip);ctx.lineTo(l.x-13,tip+18);
    ctx.lineTo(l.x+13,tip+18);ctx.closePath();edge(4,'#16394d');
    ctx.fillStyle='#ffca25';ctx.fill();
    oval(x,y,7,7,'#16394d');oval(x,y,4,4,'#fff8c4');
    ctx.beginPath();ctx.roundRect(l.x-19,l.y-15,38,30,6);bright();
  }
  if(kind==='light'){
    const beam='72,221,255';
    for(const d of [-1,1]){
      const sx=x+d*9*truckScale,ex=l.x,ey=l.y;
      const angle=Math.atan2(ey-y,ex-sx),length=Math.hypot(ey-y,ex-sx);
      ctx.save();ctx.translate(sx,y);ctx.rotate(angle);
      const grad=ctx.createLinearGradient(0,0,length,0);
      grad.addColorStop(0,'#ffffd9');grad.addColorStop(.32,'rgba('+beam+',.49)');
      grad.addColorStop(1,'rgba('+beam+',.13)');
      ctx.fillStyle=grad;ctx.beginPath();ctx.moveTo(0,-3);ctx.lineTo(length,-20);
      ctx.lineTo(length,20);ctx.lineTo(0,3);ctx.fill();
      ctx.shadowColor='#fffeaa';ctx.shadowBlur=10;
      oval(0,0,5,4,'#fffedb');ctx.restore();
    }
    ctx.translate(l.x,l.y);
    const glow=ctx.createRadialGradient(0,0,10,0,0,36);
    glow.addColorStop(0,'#fffed900');glow.addColorStop(.46,'#fffed9ee');glow.addColorStop(1,'#fffed900');
    ctx.fillStyle=glow;ctx.beginPath();ctx.arc(0,0,36,0,tau);ctx.fill();
    ctx.beginPath();ctx.ellipse(0,0,23+pulse*2,19+pulse*2,0,0,tau);edge(2.5,'#fffede');
  }
  if(kind==='tracks'){
    // Две колеи. Убираем песчинки до ближайшей к кабине точки.
    const path=[],mid=road.y+road.h*(i===1?.32:.68);
    let from=0,dist=Infinity,total=0;
    const pose=car&&poseOf(car);
    for(let j=0;j<=150;j++){
      const u=j/150,v=1-u;
      const px=x+(end-x)*u*u*(3-2*u),py=y*v**3+3*u*v*mid+bottom*u**3;
      const prev=path.at(-1);
      if(prev)total+=Math.hypot(px-prev.x,py-prev.y);
      const a=Math.atan2(3*(mid-y)*v*v+3*(bottom-mid)*u*u,6*u*v*(end-x));
      path.push({x:px,y:py,a,s:total});
      if(pose){
        const r=Math.hypot(px-pose.x,py-pose.y);
        if(r<dist){dist=r;from=total+24}
      }
    }
    let next=(clock*.034)%9;
    for(const q of path){
      if(q.s<next)continue;
      next+=9;
      if(q.s<from)continue;
      ctx.save();ctx.translate(q.x,q.y);ctx.rotate(q.a);
      for(const d of [-5,5]){
        oval(0,d,4,3.3,selected?'#143346':'#28526a');
        oval(0,d,3,2.1,'#48dafa');
        oval(-1,d-.6,1,1,'#ffffff');
      }
      ctx.restore();
    }
  }
  if(kind==='rim'){
    if(!l)return ctx.restore();
    ctx.shadowBlur=8+9*pulse;ctx.shadowColor='#ffd02b';
    ctx.beginPath();ctx.roundRect(l.x-21,l.y-17,42,34,8);bright();
    ctx.translate(l.x,l.y-22-4*pulse);
    ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-14,-16);ctx.lineTo(-6,-16);
    ctx.lineTo(-6,-29);ctx.lineTo(6,-29);ctx.lineTo(6,-16);ctx.lineTo(14,-16);
    ctx.closePath();edge(5,'#12334c');ctx.fillStyle='#ffda23';ctx.fill();
  }
  if(kind==='match'){
    ctx.shadowBlur=4+10*pulse;ctx.shadowColor='#ffdc36';
    for(const [cx,cy,w,h] of [[l.x,l.y,39,32],[x,p.y+6,34,39]]){
      ctx.beginPath();ctx.roundRect(cx-w/2,cy-h/2,w,h,7);bright();
    }
  }
  ctx.restore();
}

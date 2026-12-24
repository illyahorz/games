// Рисуем только подсказки жеста. За движение и разгрузку отвечает v30.
const bInk='#14384a',bLight='#fff9dc',bGold='#ffbf23';
function bStroke(path,col,w){
 ctx.strokeStyle=col;ctx.lineWidth=w;ctx.stroke(path)
}
function bDisc(x,y,r,col,edge,w=2){
 const path=new Path2D();path.arc(x,y,r,0,Math.PI*2);
 ctx.fillStyle=col;ctx.fill(path);if(edge)bStroke(path,edge,w)
}
function bLine(a,b,col,w){
 const p=new Path2D();p.moveTo(a.x,a.y);p.lineTo(b.x,b.y);bStroke(p,col,w)
}
function bArrow(a,b,col,w=5){
 const u=Math.atan2(b.y-a.y,b.x-a.x),l=12;
 const p=new Path2D();p.moveTo(a.x,a.y);p.lineTo(b.x,b.y);
 for(let i of [-1,1]){p.moveTo(b.x,b.y);p.lineTo(b.x-l*Math.cos(u+i*.71),b.y-l*Math.sin(u+i*.71))}
 bStroke(p,bInk,w+4);bStroke(p,col,w)
}
function bHalo(id,hot){
 const q=targets.all[id];
 if(!q.n)return;
 ctx.save();
 if(hot){ctx.shadowColor='#ffad05';ctx.shadowBlur=11;ctx.fillStyle=paint[q.c]+'58';ctx.fill(q.path)}
 bStroke(q.path,bInk,hot?7:4);bStroke(q.path,hot?bGold:bLight,hot?4:2);
 ctx.restore()
}
function bFlag(id,locked=false){
 const l=targets.all[id].label,x=Math.max(19,Math.min(W-45,l.x-7)),y=l.y-19;
 bLine({x,y},{x,y:y-39},bInk,6);bLine({x,y},{x,y:y-38},bLight,2.5);
 const p=new Path2D();p.moveTo(x,y-39);p.lineTo(x+30,y-29);p.lineTo(x,y-18);p.closePath();
 ctx.fillStyle=locked?'#198465':bGold;ctx.fill(p);bStroke(p,bInk,2);
 if(locked){
  bDisc(x+14,y-29,10,'#198465',bLight);
  bLine({x:x+9,y:y-29},{x:x+13,y:y-25},'white',2.4);bLine({x:x+13,y:y-25},{x:x+20,y:y-33},'white',2.4)
 }
}
function bTrace(a,f,sand,progress){
 const path=new Path2D(),dx=f.x-a.x,dy=f.y-a.y;
 for(let i=0;i<=64;i++){
  const u=i/64,x=a.x+dx*u,y=a.y+dy*u+(sand?0:19*Math.sin(Math.PI*u)*progress);
  if(!i)path.moveTo(x,y);else path.lineTo(x,y);
  if(sand){
   for(let j=0;j<3;j++){
    const r=Math.sin(i*119+j*47),spread=8-4*u;
    bDisc(x+r*spread,y+spread*Math.cos(i*15+j*26),1.6+j*.38,['#146b8c','#36b7dc','#a6f0ff'][j])
   }
  }
 }
 if(!sand){
  bStroke(path,'#14384a99',16);ctx.lineCap='butt';ctx.setLineDash([5,4]);bStroke(path,bLight,13);ctx.setLineDash([]);bStroke(path,'#164560',6);ctx.lineCap='round'
 }
}
function bGhost(x,y){
 ctx.save();ctx.translate(x,y-35);ctx.globalAlpha=.89;
 const p=new Path2D();p.roundRect(-17,-22,34,44,5);ctx.fillStyle=paint.B;ctx.fill(p);bStroke(p,bInk,2.6);
 const top=new Path2D();top.roundRect(-13,-18,26,9,3);ctx.fillStyle=bInk;ctx.fill(top);
 ctx.fillStyle='white';ctx.font='bold 17px Arial';ctx.textAlign='center';ctx.textBaseline='middle';
 ctx.strokeStyle=bInk;ctx.lineWidth=3;ctx.strokeText('47',0,7);ctx.fillText('47',0,7);ctx.restore()
}
function bLift(i,u){
 const p=truckPoint(i),x=p.x,y=p.y-10;
 const path=new Path2D();path.roundRect(x-29,y-40,58,80,15);
 bStroke(path,bInk,6);bStroke(path,bGold,3);
 for(let j of [-1,1]){
  ctx.save();ctx.shadowColor='#ffcc20';ctx.shadowBlur=14;
  bDisc(x+j*12,y-29,5+1.6*Math.sin(u*.009),'#fffbd4',bGold);ctx.restore()
 }
}
function bDialPoint(p,v){
 const a=(v-1)*.81;
 return {x:p.x-18+51*Math.sin(a),y:p.y-84-51*Math.cos(a)}
}
function bWheel(p,v,ids){
 const cx=p.x-18,cy=p.y-84,arc=new Path2D();
 arc.arc(cx,cy,51,-Math.PI/2-.94,-Math.PI/2+.94);
 bStroke(arc,bInk,22);bStroke(arc,'#c68e54',15);bStroke(arc,'#f2d6a4',3);
 const a=bDialPoint(p,v);
 bLine({x:cx,y:cy},a,bInk,11);bLine({x:cx,y:cy},a,bGold,5);
 bDisc(cx,cy,12,bInk,bLight);bDisc(cx,cy,5,bGold);
 ids.forEach((id,i)=>{
  const d=bDialPoint(p,i),hot=Math.round(v)===i;
  bDisc(d.x,d.y,hot?15:12,hot?bGold:bLight,bInk,2.5);
  ctx.font='bold 15px Arial';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=bInk;
  ctx.fillText(targets.all[id].n,d.x,d.y+1)
 })
}

function bPlay(cfg){
 let b;
 demo({
  path:cfg.path||'',
  start(){b={ids:[],to:null,show:null,mark:null}},
  under(){
   if(!b.ids.length)return;
   onPicture(()=>{
    dimExcept(b.ids,.17);
    for(let id of b.ids)bHalo(id,id===b.to)
   })
  },
  over(){
   ctx.lineJoin=ctx.lineCap='round';
   if(b.mark!==null)bFlag(b.mark,b.locked);
   b.show?.()
  },
  update(){b.tick?.()},
  *script(){
   yield* cfg.run(b);
   yield idle;
   yield Math.max(820,8750-age())
  }
 })
}
function bAim(b,ids,id=null){b.ids=ids;b.to=id}
function* bDown(i){
 yield* glideTo(()=>truckPoint(i),610);
 yield* press(210)
}
function* bGo(b,i,id){
 b.ids=[];b.to=b.mark=b.show=b.tick=null;
 send(i,id);
 yield* lift(150);hideFinger()
}
function bOffset(p,x,y){return {x:p.x+x,y:p.y+y}}
function bTime(t,ms){return smooth(clamp((clock-t)/ms))}
function bPointer(a,z){
 const x=zoneDoor(z).x,y=zoneDoor(z).y+6;
 const p=new Path2D();p.moveTo(a.x,a.y);p.bezierCurveTo(a.x,a.y-72,x,y+79,x,y+14);
 bStroke(p,bInk,8);bStroke(p,bGold,4);
 bArrow({x,y:y+22},{x,y},bGold,4)
}


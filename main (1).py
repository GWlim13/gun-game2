
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="네온 서바이버",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    .block-container {padding-top: 0.7rem; padding-bottom: 0.5rem; max-width: 1500px;}
    header, footer {visibility: hidden;}
    iframe {border-radius: 16px; border: 1px solid #24335b;}
</style>
""", unsafe_allow_html=True)

GAME_HTML = r"""
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>네온 서바이버</title>
<style>
*{box-sizing:border-box}
html,body{margin:0;overflow:hidden;background:#07101f;color:#fff;font-family:Arial,"Malgun Gothic",sans-serif}
#wrap{position:relative;width:100%;height:900px;background:radial-gradient(circle at 50% 45%,#14264b,#050914 70%)}
canvas{display:block;width:100%;height:100%;cursor:crosshair}
.panel{position:absolute;background:rgba(5,10,25,.82);border:1px solid #3c5fa8;border-radius:12px;box-shadow:0 0 22px rgba(52,121,255,.25);backdrop-filter:blur(5px)}
#hud{left:14px;top:14px;width:300px;padding:12px;pointer-events:none}
#timer{position:absolute;top:16px;left:50%;transform:translateX(-50%);font-weight:900;font-size:28px;text-shadow:0 0 12px #4af}
.bar{height:14px;background:#151d31;border-radius:8px;overflow:hidden;margin-top:5px}
.fill{height:100%;transition:width .15s}
#hpFill{background:linear-gradient(90deg,#ff315f,#ff8f63)}
#xpFill{background:linear-gradient(90deg,#31cfff,#8d62ff)}
.small{font-size:13px;color:#bdd1ff;line-height:1.45}
#weapons{right:14px;top:14px;width:260px;padding:12px;pointer-events:none}
.slot{padding:5px 8px;margin:4px 0;border-radius:7px;background:rgba(42,67,115,.42);font-size:13px}
#overlay{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(1,4,13,.76);z-index:20}
.menu{width:min(860px,92%);padding:28px;text-align:center;background:linear-gradient(145deg,rgba(14,29,63,.97),rgba(5,10,24,.98));border:2px solid #487ee8;border-radius:20px;box-shadow:0 0 50px #1b4ca8}
h1{margin:0 0 10px;font-size:48px;color:#eef6ff;text-shadow:0 0 20px #3aa8ff}
.subtitle{color:#8fd7ff;margin-bottom:20px}
button{border:0;border-radius:10px;padding:12px 22px;margin:6px;background:linear-gradient(135deg,#3284ff,#7b48e9);color:white;font-weight:800;font-size:16px;cursor:pointer;box-shadow:0 5px 14px rgba(0,0,0,.35)}
button:hover{filter:brightness(1.18);transform:translateY(-1px)}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:18px}
.card{min-height:175px;padding:16px;border:1px solid #4978d0;border-radius:14px;background:rgba(22,43,86,.72);cursor:pointer;transition:.16s}
.card:hover{transform:translateY(-5px);border-color:#86d9ff;box-shadow:0 0 22px rgba(69,170,255,.45)}
.card h3{font-size:18px;margin:8px 0;color:#fff}
.card .icon{font-size:38px}
.card p{font-size:13px;color:#bed0f2;line-height:1.5}
.evo{color:#ffd85a;font-weight:bold}
#bossAlert{position:absolute;left:50%;top:100px;transform:translateX(-50%);font-size:36px;font-weight:900;color:#ff5478;text-shadow:0 0 20px red;display:none}
#toast{position:absolute;left:50%;bottom:80px;transform:translateX(-50%);padding:10px 18px;border-radius:9px;background:rgba(0,0,0,.75);font-weight:bold;opacity:0;transition:.25s;pointer-events:none}
kbd{background:#172440;border:1px solid #5874aa;border-radius:5px;padding:2px 6px}
@media(max-width:800px){#weapons{display:none}.cards{grid-template-columns:1fr}.menu{max-height:85%;overflow:auto}h1{font-size:34px}}
</style>
</head>
<body>
<div id="wrap">
<canvas id="game"></canvas>
<div id="hud" class="panel">
  <b>LV.<span id="level">1</span>　💎 <span id="gems">0</span>　☠ <span id="kills">0</span></b>
  <div class="small">HP <span id="hpText">100 / 100</span></div>
  <div class="bar"><div id="hpFill" class="fill" style="width:100%"></div></div>
  <div class="small">EXP <span id="xpText">0 / 12</span></div>
  <div class="bar"><div id="xpFill" class="fill" style="width:0%"></div></div>
</div>
<div id="timer">00:00</div>
<div id="weapons" class="panel"><b>보유 능력</b><div id="weaponList"></div></div>
<div id="bossAlert">⚠ 보스 출현 ⚠</div>
<div id="toast"></div>
<div id="overlay">
  <div class="menu" id="menu">
    <h1>⚡ 네온 서바이버</h1>
    <div class="subtitle">몰려오는 기계 군단을 물리치고 8분 최종 보스를 처치하세요!</div>
    <p><kbd>WASD</kbd> 또는 <kbd>방향키</kbd> 이동 · 공격은 자동 · 레벨업 시 강화 선택</p>
    <p class="small">무기는 5레벨 + 알맞은 패시브 보유 시 최종 진화합니다.<br>중간 보스: 2분·4분·6분 / 최종 보스: 8분</p>
    <button onclick="startGame('easy')">쉬움</button>
    <button onclick="startGame('normal')">보통</button>
    <button onclick="startGame('hard')">어려움</button>
  </div>
</div>
</div>

<script>
const canvas=document.getElementById("game"),ctx=canvas.getContext("2d");
const wrap=document.getElementById("wrap");
function resize(){canvas.width=wrap.clientWidth*devicePixelRatio;canvas.height=wrap.clientHeight*devicePixelRatio;ctx.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0)}
addEventListener("resize",resize);resize();
const W=()=>wrap.clientWidth,H=()=>wrap.clientHeight;
const keys={};addEventListener("keydown",e=>{keys[e.key.toLowerCase()]=true;if(["arrowup","arrowdown","arrowleft","arrowright"," "].includes(e.key.toLowerCase()))e.preventDefault()});
addEventListener("keyup",e=>keys[e.key.toLowerCase()]=false);

let running=false,paused=false,last=0,elapsed=0,difficulty=1;
let player,enemies,bullets,gems,particles,areas,orbitals,bossTimes,spawnClock,screenShake;
const defs={
 gun:{name:"펄스 블래스터",icon:"🔫",type:"weapon",desc:"가장 가까운 적을 빠르게 사격",passive:"magnet",evo:"플라즈마 개틀링"},
 blade:{name:"회전 칼날",icon:"🌀",type:"weapon",desc:"주위를 도는 칼날이 적을 관통",passive:"armor",evo:"태풍 절단기"},
 drone:{name:"전투 드론",icon:"🚁",type:"weapon",desc:"드론이 주변 적에게 유도탄 발사",passive:"cooldown",evo:"오메가 드론"},
 laser:{name:"천공 레이저",icon:"✨",type:"weapon",desc:"주기적으로 적을 관통하는 광선",passive:"power",evo:"무한 광선"},
 bomb:{name:"중력 폭탄",icon:"💣",type:"weapon",desc:"넓은 범위에 폭발 피해",passive:"range",evo:"블랙홀 폭탄"},
 fire:{name:"화염 지대",icon:"🔥",type:"weapon",desc:"이동 경로에 지속 피해 지대 생성",passive:"speed",evo:"태양 폭풍"},
 lightning:{name:"연쇄 번개",icon:"⚡",type:"weapon",desc:"여러 적 사이를 튀는 번개",passive:"luck",evo:"심판의 폭풍"},
 boomer:{name:"에너지 부메랑",icon:"☄️",type:"weapon",desc:"왕복하며 적들을 관통",passive:"duration",evo:"쌍둥이 혜성"},
 power:{name:"고출력 코어",icon:"💪",type:"passive",desc:"모든 공격력 +12%"},
 cooldown:{name:"가속 모듈",icon:"⏱️",type:"passive",desc:"공격 대기시간 -8%"},
 speed:{name:"기동 부츠",icon:"👟",type:"passive",desc:"이동 속도 +10%"},
 armor:{name:"합금 갑옷",icon:"🛡️",type:"passive",desc:"받는 피해 -7%"},
 magnet:{name:"자력 코일",icon:"🧲",type:"passive",desc:"경험치 획득 범위 +28%"},
 range:{name:"확장 렌즈",icon:"🔭",type:"passive",desc:"공격 크기와 범위 +10%"},
 duration:{name:"지속 배터리",icon:"🔋",type:"passive",desc:"투사체 지속시간 +12%"},
 luck:{name:"행운 회로",icon:"🍀",type:"passive",desc:"치명타 확률 +6%"}
};
function reset(){
 player={x:W()/2,y:H()/2,r:14,hp:100,maxHp:100,speed:220,level:1,xp:0,nextXp:12,kills:0,
   skills:{gun:1},evolved:{},cool:{},inv:0,crit:.05,damageMul:1,coolMul:1,armor:0,magnet:90,rangeMul:1,durationMul:1};
 enemies=[];bullets=[];gems=[];particles=[];areas=[];orbitals=[];elapsed=0;spawnClock=0;screenShake=0;
 bossTimes={120:false,240:false,360:false,480:false}; updateUI();
}
function startGame(diff){
 difficulty=diff==="easy"?.82:diff==="hard"?1.28:1; reset();running=true;paused=false;
 document.getElementById("overlay").style.display="none";last=performance.now();requestAnimationFrame(loop);
}
function spawnEnemy(kind="normal"){
 const side=Math.floor(Math.random()*4),m=50;let x,y;
 if(side===0){x=Math.random()*W();y=-m}else if(side===1){x=W()+m;y=Math.random()*H()}else if(side===2){x=Math.random()*W();y=H()+m}else{x=-m;y=Math.random()*H()}
 const scale=1+elapsed/260;
 let e={x,y,r:12,speed:(45+Math.random()*28)*Math.min(1.8,1+elapsed/700),hp:18*scale*difficulty,maxHp:18*scale*difficulty,damage:8*difficulty,color:"#ff4f79",xp:1,boss:false};
 if(kind==="fast")Object.assign(e,{r:9,speed:105*scale**.12,hp:11*scale*difficulty,color:"#ffb03a",xp:1});
 if(kind==="tank")Object.assign(e,{r:19,speed:31,hp:70*scale*difficulty,color:"#9b62ff",xp:3,damage:14*difficulty});
 enemies.push(e);
}
function spawnBoss(finalBoss=false){
 const hp=(finalBoss?4300:850+elapsed*3)*difficulty;
 enemies.push({x:W()/2,y:-70,r:finalBoss?48:34,speed:finalBoss?38:48,hp,maxHp:hp,damage:(finalBoss?28:20)*difficulty,color:finalBoss?"#ff184e":"#ff5d2e",xp:finalBoss?90:35,boss:true,finalBoss,shoot:1.5});
 bossAlert(finalBoss?"최종 보스: 네온 파괴자":"중간 보스 출현!");
}
function bossAlert(t){const a=document.getElementById("bossAlert");a.textContent="⚠ "+t+" ⚠";a.style.display="block";setTimeout(()=>a.style.display="none",2200)}
function nearest(x,y,max=99999){let best=null,bd=max*max;for(const e of enemies){let d=(e.x-x)**2+(e.y-y)**2;if(d<bd){bd=d;best=e}}return best}
function shootBullet(x,y,target,speed,damage,r=4,pierce=0,color="#65d9ff",life=2){
 if(!target)return;let a=Math.atan2(target.y-y,target.x-x);bullets.push({x,y,vx:Math.cos(a)*speed,vy:Math.sin(a)*speed,r:r*player.rangeMul,damage,pierce,life:life*player.durationMul,color,owner:"player"});
}
function damageValue(base){let d=base*player.damageMul;if(Math.random()<player.crit)d*=2;return d}
function weaponLogic(dt){
 const s=player.skills,c=player.cool;
 const tick=(id,time,fn)=>{c[id]=(c[id]||0)-dt;if(c[id]<=0){fn();c[id]=time*player.coolMul}};
 if(s.gun){
   const lv=s.gun,e=player.evolved.gun;tick("gun",e?.10:Math.max(.18,.72-lv*.085),()=>{
     let n=e?2:1;for(let i=0;i<n;i++){const t=nearest(player.x,player.y);if(t)shootBullet(player.x,player.y,t,e?620:500,damageValue(9+lv*5),e?5:4,e?3:lv>=4?1:0,e?"#fff16a":"#62dfff")}
   });
 }
 if(s.drone)tick("drone",player.evolved.drone?.28:Math.max(.6,1.45-s.drone*.12),()=>{
   for(let i=0;i<(player.evolved.drone?4:Math.ceil(s.drone/2));i++){let t=nearest(player.x+(i-1)*40,player.y);shootBullet(player.x+(i-1)*18,player.y-22,t,390,damageValue(13+s.drone*5),4,1,"#9dff88",3)}
 });
 if(s.bomb)tick("bomb",player.evolved.bomb?1.2:Math.max(2.2,4.4-s.bomb*.35),()=>{
   let t=nearest(player.x,player.y,600);if(t){let a=Math.atan2(t.y-player.y,t.x-player.x);bullets.push({x:player.x,y:player.y,vx:Math.cos(a)*210,vy:Math.sin(a)*210,r:8,damage:damageValue(25+s.bomb*11),life:2,color:"#c66cff",owner:"bomb",blast:(player.evolved.bomb?150:65+s.bomb*10)*player.rangeMul})}
 });
 if(s.fire)tick("fire",.23,()=>areas.push({x:player.x,y:player.y,r:(player.evolved.fire?78:30+s.fire*6)*player.rangeMul,life:(player.evolved.fire?5:1.7)*player.durationMul,damage:damageValue(3+s.fire*1.8),color:player.evolved.fire?"#ffd43b":"#ff653b"}));
 if(s.lightning)tick("lightning",player.evolved.lightning?.35:Math.max(.8,1.75-s.lightning*.13),()=>chainLightning(player.evolved.lightning?9:2+s.lightning,damageValue(12+s.lightning*6)));
 if(s.laser)tick("laser",player.evolved.laser?.55:Math.max(1.2,2.9-s.laser*.22),()=>fireLaser(damageValue(22+s.laser*10),player.evolved.laser?5:1+Math.floor(s.laser/3)));
 if(s.boomer)tick("boomer",player.evolved.boomer?.5:Math.max(1.2,2.5-s.boomer*.18),()=>{
   let count=player.evolved.boomer?4:1+Math.floor(s.boomer/2);for(let i=0;i<count;i++){let a=i*Math.PI*2/count+elapsed;bullets.push({x:player.x,y:player.y,vx:Math.cos(a)*250,vy:Math.sin(a)*250,r:8*player.rangeMul,damage:damageValue(14+s.boomer*6),pierce:99,life:1.6*player.durationMul,color:"#ff7fe2",owner:"player"})}
 });
 orbitals=[];
 if(s.blade){let n=player.evolved.blade?10:2+s.blade;for(let i=0;i<n;i++){let a=elapsed*(player.evolved.blade?4:2.5)+i*Math.PI*2/n,rad=(55+s.blade*6)*player.rangeMul;orbitals.push({x:player.x+Math.cos(a)*rad,y:player.y+Math.sin(a)*rad,r:player.evolved.blade?13:9,damage:damageValue(4+s.blade*2.2)})}}
}
function chainLightning(count,damage){let current=nearest(player.x,player.y,500),used=[];if(!current)return;for(let i=0;i<count&&current;i++){current.hp-=damage;used.push(current);particles.push({type:"line",x:i?used[i-1].x:player.x,y:i?used[i-1].y:player.y,x2:current.x,y2:current.y,life:.16,color:"#baf3ff"});let best=null,bd=180**2;for(const e of enemies)if(!used.includes(e)){let d=(e.x-current.x)**2+(e.y-current.y)**2;if(d<bd){bd=d;best=e}}current=best}}
function fireLaser(dmg,count){let t=nearest(player.x,player.y);if(!t)return;let base=Math.atan2(t.y-player.y,t.x-player.x);for(let j=0;j<count;j++){let a=base+(j-(count-1)/2)*.13,x2=player.x+Math.cos(a)*1200,y2=player.y+Math.sin(a)*1200;particles.push({type:"line",x:player.x,y:player.y,x2,y2,life:.22,color:"#73fff4",wide:7});for(const e of enemies){let d=lineDist(e.x,e.y,player.x,player.y,x2,y2);if(d<e.r+8)e.hp-=dmg}}}
function lineDist(px,py,x1,y1,x2,y2){let A=px-x1,B=py-y1,C=x2-x1,D=y2-y1,dot=A*C+B*D,len=C*C+D*D,t=Math.max(0,Math.min(1,dot/len));let x=x1+t*C,y=y1+t*D;return Math.hypot(px-x,py-y)}
function update(dt){
 elapsed+=dt;player.inv=Math.max(0,player.inv-dt);
 let dx=(keys.d||keys.arrowright?1:0)-(keys.a||keys.arrowleft?1:0),dy=(keys.s||keys.arrowdown?1:0)-(keys.w||keys.arrowup?1:0);
 if(dx||dy){let l=Math.hypot(dx,dy);player.x+=dx/l*player.speed*dt;player.y+=dy/l*player.speed*dt}
 player.x=Math.max(20,Math.min(W()-20,player.x));player.y=Math.max(20,Math.min(H()-20,player.y));
 spawnClock-=dt;let interval=Math.max(.12,.72-elapsed/650)/difficulty;
 if(spawnClock<=0){spawnEnemy(Math.random()<Math.min(.32,elapsed/500)?"fast":Math.random()<.12?"tank":"normal");spawnClock=interval}
 for(const t of [120,240,360,480])if(elapsed>=t&&!bossTimes[t]){bossTimes[t]=true;spawnBoss(t===480)}
 weaponLogic(dt);
 for(const b of bullets){b.x+=b.vx*dt;b.y+=b.vy*dt;b.life-=dt}
 for(const a of areas)a.life-=dt;
 for(const e of enemies){
   let ang=Math.atan2(player.y-e.y,player.x-e.x);e.x+=Math.cos(ang)*e.speed*dt;e.y+=Math.sin(ang)*e.speed*dt;
   if(e.boss){e.shoot-=dt;if(e.shoot<=0){for(let i=0;i<(e.finalBoss?12:7);i++){let a=i*Math.PI*2/(e.finalBoss?12:7)+elapsed*.3;bullets.push({x:e.x,y:e.y,vx:Math.cos(a)*150,vy:Math.sin(a)*150,r:6,damage:e.damage*.6,life:5,color:"#ff376c",owner:"enemy"})}e.shoot=e.finalBoss?1.1:1.8}}
   for(const o of orbitals)if(Math.hypot(e.x-o.x,e.y-o.y)<e.r+o.r){e.hp-=o.damage*dt*12}
   for(const a of areas)if(Math.hypot(e.x-a.x,e.y-a.y)<e.r+a.r)e.hp-=a.damage*dt*7;
   if(Math.hypot(e.x-player.x,e.y-player.y)<e.r+player.r&&player.inv<=0){hurt(e.damage);player.inv=.55;e.x-=Math.cos(ang)*25;e.y-=Math.sin(ang)*25}
 }
 for(const b of bullets){
   if(b.owner==="enemy"){if(Math.hypot(b.x-player.x,b.y-player.y)<b.r+player.r&&player.inv<=0){hurt(b.damage);b.life=0}continue}
   for(const e of enemies){if(b.life>0&&Math.hypot(b.x-e.x,b.y-e.y)<b.r+e.r){if(b.owner==="bomb"){explode(b.x,b.y,b.blast,b.damage);b.life=0;break}e.hp-=b.damage;b.pierce--;if(b.pierce<0){b.life=0;break}}}
   if(b.owner==="bomb"&&b.life<=0)explode(b.x,b.y,b.blast,b.damage);
 }
 for(let i=enemies.length-1;i>=0;i--)if(enemies[i].hp<=0){let e=enemies[i];player.kills++;dropGems(e.x,e.y,e.xp,e.boss);burst(e.x,e.y,e.color,e.boss?30:8);if(e.finalBoss){win();return}enemies.splice(i,1)}
 for(const g of gems){let d=Math.hypot(player.x-g.x,player.y-g.y);if(d<player.magnet){let a=Math.atan2(player.y-g.y,player.x-g.x);g.x+=Math.cos(a)*Math.max(180,500-d)*dt;g.y+=Math.sin(a)*Math.max(180,500-d)*dt}if(d<player.r+7){gainXp(g.v);g.dead=true}}
 gems=gems.filter(g=>!g.dead);bullets=bullets.filter(b=>b.life>0&&b.x>-100&&b.x<W()+100&&b.y>-100&&b.y<H()+100);areas=areas.filter(a=>a.life>0);particles.forEach(p=>p.life-=dt);particles=particles.filter(p=>p.life>0);
 if(player.hp<=0)gameOver();updateUI();
}
function explode(x,y,r,dmg){particles.push({type:"circle",x,y,r,life:.35,color:"#cf66ff"});for(const e of enemies)if(Math.hypot(e.x-x,e.y-y)<r+e.r)e.hp-=dmg}
function hurt(v){player.hp-=v*(1-player.armor);screenShake=10;burst(player.x,player.y,"#ff315f",12)}
function dropGems(x,y,n,boss){let count=boss?12:Math.min(4,n);for(let i=0;i<count;i++)gems.push({x:x+(Math.random()-.5)*25,y:y+(Math.random()-.5)*25,v:boss?Math.ceil(n/count):n/count,dead:false})}
function gainXp(v){player.xp+=v;while(player.xp>=player.nextXp){player.xp-=player.nextXp;player.level++;player.nextXp=Math.floor(player.nextXp*1.22+5);paused=true;showUpgrade();break}}
function burst(x,y,color,n){for(let i=0;i<n;i++){let a=Math.random()*Math.PI*2,s=30+Math.random()*160;particles.push({type:"dot",x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s,life:.3+Math.random()*.5,color})}}
function availableChoices(){
 let arr=[];for(const id in defs){let d=defs[id],lv=player.skills[id]||0;if(d.type==="weapon"&&lv>=5)continue;if(d.type==="passive"&&lv>=5)continue;arr.push(id)}
 arr.sort(()=>Math.random()-.5);return arr.slice(0,3);
}
function showUpgrade(){
 const choices=availableChoices(),menu=document.getElementById("menu");menu.innerHTML='<h2>레벨 업! 강화 1개를 선택하세요</h2><div class="cards">'+choices.map(id=>{
  let d=defs[id],lv=player.skills[id]||0,canEvo=d.type==="weapon"&&lv===4&&player.skills[d.passive];
  return `<div class="card" onclick="chooseUpgrade('${id}')"><div class="icon">${d.icon}</div><h3>${d.name} ${lv?`LV.${lv} → ${lv+1}`:"NEW"}</h3><p>${d.desc}</p>${canEvo?`<div class="evo">★ 다음 단계에서 ${d.evo} 진화 가능</div>`:""}</div>`
 }).join("")+"</div>";
 document.getElementById("overlay").style.display="flex";
}
function chooseUpgrade(id){
 player.skills[id]=(player.skills[id]||0)+1;applyPassive(id);
 let d=defs[id];if(d.type==="weapon"&&player.skills[id]>=5&&player.skills[d.passive]){player.evolved[id]=true;toast("🌟 "+d.name+" → "+d.evo+" 최종 진화!")}
 checkAllEvolutions();document.getElementById("overlay").style.display="none";paused=false;last=performance.now();updateUI();
}
function checkAllEvolutions(){for(const id in defs){let d=defs[id];if(d.type==="weapon"&&(player.skills[id]||0)>=5&&player.skills[d.passive]&&!player.evolved[id]){player.evolved[id]=true;toast("🌟 "+d.evo+" 진화 완료!")}}}
function applyPassive(id){
 if(id==="power")player.damageMul*=1.12;if(id==="cooldown")player.coolMul*=.92;if(id==="speed")player.speed*=1.10;if(id==="armor")player.armor=Math.min(.5,player.armor+.07);
 if(id==="magnet")player.magnet*=1.28;if(id==="range")player.rangeMul*=1.10;if(id==="duration")player.durationMul*=1.12;if(id==="luck")player.crit+=.06;
}
function toast(t){let e=document.getElementById("toast");e.textContent=t;e.style.opacity=1;setTimeout(()=>e.style.opacity=0,1900)}
function updateUI(){
 if(!player)return;document.getElementById("level").textContent=player.level;document.getElementById("kills").textContent=player.kills;document.getElementById("gems").textContent=Math.floor(player.xp);
 document.getElementById("hpText").textContent=Math.max(0,Math.ceil(player.hp))+" / "+Math.ceil(player.maxHp);document.getElementById("hpFill").style.width=Math.max(0,player.hp/player.maxHp*100)+"%";
 document.getElementById("xpText").textContent=Math.floor(player.xp)+" / "+player.nextXp;document.getElementById("xpFill").style.width=player.xp/player.nextXp*100+"%";
 let m=Math.floor(elapsed/60),s=Math.floor(elapsed%60);document.getElementById("timer").textContent=String(m).padStart(2,"0")+":"+String(s).padStart(2,"0");
 document.getElementById("weaponList").innerHTML=Object.entries(player.skills).map(([id,lv])=>`<div class="slot">${defs[id].icon} ${player.evolved[id]?'<span class="evo">'+defs[id].evo+"</span>":defs[id].name} · LV.${lv}</div>`).join("");
}
function finish(title,text){
 running=false;paused=true;document.getElementById("menu").innerHTML=`<h1>${title}</h1><p>${text}</p><p>생존 시간 ${document.getElementById("timer").textContent} · 처치 ${player.kills} · 레벨 ${player.level}</p><button onclick="startGame('normal')">다시 시작</button>`;
 document.getElementById("overlay").style.display="flex";
}
function gameOver(){finish("작전 실패","기계 군단에게 쓰러졌습니다. 조합을 바꾸어 다시 도전하세요!")}
function win(){finish("🎉 작전 성공!","최종 보스 네온 파괴자를 물리쳤습니다!")}
function draw(){
 let ox=screenShake?(Math.random()-.5)*screenShake:0,oy=screenShake?(Math.random()-.5)*screenShake:0;screenShake*=.88;
 ctx.save();ctx.translate(ox,oy);ctx.clearRect(-20,-20,W()+40,H()+40);
 ctx.fillStyle="#07101f";ctx.fillRect(-20,-20,W()+40,H()+40);
 ctx.strokeStyle="rgba(61,112,185,.13)";ctx.lineWidth=1;let grid=50,off=(elapsed*12)%grid;
 for(let x=-grid+off;x<W()+grid;x+=grid){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H());ctx.stroke()}
 for(let y=-grid+off;y<H()+grid;y+=grid){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W(),y);ctx.stroke()}
 for(const a of areas){ctx.globalAlpha=Math.min(.45,a.life);ctx.fillStyle=a.color;ctx.beginPath();ctx.arc(a.x,a.y,a.r,0,Math.PI*2);ctx.fill()}ctx.globalAlpha=1;
 for(const g of gems){ctx.fillStyle="#42f5b9";ctx.shadowBlur=12;ctx.shadowColor="#42f5b9";ctx.beginPath();ctx.moveTo(g.x,g.y-6);ctx.lineTo(g.x+6,g.y);ctx.lineTo(g.x,g.y+6);ctx.lineTo(g.x-6,g.y);ctx.fill()}ctx.shadowBlur=0;
 for(const b of bullets){ctx.fillStyle=b.color;ctx.shadowBlur=12;ctx.shadowColor=b.color;ctx.beginPath();ctx.arc(b.x,b.y,b.r,0,Math.PI*2);ctx.fill()}ctx.shadowBlur=0;
 for(const o of orbitals){ctx.fillStyle="#d7f4ff";ctx.shadowBlur=16;ctx.shadowColor="#59c8ff";ctx.save();ctx.translate(o.x,o.y);ctx.rotate(elapsed*8);ctx.fillRect(-o.r,-3,o.r*2,6);ctx.restore()}ctx.shadowBlur=0;
 for(const e of enemies){ctx.fillStyle=e.color;ctx.shadowBlur=e.boss?25:8;ctx.shadowColor=e.color;ctx.beginPath();ctx.arc(e.x,e.y,e.r,0,Math.PI*2);ctx.fill();ctx.shadowBlur=0;ctx.fillStyle="#141628";ctx.beginPath();ctx.arc(e.x-e.r*.3,e.y-e.r*.15,Math.max(2,e.r*.12),0,7);ctx.arc(e.x+e.r*.3,e.y-e.r*.15,Math.max(2,e.r*.12),0,7);ctx.fill();
   if(e.boss){ctx.fillStyle="#15182a";ctx.fillRect(e.x-45,e.y-e.r-15,90,7);ctx.fillStyle="#ff315f";ctx.fillRect(e.x-45,e.y-e.r-15,90*Math.max(0,e.hp/e.maxHp),7)}
 }
 ctx.fillStyle=player.inv>0&&Math.floor(player.inv*15)%2?"#fff":"#47bfff";ctx.shadowBlur=20;ctx.shadowColor="#47bfff";ctx.beginPath();ctx.arc(player.x,player.y,player.r,0,Math.PI*2);ctx.fill();ctx.shadowBlur=0;ctx.fillStyle="#dff8ff";ctx.beginPath();ctx.arc(player.x,player.y-2,6,0,Math.PI*2);ctx.fill();
 for(const p of particles){ctx.globalAlpha=Math.max(0,p.life*3);ctx.strokeStyle=p.color;ctx.fillStyle=p.color;if(p.type==="line"){ctx.lineWidth=p.wide||3;ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(p.x2,p.y2);ctx.stroke()}else if(p.type==="circle"){ctx.lineWidth=8;ctx.beginPath();ctx.arc(p.x,p.y,p.r*(1-p.life),0,7);ctx.stroke()}else{p.x+=p.vx/60;p.y+=p.vy/60;ctx.fillRect(p.x,p.y,3,3)}}ctx.globalAlpha=1;
 ctx.restore();
}
function loop(now){if(!running)return;let dt=Math.min(.033,(now-last)/1000);last=now;if(!paused)update(dt);draw();requestAnimationFrame(loop)}
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=900, scrolling=False)

with st.expander("게임 설명 및 실행 팁"):
    st.markdown("""
- **이동:** `WASD` 또는 방향키
- 공격은 자동으로 가장 가까운 적을 향합니다.
- 무기와 패시브는 각각 최대 5레벨입니다.
- 무기 5레벨과 지정된 패시브를 함께 보유하면 최종 무기로 진화합니다.
- Streamlit 페이지를 클릭한 다음 키보드를 사용하세요.
""")

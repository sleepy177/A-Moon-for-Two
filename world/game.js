import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
const scene=new T.Scene(), camera=new T.PerspectiveCamera(54,1,.08,460)
const renderer=new T.WebGLRenderer({antialias:true})
renderer.toneMapping=T.ACESFilmicToneMapping
renderer.toneMappingExposure=.9
document.body.append(renderer.domElement)
function resize(){
 renderer.setSize(innerWidth,innerHeight)
 camera.aspect=innerWidth/innerHeight
 camera.updateProjectionMatrix()
}
window.onresize=resize
resize()
scene.background=new T.Color(0xb3d8ed)
scene.fog=new T.FogExp2(0xc7dce3,.011)
const sun=new T.DirectionalLight(0xffe0b2,2.25)
sun.position.set(-28,38,16)
scene.add(sun,new T.HemisphereLight(0xfff8ef,0x9cafb5,1.55))
async function load(data){
 const stream=new Blob([Uint8Array.from(atob(data),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))
 const {scene:model}=await new GLTFLoader().parseAsync(await new Response(stream).arrayBuffer(),'')
 scene.add(model)
 return model
}
const {hypot,round,floor}=Math
const dist=(x,y,[a,b])=>hypot(x-a,y-b)
const marks=[[-16,-17],[12,-14],[15,38],[21,61],[30,94],[40,32],[7,25]]
const paths=[...terrain.paths,[[-3,0],[3,0]]]
function ground(x,y){
 if(Math.abs(x)<6.4&&Math.abs(y)<1.6)return .09
 if(y>=78&&y<=92)return 9.77
 const a=x+64,b=y+48,i=floor(a),j=floor(b)
 const row=r=>T.MathUtils.lerp(r[i],r[i+1],a-i)
 return T.MathUtils.lerp(row(terrain.z[j]),row(terrain.z[j+1]),b-j)+
 (marks.some(m=>dist(x,y,m)<.65)?.2:.046)
}
function onTrail(x,y){
 return paths.some(line=>line.slice(1).some(([c,d],i)=>{
  const [a,b]=line[i],u=c-a,v=d-b
  const t=T.MathUtils.clamp(((x-a)*u+(y-b)*v)/(u*u+v*v),0,1)
  return hypot(x-a-t*u,y-b-t*v)<4.7
 }))
}
const pair=terrain.paths.slice(0,2).map(([[x,y]],id)=>({id,x,y,jump:0,velocity:0,step:0,stage:0}))
let focus=0,bridge=false,sky=false,stars=false,ring=0,finished=false
// Both collision and the visible deck use the same simulation clock.
let repairProgress=0,skyProgress=0
function holdingMoon(p){
 return dist(p.x,p.y,[p.id?3:-3,0])<=2.65
}
function advanceBridges(dt){
 if(bridge&&pair.every(holdingMoon))repairProgress=Math.min(1,repairProgress+dt/1.2)
 if(sky)skyProgress=Math.min(1,skyProgress+dt/6)
}
function skyLimit(){
 return skyProgress===1?97:77+14.9*skyProgress
}
const dust=new Set()
function walkable(x,y){
 if(y>skyLimit()||y>77&&Math.abs(x-30)>1.63)return false
 if(Math.abs(x)<5.85&&(Math.abs(y)>1.35||repairProgress<1&&Math.abs(x)<2.45))return false
 if(dist(x,y,[11,51])<1.16||dist(x,y,[31,96])<1.16)return false
 return onTrail(x,y)&&!obstacles.some(([a,b,r])=>hypot(x-a,y-b)<r+.23)
}
function mission(p){
 const {stage:s,id}=p
 if(finished)return ['航帆已升 · 下一站 风之海',[30,94]]
 if(s===0)return [id?'织光':'牵引',marks[id]]
 if(!bridge)return [s===1?'触月 · 修复断桥':'等另一人触月',[id?3:-3,0]]
 if(repairProgress<1){
  const hint=!holdingMoon(p)?'回到桥头牵引':!pair.every(holdingMoon)?'等待同伴回到桥头':'合力抬升石桥'
  return [hint+' '+floor(repairProgress*100)+'%',[id?3:-3,0]]
 }
 if(p.x<5.8)return ['沿桥向东走',[6,0]]
 if(s===2)return ['穿过第一道石门',[16,13]]
 if(s===3)return ['点亮露珠塔',marks[2]]
 if(!stars||ring!==3)return [id?'转动光学环 · '+ring+' 格':stars?'星刻已读 · 告知薄荷':'观察星刻',[11,51]]
 if(!sky)return ['唤醒信使 · 航路已断',marks[3]]
 return [s===4?'登帆 · 跨越光桥':'等待同伴登帆',marks[4]]
}
function interact(p){
 const [_,point]=mission(p)
 if(bridge&&repairProgress<1)return
 if(dist(p.x,p.y,point)>2.65||finished)return
 if(p.stage<2)p.stage++
 else if(bridge&&p.x>=5.8){
  if(p.stage<4)p.stage++
  else if(!stars||ring!==3){
   if(p.id)ring=(ring+1)%5
   else stars=true
  }else if(!sky)sky=true
  else p.stage=5
 }
 bridge=pair.every(q=>q.stage>=2)
 finished=pair.every(q=>q.stage===5)
}
function move(p,dx,dy,dt){
 const d=dt*5.6/Math.max(1,hypot(dx,dy))
 const x=p.x+dx*d,y=p.y+dy*d
 if(walkable(x,p.y))p.x=x
 if(walkable(p.x,y))p.y=y
 if(dx||dy){p.step+=dt*10;p.model.rotation.y=Math.atan2(-dx,dy)+Math.PI}
 p.velocity-=18*dt
 p.jump=Math.max(0,p.jump+p.velocity*dt)
 if(!p.jump)p.velocity=0
 for(let i of [5,6])if(dist(p.x,p.y,marks[i])<1.5)dust.add(i)
}
const map=document.createElement('canvas')
map.width=160
map.height=210
map.style='position:absolute;right:3%;top:5%;background:#102433b8;border-radius:10px;width:min(22vw,160px)'
document.body.append(map)
function drawMap(tx,ty){
 const c=map.getContext('2d')
 c.setTransform(1,0,0,1,0,0)
 c.clearRect(0,0,160,210)
 c.setTransform(1.38,0,0,-1.38,67,150)
 c.lineWidth=2
 c.strokeStyle='#d0bf98'
 for(const line of paths){
  c.beginPath()
  for(const [x,y] of line)c.lineTo(x,y)
  c.stroke()
 }
 function dot(x,y,color,size){
  c.beginPath();c.arc(x,y,size,0,7);c.fillStyle=color;c.fill()
 }
 for(const i of [5,6])if(!dust.has(i))dot(...marks[i],'#ffb759',2)
 dot(tx,ty,'#ffdd70',5)
 for(const p of pair)dot(p.x,p.y,p.id===focus?'white':'#50dad1',3)
}

let message='',until=0
function say(text){
 message=text
 until=performance.now()+4500
}
function activate(p){
 const prev=[p.stage,bridge,stars,ring,sky,finished]
 interact(p)
 if(finished&&!prev[5])say('两个人都登上了帆船。风海传来了求救讯号。')
 else if(sky&&!prev[4])say('守潮人　「请把月亮送回塔顶。不要让夜继续下去。」')
 else if(bridge&&!prev[1])say('雪松　「我们得把它送回去。」　·　留在桥头，合力牵引')
 else if(p.stage!==prev[0])say(['','循着月光抵达断桥','握紧月线，等另一人触月','沿花径上山，支路藏有星屑','铜环已经亮起，向北寻找观星仪','等待另一位旅人'][p.stage])
 else if(stars&&ring===3)say('校准完成　·　从仪器西侧绕行，前往北面的信使台')
}

const keys=new Set()
window.onblur=()=>keys.clear()
window.onkeyup=e=>keys.delete(e.code)
window.onkeydown=e=>{
 const k=e.code
 if(k==='Tab'||k.startsWith('Arrow'))e.preventDefault()
 if(e.repeat)return
 keys.add(k)
 if(k==='Tab')focus=1-focus
 if(k==='KeyE'||k==='Enter')activate(pair[k==='KeyE'?focus:1-focus])
 if(k==='Space'&&!pair[focus].jump)pair[focus].velocity=6
}
function ball(size,color){
 const m=new T.Mesh(new T.IcosahedronGeometry(size,1),new T.MeshBasicMaterial({color}))
 scene.add(m)
 return m
}
async function main(){
 const [garden,a,b]=await Promise.all(files.map(load))
 const part=n=>garden.getObjectByName(n)
 const lines=pair.map(p=>{
  const line=new T.Line(new T.BufferGeometry().setFromPoints([new T.Vector3(),new T.Vector3()]),new T.LineBasicMaterial({color:p.id?0x93fff1:0xffce64}))
  line.frustumCulled=false
  scene.add(line)
  return line
 })
 const dial=new T.Group()
 dial.position.set(11,ground(11,51)+2,-51)
 scene.add(dial)
 for(let i=0;i<5;i++){
  const star=ball(.085,i?0x73ffef:0xffae36)
  star.position.set(Math.sin(i*1.257)*1.2,Math.cos(i*1.257)*1.2,.32)
  dial.add(star)
 }
 const marker=ball(.19,0xffef85)
 const glints=marks.slice(5).map(()=>ball(.25,0xffc76e))
 const glyphs=[-1,0,1].map(i=>ball(.06,0xffaf36))
 for(const p of pair){
  p.model=p.id?b:a
  p.model.rotation.y=Math.PI
  p.legs=[]
  p.model.traverse(o=>{
   if(o.isBone&&o.name.startsWith('thigh'))p.legs.push([o,o.quaternion.clone()])
  })
  p.shadow=new T.Mesh(new T.CircleGeometry(.38,18),new T.MeshBasicMaterial({color:0x16222a,transparent:true,opacity:.36}))
  p.shadow.rotation.x=-Math.PI/2
  scene.add(p.shadow)
 }
 const hud=document.querySelector('aside')
 let last=performance.now()
 function frame(now){
  const dt=Math.min((now-last)/1000,.08)
  last=now
  advanceBridges(dt)
  for(const p of pair){
   const [l,r,u,d]=p.id===focus?['KeyA','KeyD','KeyW','KeyS']:['ArrowLeft','ArrowRight','ArrowUp','ArrowDown']
   const dx=keys.has(r)-keys.has(l),dy=keys.has(u)-keys.has(d)
   move(p,dx,dy,dt)
   const h=ground(p.x,p.y)
   p.shadow.position.set(p.x,h+.024,-p.y)
   p.model.position.set(p.x,h+p.jump,-p.y)
   p.legs.forEach(([leg,q],i)=>{leg.quaternion.copy(q);if(dx||dy)leg.rotateX((i?-1:1)*.44*Math.sin(p.step))})
  }
  part('Repair').visible=bridge
  part('Repair').position.y=-4*(1-repairProgress)**2
  const deck=part('Skyway')
  deck.visible=skyProgress>0
  // Blender authored the near edge at north 78.135 m, or -Z in glTF.
  deck.scale.z=skyProgress
  deck.position.z=-78.135*(1-skyProgress)
  part('Moon').position.y=.11*Math.sin(now*.002)+3*repairProgress
  dial.rotation.z=-ring*2*Math.PI/5
  for(const q of pair){
   const l=lines[q.id]
   l.visible=q.stage===2&&Math.abs(q.x)<6
   const v=l.geometry.attributes.position
   v.setXYZ(0,q.x,q.model.position.y+1.05,-q.y)
   v.setXYZ(1,0,part('Moon').position.y+1.55,0)
   v.needsUpdate=true
  }
  const p=pair[focus],{x,y}=p
  const [label,[tx,ty]]=mission(p)
  const gap=hypot(a.position.x-b.position.x,a.position.z-b.position.z)
  if(gap<.88){
   const push=(.88-gap)/2*(a.position.x<=b.position.x?1:-1)
   a.position.x-=push
   b.position.x+=push
   pair[0].shadow.position.x-=push
   pair[1].shadow.position.x+=push
  }
  const inspect=!focus&&stars&&ring!==3&&dist(x,y,[11,51])<2.7
  a.visible=!inspect
  glyphs.forEach((g,i)=>{g.visible=inspect;g.position.set(10.76+.24*i,ground(11,51)+2.12,-50.37)})
  glints.forEach((g,i)=>{const [x,y]=marks[i+5];g.visible=!dust.has(i+5);g.position.set(x,ground(x,y)+1,-y)})
  marker.visible=!inspect&&!finished
  marker.position.set(tx,ground(tx,ty)+2.6+.25*Math.sin(now*.004),-ty)
  const z=ground(x,y)
  if(finished){
   camera.position.set(30,12.2,-86)
   camera.lookAt(30,12.25,-96)
  }else if(inspect){
   camera.position.set(11,ground(11,51)+1.65,-49.28)
   camera.lookAt(11,ground(11,51)+2,-51)
  }else{
   let back=5.3
   for(const [a,b,r] of obstacles){
    const margin=r<.38?r*6:r+.32
    if(Math.abs(x-a)<margin&&y-b>0)back=Math.min(back,Math.max(1.4,y-b-margin))
   }
   camera.position.set(x,z+2.2+back*.27,back-y)
   camera.lookAt(x,z+1.15,-y-back*.32)
  }
  const near=dist(x,y,[tx,ty])<=2.65
  drawMap(tx,ty)
  const dir=(tx-x>1?'东':tx-x< -1?'西':'')+(ty-y>1?'北':ty-y< -1?'南':'')
  hud.innerHTML='<b>01　曦光花园　/　'+(focus?'薄荷':'雪松')+'</b>　星屑 '+dust.size+'/2<br>'+label+'　'+(finished?'':near?(inspect?'✦ ✦ ✦　Tab':label.startsWith('等')?'Tab':'[ E ]'):dir+' '+round(dist(x,y,[tx,ty]))+' m')
  if(bridge&&repairProgress<1)hud.innerHTML=hud.innerHTML.replace('[ E ]','')
  if(now<until)hud.innerHTML+='<br>'+message
  renderer.render(scene,camera)
  requestAnimationFrame(frame)
 }
 requestAnimationFrame(frame)
}
main()

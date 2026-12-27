// Exercise the same motion and puzzle functions without a WebGL context.
const fs=require('fs'), assert=require('assert')
const root=process.env.WORLD||'/workspace/World'
const src=fs.readFileSync('game.js','utf8')
const run=new Function('terrain','obstacles','T','assert',src.slice(src.indexOf('const {hypot'),src.indexOf('const map='))+`
function go(p,x,y){
 for(let i=0;i<500&&dist(p.x,p.y,[x,y])>.13;i++){
  const d=dist(p.x,p.y,[x,y])
  advanceBridges(.02)
  move(p,(x-p.x)/d,(y-p.y)/d,.02)
 }
 assert(dist(p.x,p.y,[x,y])<.15,JSON.stringify([p.x,p.y,x,y]))
}
assert(!walkable(0,0)&&!walkable(30,82))
for(const p of pair){
 p.model={rotation:{}}
 for(const pt of paths[p.id].slice(1)){
  go(p,...pt)
  if(pt[1]===0||pt[1]===marks[p.id][1])interact(p)
 }
}
assert(bridge)
assert(!walkable(0,0))
advanceBridges(.6)
const west=pair[0].x
pair[0].x=-7
advanceBridges(2)
assert(repairProgress===.5&&!walkable(0,0))
pair[0].x=west
advanceBridges(.61)
assert(walkable(0,0))
for(const p of pair){
 for(const pt of paths[2].slice(0,7)){
  go(p,...pt)
  if(pt[1]===13||pt[1]===38)interact(p)
  if(pt[1]===13&&p.id===0){
   for(const q of paths[4].slice(1))go(p,...q)
   for(const q of paths[4].slice(0,-1).reverse())go(p,...q)
  }
  if(pt[1]===13)go(p,17,15)
  if(pt[1]===24&&p.id===1){
   for(const q of paths[3].slice(1))go(p,...q)
   for(const q of paths[3].slice(0,-1).reverse())go(p,...q)
  }
 }
 go(p,10+p.id*2,49.5)
 interact(p)
}
assert(stars&&ring===1&&!sky)
interact(pair[1]);interact(pair[1])
for(const p of pair){
 go(p,9.4,49.5);go(p,9.4,52.5);go(p,11,53)
 for(const pt of paths[2].slice(9)){
  go(p,...pt)
  if(pt[1]===61||pt[1]===94)interact(p)
  if(pt[1]===61&&p.id===0){
   assert(sky&&!walkable(30,82))
   advanceBridges(3)
   assert(walkable(30,82)&&!walkable(30,89))
  }
 }
}
assert(sky&&finished&&dust.size===2)
return {bridge,stars,ring,sky,finished,starsCollected:dust.size}
`)
console.log(run(require(root+'/game/terrain.json'),require(root+'/game/collision.json'),{MathUtils:{clamp:(x,a,b)=>Math.max(a,Math.min(b,x))}},assert))

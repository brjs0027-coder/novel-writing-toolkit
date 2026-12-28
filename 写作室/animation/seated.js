// A seated rig has a fixed desk and level shoulders. Only the writing hand,
// forearm, bangs and head inherit the short stroke or page-turn motion.
import {Bone,Skeleton,SkinnedMesh,BufferGeometry,Float32BufferAttribute,Uint16BufferAttribute,MeshBasicMaterial,DoubleSide,SRGBColorSpace,CanvasTexture,Vector3 as V,MathUtils,LinearFilter} from 'three'
import {bind} from './rig.js'
const {sin,cos,PI}=Math,S=MathUtils.smoothstep
// Match the standing eye span in world coordinates. Keep desk feet on the same ground line.
const unit=.70, zoom=1.03
export function study(k,atlas){
 const cx=[774,1246,294][k],px=[743,1215,278][k]-cx
 let tipX=0,tipY=0,flip=0,head=0
 function build(_,row,nx,ny){
  const read=row===1, paper=document.createElement('canvas')
  paper.width=450;paper.height=512
  const ink=paper.getContext('2d')
  ink.drawImage(atlas,cx-225,512*row,450,512,0,0,450,512)
  const texture=new CanvasTexture(paper)
  texture.flipY=false;texture.colorSpace=SRGBColorSpace;texture.generateMipmaps=false;texture.minFilter=LinearFilter
  const bones=[],nodes={},rest={}
  function bone(name,parent,x,y,z){
   const obj=new Bone(),p=new V(x*unit,369+(y-507)*unit,z||0)
   obj.name=name;obj.position.copy(p);rest[name]=p.clone()
   if(parent){nodes[parent].add(obj);obj.position.sub(rest[parent])}
   nodes[name]=obj;bones.push(obj)
  }
  bone('desk',null,0,449)
  bone('head','desk',0,282,1)
  bone('left','head',-128,168)
  bone('right','head',128,168)
  bone('wrist','desk',-85,379,3)
  bone('grip','desk',110,387,2)
  bone('earL','head',-103,91)
  bone('earR','head',103,91)
  const iris=[[-35,46],[-43,39],[-32,51]][k]
  bone('eyeL','head',iris[0],234,20);bone('eyeR','head',iris[1],234,20)
  const pts=[],uv=[],idx=[],weights=[],tri=[]
  for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){
   const x=450*i/nx-225,y=512*j/ny,a=Math.abs(x)
   const h=(1-S(y,252,315))*(1-S(a,135,182)*S(y,172,319))
   const tip=!read?(1-S(Math.abs(x-px+.46*(406-y)),10,29))*S(y,297,320)*(1-S(y,406,429)):0
   const grip=read?(1-S(Math.hypot(x+107,y-385),13,40)):Math.max(tip,(1-S(Math.hypot(x+58,y-374),27,60))*(1-S(y,392,410)))
   const hair=S(a,115,174)*S(y,125,245)*(1-S(y,314,390))
   const ear=k===2?S(a,58,116)*(1-S(y,70,142)):0
   const face=21*h*Math.max(0,1-(x/136)**2-((y-196)/107)**2)
   pts.push(unit*x,369+unit*(y-507),face-6*hair+4*grip)
   uv.push(i/nx,j/ny)
   let remaining=1,parts=[]
   function share(n,w){const v=w*remaining;if(v>.00001){parts.push([n,v]);remaining-=v}}
   const irisX=iris[x<0?0:1],irisY=(read?229:234)-(k===1?3:0)
   share(x<0?8:9,(1-S(Math.hypot((x-irisX)*.91,(y-irisY)*1.29),10,22))*.93)
   share(4,grip);share(5,read?1-S(Math.hypot(x-107,y-387),13,43):0)
   share(x<0?6:7,ear);share(x<0?2:3,hair*.8);share(1,h);share(0,1)
   parts.sort((a,b)=>b[1]-a[1]);parts=parts.slice(0,4)
   const total=parts.reduce((v,p)=>v+p[1],0)
   for(let n=0;n<4;n++){idx.push(parts[n]?.[0]||0);weights.push((parts[n]?.[1]||0)/total)}
   if(i<nx&&j<ny){let n=j*(nx+1)+i;tri.push(n,n+1,n+nx+1,n+1,n+nx+2,n+nx+1)}
  }
  const geo=new BufferGeometry()
  for(let [key,data,n] of [['position',pts,3],['uv',uv,2],['skinWeight',weights,4]])geo.setAttribute(key,new Float32BufferAttribute(data,n))
  geo.setAttribute('skinIndex',new Uint16BufferAttribute(idx,4));geo.setIndex(tri)
  const mesh=new SkinnedMesh(geo,new MeshBasicMaterial({map:texture,side:DoubleSide,transparent:true,depthWrite:false,depthTest:false}))
  mesh.material.forceSinglePass=true;mesh.frustumCulled=false;mesh.add(nodes.desk)
  const skeleton=new Skeleton(bones);mesh.bind(skeleton)
  function pose({t,age,mx,my,pat}){
   const phase=age*(.51+.015*k)%1,f=S(phase,0,.81)-S(phase,.81,1)
   const lifting=sin(PI*S(phase,.81,1)),stroke=1-lifting
   const page=(age+.22*k)%3.6
   flip=read?S(page,.64,1.73):0
   const turn=sin(PI*flip)
   const dx=read?-1.7*turn:-14+27*f+1.1*stroke*sin(31*age)
   const dy=read?-1.5*turn:1.9*stroke*sin(25*age)+.7*cos(47*age)-6*lifting
   tipX=256+(px+dx)*unit*zoom;tipY=540+(407+dy-507)*unit*zoom
   nodes.wrist.position.x=rest.wrist.x+dx*unit
   nodes.wrist.position.y=rest.wrist.y-rest.desk.y+dy*unit
   nodes.wrist.rotation.z=read?0:.024*sin(age*14)*stroke+.052*lifting
   nodes.grip.position.y=rest.grip.y-rest.desk.y-1.4*turn
   head=1.6*sin(t*2.42)+1.8*(read?-turn:f)-4*pat
   for(const name of ['eyeL','eyeR']){
    nodes[name].position.x=rest[name].x+(read?1.36*sin(age*2.5):.88*(f-.7))+.8*mx
    nodes[name].position.y=rest[name].y-rest.head.y+1.26-.72*turn-.94*pat
   }
   nodes.head.position.y=rest.head.y-rest.desk.y+head*unit
   nodes.head.rotation.set(.036*sin(2.42*t)+.023*my,.035*mx+.038*(read?sin(age*3.2):f-.5),.012*sin(age*2.7+k)+.034*pat,'ZXY')
   nodes.left.rotation.z=.012*sin(2.2*t)
   nodes.right.rotation.z=-.013*cos(2.2*t)
   const twitch=.094*Math.exp(-(((age%4-2.5)/.13)**2))
   nodes.earL.rotation.z=twitch;nodes.earR.rotation.z=-twitch
   mesh.updateMatrixWorld(true);skeleton.update()
  }
  return {mesh,pose,face(){},texImg:paper}
 }
 const rig=bind(null,true,build)
 function pageTurn(g){
  if(flip<=0||flip>=1)return
  const a=flip*PI,h=sin(a),x=76*cos(a),lift=48*h
  g.save();g.translate([1,4,9][k],365)
  g.globalAlpha=S(h,0,.2)
  g.lineJoin='round';g.lineWidth=1.6;g.strokeStyle='#b67c57'
  const p=new Path2D()
  p.moveTo(0,0);p.quadraticCurveTo(x*.48,-18-lift*.77,x,-40-lift)
  p.lineTo(x-8*h,-28-lift)
  p.quadraticCurveTo(x*.51+21*h,-18-lift*.34,0,0)
  g.fillStyle=flip<.5?'#fff8df':'#ffefd5';g.fill(p);g.stroke(p);g.restore()
 }
 function draw(g,state){
  rig.pose(state.read?1:0,state)
  g.save();g.translate(256,540);g.scale(zoom,zoom);g.translate(-360,-369)
  rig.paint(g)
  g.restore()
  if(state.read){
   g.save();g.translate(256,540);g.scale(unit*zoom,unit*zoom);g.translate(0,-507);pageTurn(g);g.restore()
  }
 }
 return {draw,frame:()=>({tipX,tipY,flip,head,backend:rig.backend()})}
}

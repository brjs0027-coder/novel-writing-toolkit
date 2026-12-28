import {Bone,Skeleton,SkinnedMesh,BufferGeometry,Float32BufferAttribute,Uint16BufferAttribute,Scene,MeshBasicMaterial,DoubleSide,SRGBColorSpace,CanvasTexture,WebGLRenderer,OrthographicCamera,Vector3 as V,Quaternion,MathUtils,Group,LinearFilter} from 'three'
import {VRMHumanBoneParentMap,VRMHumanoid} from '@pixiv/three-vrm-core'
const {smoothstep:S,clamp}=MathUtils
const sideNames=['right','left'] // the subject faces the reader
// The neck, jaw, shoulder and sleeve all share a single surface. Depth is positive towards the reader.
// Positions in the atlas are tip of chin, mouth, ear pivot, neck base and sleeve landmarks.
const atlas=[
 {rect:[641,1397],boundary:'M650 0H1387L1378 570L1392 635L1375 785H650L637 690L661 581Z',cx:1039,chin:[1029,337],mouth:[1017,296],pivot:[998,253],neck:[1038,375],shoulders:[[879,395],[1195,416]],elbows:[[814,755],[1221,755]],top:21,angle:.138},
 {rect:[1372,2003],boundary:'M1388 0H2003V785H1378L1395 637L1380 567Z',cx:1712,chin:[1711,343],mouth:[1698,302],pivot:[1670,247],neck:[1726,381],shoulders:[[1557,403],[1893,418]],elbows:[[1514,750],[1910,755]],top:18,angle:.222},
 {rect:[0,668],boundary:'M0 0H649L655 581L634 691L649 785H0Z',cx:342,chin:[361,396],mouth:[345,349],pivot:[327,283],neck:[350,427],shoulders:[[194,420],[493,454]],elbows:[[165,751],[509,753]],top:16,angle:.266}
]
const clubAtlas=[
 {rect:[659,1374],boundary:'M658 0H1374V780H658Z',cx:1034,chin:[1051,441],mouth:[1042,388],pivot:[1026,318],neck:[1056,501],shoulders:[[916,503],[1176,504]],elbows:[[847,753],[1221,753]],top:21,angle:.095},
 {rect:[1374,2022],boundary:'M1374 0H2022V778H1374Z',cx:1716,chin:[1730,442],mouth:[1717,387],pivot:[1700,317],neck:[1727,488],shoulders:[[1582,492],[1863,503]],elbows:[[1568,754],[1905,754]],top:9,angle:.11},
 {rect:[0,659],boundary:'M0 0H659V778H0Z',cx:365,chin:[367,456],mouth:[358,401],pivot:[343,327],neck:[367,506],shoulders:[[227,519],[508,523]],elbows:[[185,754],[535,754]],top:20,angle:.177}
]
function createPuppet(img,k,nx,ny,club) {
 const desc=(club?clubAtlas:atlas)[k], [u0,u1]=desc.rect,h=777,w=u1-u0,scale=(353-desc.top)/h
 const stage=(x,y,z=0)=>new V((x-desc.cx)*scale,desc.top+y*scale,z)
 const texImg=document.createElement('canvas')
 texImg.width=w;texImg.height=h
 const c=texImg.getContext('2d',{willReadFrequently:true})
 c.translate(-u0,0)
 function compose(){
  c.save();c.clip(new Path2D(desc.boundary));c.drawImage(img,0,0);c.restore()
 // Fade the hard crop of the waist behind the back edge of the writing surface.
 c.globalCompositeOperation='destination-out'
 let edge=c.createLinearGradient(0,club?729:699,0,774)
 edge.addColorStop(0,'#0000');edge.addColorStop(.91,'#000')
 c.fillStyle=edge;c.fillRect(u0,698,w,85)
 c.globalCompositeOperation='source-over'
 }
 compose()
 // A cold embedded browser can defer the first atlas transfer. Validate an opaque
 // spot in the bodice, outside the animated facial region, and retry on the next frame.
 const hasTorso=()=>c.getImageData(desc.cx-u0,610,1,1).data[3]>50
 let ready=hasTorso()
 const texture=new CanvasTexture(texImg)
 texture.flipY=false;texture.colorSpace=SRGBColorSpace;texture.generateMipmaps=false;texture.minFilter=LinearFilter
 const mount=new Group(),nodes={},human={},list=[],index={},rest={}
 function bone(id,v,customParent){
  const b=new Bone(),parent=customParent||VRMHumanBoneParentMap[id]
  b.name=id;nodes[id]=b;index[id]=list.length;list.push(b);rest[id]=v
  b.position.copy(v)
  if(nodes[parent]){nodes[parent].add(b);b.position.sub(rest[parent])}
  else mount.add(b)
  if(!customParent)human[id]={node:b}
 }
 bone('hips',new V(0,349,0));bone('spine',new V(0,302,0));bone('chest',new V(0,254,0))
 const neck=stage(...desc.neck)
 bone('upperChest',new V(0,neck.y+26,0))
 bone('neck',neck)
 bone('head',stage(...desc.pivot,4))
 // Both elbows project forward onto the desktop. Treating them as if they
 // were in the plane of the chest foreshortens the arm on large-head poses.
 const elbowDepth=club?115:101
 const arms=[]
 sideNames.forEach((side,i)=>{
  const sign=i?1:-1
  bone(side+'Shoulder',new V(sign*22,neck.y+6,0))
  bone(side+'UpperArm',stage(...desc.shoulders[i]))
  bone(side+'LowerArm',stage(...desc.elbows[i],elbowDepth))
  bone(side+'Hand',rest[side+'LowerArm'].clone().add(new V(150,0,0)))
  const upper=nodes[side+'UpperArm'],elbow=nodes[side+'LowerArm'],wrist=nodes[side+'Hand']
  arms.push({upper,elbow,wrist,arm:elbow.position.clone(),reach:wrist.position.length()})
  bone('temple'+i,stage(desc.pivot[0]+sign*142,desc.pivot[1]-25),'head')
  if(k===2)bone('ear'+i,stage(...(club?(i?[437,151]:[154,174]):(i?[383,120]:[166,161]))),'head')
 })
 mount.updateMatrixWorld(true)
 const humanoid=new VRMHumanoid(human)
 const skeleton=new Skeleton(list)
 const pos=[],coords=[],keys=[],weights=[],indices=[]
 const surface=(x,y)=>{
  const p=stage(x,y),i=p.x<0?0:1
  const s=sideNames[i],l=desc.shoulders[i],e=desc.elbows[i]
  const ty=clamp((y-l[1])/(e[1]-l[1]),0,1)
  const armX=l[0]+(e[0]-l[0])*ty
  const hairX=Math.abs(x-desc.pivot[0])
  const radius=Math.hypot((x-desc.pivot[0])/183,(y-desc.pivot[1])/230)
  // Follow the jaw, not a horizontal cut through the shoulders. The old
  // side-hair mask extended to the biceps and lifted each sleeve with every nod.
  const lateral=S(Math.abs(x-desc.chin[0]),30,Math.max(120,Math.abs(l[0]-desc.chin[0])))
  // Give the outer locks a longer transition so a tilted head cannot fold
  // the hair over a fixed shoulder, particularly during the cat-ear wave.
  const jaw=desc.chin[1]-3-lateral*(desc.chin[1]-desc.pivot[1])*.86-185*S(hairX,110,326)
  const fadeTo=(1-lateral)*(desc.neck[1]+5)+lateral*(l[1]-31)
  const head=1-S(y,jaw,Math.max(jaw+52,fadeTo))
  const cranium=1-S(hairX,138,192)
  const ear=k===2?(1-S(y,i?66:96,i?155:193))*S(hairX,43,123):0
  const sideLock=S(hairX,148,213)*S(y,desc.pivot[1]-89,desc.pivot[1]+70)
  // All vertices lateral to the sleeve's centre travel with it. Fading the outer
  // weights back into the trunk would double the surface back across the seam.
  const armWidth=Math.abs(armX-desc.cx)*scale
  const inner=club?.55:k===2?.78:.65
  const upper=S(y,l[1]-5,l[1]+(club?149:181))*S(Math.abs(p.x),armWidth*inner,armWidth*1.095)
  const collar=1-S(y,desc.neck[1]-12,desc.neck[1]+66)
  const chest=1-S(y,desc.neck[1]+65,671)
  const clavic=collar*S(Math.abs(p.x),11,40)
  // Sculpt the nose, brow and cheek in depth. A real pitch rotation changes gaze before the chin.
  const dome=clamp(1-radius*radius,0,1)
  const brow=6*Math.exp(-(((x-desc.chin[0]+18)/52)**2+((y-desc.chin[1]+71)/64)**2))
  const faceZ=cranium*(28*dome+brow)
  p.z=head*faceZ+(1-head)*(clavic*2+upper*ty*elbowDepth+(1-upper)*chest*10)
  const entries=[]
  function weight(name,value){if(value>0.00001)entries.push([index[name],value])}
  const skull=head*(1-ear)
  if(k===2)weight('ear'+i,ear*head)
  weight('head',skull*(1-sideLock));weight('temple'+i,skull*sideLock)
  const body=1-head,center=body*(1-upper)
  weight(s+'UpperArm',body*upper)
  weight('neck',center*(collar-clavic))
  weight(s+'Shoulder',center*clavic)
  weight('upperChest',center*(1-collar)*chest)
  weight('chest',center*(1-collar)*(1-chest)*(1-S(y,club?580:564,737)))
  weight('spine',center*(1-collar)*(1-chest)*S(y,club?580:564,737))
  const best=entries.sort((a,b)=>b[1]-a[1]).slice(0,4)
  const sum=best.reduce((a,b)=>a+b[1],0)
  for(let j=0;j<4;j++){keys.push(best[j]?.[0]||0);weights.push((best[j]?.[1]||0)/sum)}
  return p
 }
 for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){
  const x=u0+w*i/nx,y=h*j/ny
  pos.push(...surface(x,y).toArray());coords.push(i/nx,j/ny)
  if(i<nx&&j<ny){let a=i+j*(nx+1),b=a+nx+1;indices.push(a,a+1,b,a+1,b+1,b)}
 }
 const geo=new BufferGeometry()
 geo.setAttribute('position',new Float32BufferAttribute(pos,3))
 geo.setAttribute('skinIndex',new Uint16BufferAttribute(keys,4))
 geo.setAttribute('skinWeight',new Float32BufferAttribute(weights,4))
 geo.setAttribute('uv',new Float32BufferAttribute(coords,2));geo.setIndex(indices)
 const mat=new MeshBasicMaterial({map:texture,transparent:true,side:DoubleSide,depthTest:false,depthWrite:false})
 mat.forceSinglePass=true
 const mesh=new SkinnedMesh(geo,mat)
 mesh.add(mount);mesh.frustumCulled=false;mesh.bind(skeleton)
 // Barycentric evaluation retains accurate contacts on either renderer, including at triangle edges.
 function point([x,y]){
  let a=(x-u0)*nx/w,b=y*ny/h,i=Math.floor(a),j=Math.floor(b),v=a-i,u=b-j
  let A=i+j*(nx+1),B=A+nx+1
  let tris=v+u<1?[[A,1-u-v],[A+1,v],[B,u]]:[[B+1,v+u-1],[A+1,1-u],[B,1-v]]
  let p=new V(360,0,0)
  for(const [id,w] of tris)p.addScaledVector(mesh.getVertexPosition(id,new V()),w)
  return p
 }
 const tilt=(name,x,y,z)=>humanoid.getNormalizedBoneNode(name).rotation.set(x,y,z,'ZXY')
 let penWeight=0,pageWeight=0
 function pose(p){
  const {t,bend,write,shift,roll,look,sip,think,nap,smile,gaze,grab,wave,greet,lag,flick}=p
  penWeight=clamp(write,0,1);pageWeight=clamp(grab,0,1)
  const breathe=Math.sin([1.29,1.54,1.74][k]*t+[0,2.38,4.53][k])
  const z=roll*(club?(k===2?.91:.74):.73)+shift*.018
  const slant=.0015*breathe-.004*write+.003*grab
  const pitch=-(club?.36:.42)*bend-.046*nap+.036*smile-.003*look
  // With both elbows resting on a table, the upper torso stays put. Transfer
  // the lean into the neck and head instead of bouncing the whole skeleton.
  mount.position.set(shift*.48,.42*breathe+.65*bend-.22*greet,0)
  tilt('spine',pitch*.075,0,slant+.009*z)
  tilt('chest',pitch*.052,gaze*.004,.012*z)
  tilt('upperChest',pitch*.038,gaze*.005,.017*z)
  tilt('neck',pitch*.34,.014*look,.29*z+desc.angle*.21)
  tilt('head',pitch*.52,.071*look+.058*gaze,.58*z+desc.angle*.79-.055*sip+[.05,.07,-.115][k])
  tilt('rightShoulder',0,0,.009*write+.007*think+.017*wave)
  tilt('leftShoulder',0,0,-.012*grab-.014*sip)
  humanoid.update()
  // Bow at the neck while the forearms stay supported by the table.
  nodes.head.position.y=rest.head.y-rest.neck.y+(club?5:3)*bend
  for(let i=0;i<2;i++){
   nodes['temple'+i].rotation.z=lag*.94+.016*Math.sin(t*1.81+i)
   if(k===2)nodes['ear'+i].rotation.z=(i?1:-1)*(.164*flick+.041*Math.sin(t*2+i)+.082*greet)
  }
  mount.updateMatrixWorld(true)
  const peaks=club?[[[866,8],[1052,1]],[[1649,42],[1732,46]],[[99,82],[479,31],[305,9]]][k]:[[[859,8],[985,1]],[[1649,22],[1702,27]],[[109,79],[427,18],[259,8]]][k]
  return {chin:point(desc.chin),mouth:point(desc.mouth),clearance:Math.min(...peaks.map(p=>point(p).y)),neck:nodes.neck.getWorldPosition(new V())}
 }
 function hands(plans){
  const result=[]
  for(let i=0;i<2;i++){
   const {upper,elbow,wrist,arm,reach}=arms[i],h=plans[i]
   const at=upper.getWorldPosition(new V()),L=arm.length()
   // Rest the pen-side elbow outside the page, even during the return stroke.
   // Otherwise the wrist crosses directly over its elbow and the sleeve flips.
   const ex=i?h.ex+17*pageWeight:h.ex+penWeight*(193+Math.max(0,h.x-228)*.27-h.ex)
   const ey=i?h.ey+9*pageWeight:h.ey
   const side=i?1:-1
   const overlap=Math.max(0,34-side*(ex-h.x))
   const tuck=(1-S(Math.abs(h.ey-h.y),17,55))*overlap*(i?.65:.6)
   const target=new V(ex+side*tuck-360-at.x,ey-at.y,0)
   if(target.length()>L-2)target.setLength(L-2)
   target.z=Math.sqrt(Math.max(0,L**2-target.lengthSq()))
   const q=upper.parent.getWorldQuaternion(new Quaternion()).invert()
   upper.quaternion.setFromUnitVectors(arm.clone().normalize(),target.normalize().applyQuaternion(q))
   upper.updateMatrixWorld(true)
   const joint=elbow.getWorldPosition(new V())
   const dir=new V(h.x-360-joint.x,h.y-joint.y,0)
   if(dir.length()>reach-.05)dir.setLength(reach-.05)
   dir.z=Math.sqrt(Math.max(0,reach**2-dir.lengthSq()))
   const local=dir.clone().normalize().applyQuaternion(upper.getWorldQuaternion(new Quaternion()).invert())
   elbow.quaternion.setFromUnitVectors(new V(1,0,0),local)
   elbow.updateMatrixWorld(true)
   const p=wrist.getWorldPosition(new V())
   const [sx,sy]=desc.shoulders[i]
   const shoulderTopY=point([sx,sy-14/scale]).y
   result.push({shoulderX:at.x+360,shoulderY:at.y,shoulderTopY,x:joint.x+360,y:joint.y,u:p.x+360,v:p.y,z:dir.z,L:joint.distanceTo(p),U:joint.distanceTo(at),miss:Math.hypot(p.x+360-h.x,p.y-h.y),hand:h.id})
  }
  skeleton.update()
  return result
 }
 // The facial overlay is drawn on the same UVs as the cheeks, never on a separate moving plane.
 function face(paint){
  if(!ready){compose();ready=hasTorso()}
  const x=desc.pivot[0]-180,y=desc.pivot[1]-104
  c.save();c.clearRect(x,y,360,258);c.drawImage(img,x,y,360,258,x,y,360,258)
  paint(c);c.restore();texture.needsUpdate=true
 }
 return {mesh,pose,hands,face,texImg}
}
export function bind(costume,club=false,createRig=createPuppet){
 const scene=new Scene(),camera=new OrthographicCamera(-229,229,0,381,1,2000)
 camera.position.set(0,0,800)
 let renderer=null,lost=false,active=null,cache=[],joints=[]
 const target=document.createElement('canvas')
 try{
  const gl=target.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:true})
  if(gl){
   renderer=new WebGLRenderer({canvas:target,context:gl,alpha:true,antialias:true})
   renderer.setClearColor(0x000000,0);renderer.setSize(687,572,false)
   target.addEventListener('webglcontextlost',e=>{lost=true;e.preventDefault()})
   target.addEventListener('webglcontextrestored',()=>lost=false)
  }
 }catch{renderer=null}
 const nx=48,ny=60
 function pose(k,p){
  if(!cache[k])cache[k]=createRig(costume,k,nx,ny,club)
  if(active!==cache[k]){
   if(active)scene.remove(active.mesh)
   active=cache[k];scene.add(active.mesh)
  }
  return active.pose(p)
 }
 // Canvas fallback samples the same skinned geometry on a reduced lattice.
 function software(g){
  const mesh=active.mesh,img=active.texImg,uv=mesh.geometry.attributes.uv
  const pts=[],pt=new V(),stride=nx+1
  for(let j=0;j<=ny;j+=3)for(let i=0;i<=nx;i+=3){
   const index=i+j*stride
   mesh.getVertexPosition(index,pt)
   pts.push([pt.x+360,pt.y,uv.getX(index)*img.width,uv.getY(index)*img.height])
  }
  function tri(A,B,C){
   const [x,y,u,v]=A,dx=B[0]-x,dy=B[1]-y,du=B[2]-u,dv=B[3]-v
   const ax=C[0]-x,ay=C[1]-y,au=C[2]-u,av=C[3]-v,F=du*av-au*dv
   const m=(dx*av-ax*dv)/F,n=(dy*av-ay*dv)/F,p=(ax*du-dx*au)/F,q=(ay*du-dy*au)/F
   g.save();g.translate(x,y);g.beginPath();g.moveTo(-.024*(dx+ax),-.024*(dy+ay));g.lineTo(dx*1.049-.024*ax,dy*1.049-.024*ay);g.lineTo(ax*1.049-.024*dx,ay*1.049-.024*dy);g.closePath();g.clip()
   g.transform(m,n,p,q,0,0);g.drawImage(img,-u,-v);g.restore()
  }
  for(let j=0;j<ny/3;j++)for(let i=0;i<nx/3;i++){
   const a=j*(nx/3+1)+i,b=a+nx/3+1
   tri(pts[a],pts[a+1],pts[b]);tri(pts[b+1],pts[b],pts[a+1])
  }
 }
 function paint(g,face){
  active.face(face)
  if(!renderer||lost)software(g)
  else{renderer.render(scene,camera);g.drawImage(target,131,0,458,381)}
  active.foreground?.(g)
 }
 return {pose,solve:plans=>joints=active.hands(plans),paint,backend:()=>renderer&&!lost?'vrm-webgl2':'vrm-canvas',joints:()=>joints}
}

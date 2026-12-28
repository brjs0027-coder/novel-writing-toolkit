// Pose atlases are skinned to an articulated figure. Feet support the body;
// hair, ears and the tip of the dragon tail trail the head independently.
import {Bone,Skeleton,SkinnedMesh,BufferGeometry,Float32BufferAttribute,Uint16BufferAttribute,MeshBasicMaterial,DoubleSide,SRGBColorSpace,CanvasTexture,Vector3 as V,MathUtils,LinearFilter} from 'three'
import {bind} from './rig.js'
import {buildGreeting} from './greeting.js'
const S=MathUtils.smoothstep, sin=Math.sin,cos=Math.cos
import {lowerLids} from './eyelids.js'
export function bindDoll(k,images){
 const build=(_,row,nx,ny)=>{
  const hello=row===4,held=row===5,seated=row===2||row===3, wink=row===1, sleep=row===2,snack=row===3
  const src=images[hello||held?2:wink||snack?1:0],x0=[418,838,0][k], y0=seated?687:held?669:0
  const width=[420,416,418][k], height=seated?567:hello?668:held?580:685
  const center=(sleep?[631,1041,229]:snack?[631,1040,228]:held?[634,1035,234]:[637,1049,227])[k]-x0
  const picture=document.createElement('canvas')
  picture.width=width;picture.height=height
  const ink=picture.getContext('2d')
  ink.drawImage(src,x0,y0,width,height,0,0,width,height)
  const palm=hello?buildGreeting(k,images,ink,x0):null
  const texture=new CanvasTexture(picture)
  texture.flipY=false;texture.colorSpace=SRGBColorSpace;texture.generateMipmaps=false;texture.minFilter=LinearFilter
  const scale=sleep?[.485,.499,.505][k]:snack?[.492,.488,.495][k]:held?.55:wink?.52:.526
  const at=(x,y,z=0)=>new V((x-center)*scale,368+(y-(seated?(snack?563:541):held?630:wink||hello?664:676))*scale,z)
  const bones=[],idx={},nodes={},rest={}
  function bone(name,parent,x,y,z=0){
   let b=new Bone(),p=at(x,y,z);b.name=name;idx[name]=bones.length
   rest[name]=p.clone();b.position.copy(p)
   if(parent){nodes[parent].add(b);b.position.sub(rest[parent])}
   bones.push(b);nodes[name]=b
  }
  bone('hips',null,center,490)
  bone('chest','hips',center,429)
  bone('head','chest',center,seated?268:282,6)
  bone('tail','hips',center+100,519)
  bone('pillow','chest',center,365,7)
  for(let i=0;i<2;i++){
   let sign=i?1:-1
   bone('hair'+i,'head',center+126*sign,195)
   bone('ear'+i,'head',center+82*sign,100)
   bone('foot'+i,'hips',center+42*sign,540)
   bone('hand'+i,'chest',center+52*sign,hello?337:wink?310:346)
  }
  if(palm)bone('palm','chest',...palm.wrist,18)
  const points=[],uv=[],indexes=[],ws=[],tri=[]
  for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){
   const x=width*i/nx,y=height*j/ny,h=x-center,a=Math.abs(h),side=h>0?1:0
   const skull=1-S(y,seated?215:253,seated?305:339)
   const hair=S(a,91,153)*S(y,122,248)*(1-S(y,455,566))
   const ear=k===2?S(a,39,90)*(1-S(y,65,154)):0
   const tail=k===0?S(h,94,144)*S(y,465,553):0
   const hand=hello?0:seated?(snack?1-S(a,51,104):0)*S(y,212,285)*(1-S(y,348,412)):
      (wink&&k===2?S(a,50,103)*S(y,150,228):S(y,295,395)*S(a,1,30))*(1-S(y,430,500))
   // The sole stays on the ground when the hip sinks. Spread the bend
   // across hip, knee and ankle, keeping the head and chest rigid.
   const foot=S(y,held?391:seated?302:430,held?458:seated?519:640)*(1-tail)
   let v=at(x,y,skull*Math.max(0,1-(h/130)**2-((y-183)/122)**2)*22-5*hair)
   points.push(...v.toArray());uv.push(i/nx,j/ny)
   const weights=[]
   let rem=1
   function share(name,q){
    const w=q*rem;if(w>.0001){weights.push([idx[name],w]);rem-=w}
   }
   share('tail',tail);share('ear'+side,ear);share('hair'+side,hair*.86)
   share(seated?'pillow':'hand'+side,hand)
   share('head',skull);share('foot'+side,foot)
   share('chest',1-S(y,423,512));share('hips',1)
   const pick=weights.sort((a,b)=>b[1]-a[1]).slice(0,4),total=pick.reduce((s,p)=>s+p[1],0)
   for(let n=0;n<4;n++){indexes.push(pick[n]?.[0]||0);ws.push((pick[n]?.[1]||0)/total)}
   if(i<nx&&j<ny){let n=j*(nx+1)+i;tri.push(n,n+1,n+nx+1,n+1,n+nx+2,n+nx+1)}
  }
  const geo=new BufferGeometry()
  for(const [name,data,size] of [['position',points,3],['skinWeight',ws,4],['uv',uv,2]])
   geo.setAttribute(name,new Float32BufferAttribute(data,size))
  geo.setAttribute('skinIndex',new Uint16BufferAttribute(indexes,4));geo.setIndex(tri)
  const mesh=new SkinnedMesh(geo,new MeshBasicMaterial({map:texture,side:DoubleSide,transparent:true,depthWrite:false,depthTest:false}))
  mesh.material.forceSinglePass=true;mesh.add(nodes.hips);mesh.frustumCulled=false
  const skeleton=new Skeleton(bones);mesh.bind(skeleton)

  let blink=0,lastBlink=0,separatePalm=false
  function pose(p){
   separatePalm=!!p.separatePalm
   const {t,age,kind,mx,my}=p,drag=kind==='drag'
   // The Windows idle loop is 36 samples at 12 Hz. All standing joints
   // repeat at exactly that boundary. Pin the neck and shoulders vertically.
   const standing=row===0||hello
   const down=(p.drop||0)/1.405
   nodes.hips.position.y=rest.hips.y+down
   const phase=t*(2*Math.PI/3)
   const slow=sin(t*(sleep?1.74:2.31)+k),breathe=standing||wink?0:slow*.58
   const hop=wink?(p.arc||0):0
   const nibble=snack?Math.pow(Math.max(0,sin(age*5.2)),2):0
   // Pose from a planted skeleton. The gaze leads, then the head, then
   // the loose locks and the tip of the tail; no lift on the shoulders.
   const curiosity=kind==='wonder',content=kind==='savor',side=k===1?-1:1
   const smooth=(v)=>S(v,.13,.87)*(1-S(v,1.97,2.82))
   const look=curiosity?smooth(age):0,breath=content?smooth(age-.04):0
   const tilt=side*(look*(.076+.026*sin(age*2.3))-breath*.061)
   const lag=(curiosity||content)?side*smooth(age-.07)*sin(age*4.35-.68):0
   const nod=(kind==='think'?.085:kind==='pet'?-.012:0)+tilt
   const tip=standing?.023*sin(phase+k*.8)+mx*.032+nod:drag?.048*sin(age*5):.037*sin(t*1.72+k*.8)+mx*.05+nod+hop*.013
   nodes.chest.position.y=rest.chest.y-rest.hips.y+breathe
   nodes.chest.rotation.z=standing||wink?0:tip*(seated?.12:.23)
   const tuck=sleep?.085*S(-down,0,42):standing&&p.sleepTurn?-.088*S(down,0,43):0
   nodes.head.rotation.set(standing?.061*breath+.047*look*cos(age*1.08):-.088*my+.05*nibble,side*.149*look+.126*mx+.037*sin((standing?phase:t*.87)+k),tip*(sleep?.35:1)+tuck,'ZXY')
   nodes.head.position.y=rest.head.y-rest.chest.y+(sleep?-1.25:breathe)+nibble*2.7+breath*1.38
   nodes.pillow.position.y=rest.pillow.y-rest.chest.y-nibble*4
   nodes.tail.position.y=rest.tail.y-rest.hips.y-down*.8
   nodes.tail.rotation.z=standing?.076*sin(phase-.6)+.032*sin(2*phase)-.148*look-.079*breath+.051*lag:.085*sin(t*2.38-.6)+.05*sin(t*3.21)
   const tick=standing?t%3:t%4.15
   const twitch=Math.exp(-(((tick-1.2)/.128)**2))+Math.exp(-(((tick-1.53)/.12)**2))
   for(let i=0;i<2;i++){
    const s=i?1:-1
    const flick=look*Math.exp(-(((age-.85-i*.19)/.137)**2))
    nodes['ear'+i].rotation.z=s*((standing?.056:.122)*twitch+.017*sin((standing?phase:t*2)+i)+.136*flick+.095*breath)
    nodes['hair'+i].rotation.z=(hello?.018:.045)*sin((standing?phase:t*2.01)+i*.37)-tip*.68+.034*lag
    const foot=nodes['foot'+i]
    foot.position.y=rest['foot'+i].y-rest.hips.y-down
    foot.position.x=rest['foot'+i].x-rest.hips.x+s*down*.055
    foot.position.z=Math.abs(down)*.62
    nodes['foot'+i].rotation.z=drag?s*(.102+.098*sin(age*5.5+s)):0
    nodes['hand'+i].position.y=rest['hand'+i].y-rest.chest.y-2.9*breath
    nodes['hand'+i].rotation.z=wink?s*(.025+.044*hop):drag?s*.092:.012*sin((standing?phase:t*2)+s)
   }
   if(palm){
    const wave=age*2*Math.PI/.75
    nodes.palm.rotation.z=.255*sin(wave)-.043*sin(wave*2)
   }
   const u=t%4.62
   blink=row===0?Math.max(p.blink||0,Math.exp(-(((u-2.01)/.111)**2)),.93*Math.exp(-(((t%7.4-5.75)/.088)**2))):0
   if(content)blink=Math.max(p.blink||0,S(age,.72,1.02)*(1-S(age,1.87,2.21)))
   if(curiosity)blink=Math.max(p.blink||0,Math.exp(-(((age-2.41)/.116)**2)))
   mesh.updateMatrixWorld(true);skeleton.update()
  }
  // Only cover the moving eyelids during a blink. Restore every open eye
  // directly from the illustration, preserving its pupils and catchlights.
  function face(){
   const f=blink>.07?Math.round(blink*10):0
   if(f===lastBlink)return
   lastBlink=f
   ink.clearRect(0,135,width,145)
   ink.drawImage(src,x0,y0+135,width,145,0,135,width,145)
   if(f)lowerLids(ink,k,x0,f/10)
   texture.needsUpdate=true
  }
  return {mesh,pose,face,texImg:picture,foreground(g){if(palm&&!separatePalm)palm.paint(g,nodes.palm.getWorldPosition(new V()),nodes.palm.rotation.z,scale)}}
 }
 const rig=bind(null,true,build)
 return (g,row,p)=>{
  rig.pose(row,p)
  g.save();g.translate(256,28);g.scale(1.405,1.405);g.translate(-360,0)
  rig.paint(g);g.restore()
 }
}

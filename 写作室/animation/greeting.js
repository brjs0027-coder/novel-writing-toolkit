// Atlas-space palm contours. No hair or shoulder pixels belong to this joint.
// The cuff stays on the torso and occludes the base of the palm.
const spread='M35 61 C32 60 30 55 27 53 L18 47 Q14 44 16 41 Q18 38 29 43 L20 30 Q17 25 21 24 Q24 22 35 36 L29 21 Q27 16 31 15 Q34 13 37 20 L43 33 L40 20 Q39 15 43 14 Q47 13 49 20 L53 34 L56 39 Q59 27 63 28 Q67 28 65 37 L65 48 Q64 55 59 60 '
const palms=[
 {x:534,wx:47,wy:61,dy:3,fingers:spread,path:spread+'Q55 67 47 66 Q39 65 35 61Z'},
 {x:930,wx:47,wy:63,dy:1,path:'M34 61 C32 57 30 54 25 52 L17 47 Q13 44 16 40 Q18 38 29 43 L19 30 Q16 26 20 24 Q23 22 34 36 L28 21 Q26 16 30 15 Q33 14 36 19 L42 33 L40 21 Q39 16 43 15 Q47 14 49 22 L53 34 L55 41 Q58 30 63 31 Q67 31 65 39 L64 50 Q63 57 60 60 Q59 69 47 70 Q40 69 34 61Z'},
 {x:126,wx:46,wy:63,dy:2,path:'M34 61 C31 56 29 54 24 51 L17 47 Q13 44 16 40 Q18 38 29 43 L20 31 Q16 26 21 24 Q24 23 35 37 L29 21 Q27 16 31 15 Q34 14 38 22 L43 34 L41 22 Q40 16 44 15 Q47 14 50 23 L54 35 L56 41 Q59 30 63 31 Q67 32 65 39 L64 50 Q63 57 59 61 Q56 70 46 70 Q38 70 34 61Z'}
]
export function greetingHand(k,images){
 const spec=palms[k],{x,wx,wy}=spec, y=260
 const palm=new Path2D(spec.path)
 const layer=document.createElement('canvas');layer.width=90;layer.height=82
 const ink=layer.getContext('2d')
 ink.save();ink.clip(palm);ink.drawImage(images[2],x,y,90,82,0,0,90,82);ink.restore()
 return {layer,wx,wy,x,y,spec,idle:images[0]}
}
export function buildGreeting(k,images,body,x0){
 const {layer,wx,wy,x,y,spec}=greetingHand(k,images)
 // Bind the clean stationary hair behind the fingers from the same character.
 // Only the small area occluded by that hand uses the standing texture.
 body.save()
 body.translate(x-x0,y)
 body.beginPath();body.rect(0,0,90,wy-3);body.clip()
 const patch=new Path2D('M14 47 L13 39 L18 37 L14 23 L24 20 L24 12 L47 10 L54 20 L56 30 L65 26 L69 30 L67 51 L62 61 L31 62 L26 55 Z')
 body.clip(patch)
 body.drawImage(images[0],x,y+spec.dy,90,82,0,0,90,82)
 body.restore()
 return {
   wrist:[x+wx-x0,y+wy],
   paint(g,pivot,angle,scale){
    g.save();g.translate(pivot.x+360,pivot.y);g.scale(scale,scale)
    g.rotate(angle);g.translate(-wx,-wy)
    g.drawImage(layer,0,0)
    g.restore()
   }
 }
}

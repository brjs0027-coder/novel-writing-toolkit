// Outer and inner canthi, plus the painted boundary around each original eye.
// Coordinates are in the 1254px atlas. Leave bangs, brows and blush untouched.
const lids=[
 [[557,229,615,230,'M551 229 L563 224 566 216 563 211 574 211 578 206 586 208 Q608 202 616 219 L617 232 Q604 245 579 242 Q565 241 551 229Z'],
  [714,199,656,215,'M654 215 Q653 195 674 189 L682 185 685 189 697 190 703 185 702 193 709 191 707 196 720 198 711 206 Q708 218 692 224 Q663 231 654 215Z']],
 [[961,224,1018,225,'M954 224 L966 220 962 212 972 212 976 204 981 207 987 200 990 203 Q1011 199 1020 216 L1020 229 Q994 249 967 232Z'],
  [1119,196,1062,213,'M1059 213 Q1061 194 1082 187 L1086 182 1090 187 1100 188 1106 182 1106 190 1114 188 1112 192 1126 195 1114 202 Q1107 227 1076 225 Q1064 224 1059 213Z']],
 [[155,229,210,231,'M149 228 L160 223 157 216 166 216 169 207 175 208 179 201 182 205 Q204 201 212 222 L212 234 Q202 246 178 243 Q160 241 149 228Z'],
  [309,203,252,217,'M251 219 Q249 199 270 192 L275 187 279 191 290 192 295 186 296 195 303 193 301 198 315 203 306 210 Q294 233 264 229 Q255 226 251 219Z']]
]
export function lowerLids(g,k,x0,amount){
 for(const [x,y,x2,y2,outline] of lids[k]){
  g.save();g.translate(-x0,0)
  const area=new Path2D(outline)
  const side=x2>x?1:-1,width=Math.hypot(x2-x,y2-y)
  const fade=amount*amount*(3-2*amount)
  const arch=-23+fade*33,end=-3+fade*4
  // Occlude from above. The remaining lower iris stays opaque and the
  // upper lashes travel down its surface instead of fading to white.
  const atlas=g.getTransform()
  g.save()
  const place=()=>{g.translate(x,y);g.transform((x2-x)/width,(y2-y)/width,-side*(y2-y)/width,side*(x2-x)/width,0,0);g.scale(width/58,1)}
  place()
  if(fade<.96){
   g.beginPath();g.moveTo(-15,1);g.lineTo(1,0)
   g.bezierCurveTo(14,arch,48,arch-2,60,end)
   g.lineTo(73,4);g.lineTo(73,-47);g.lineTo(-15,-47);g.closePath();g.clip()
  }
  const tone=g.createLinearGradient(0,-20,0,14)
  tone.addColorStop(0,'#ffe5dc');tone.addColorStop(.65,'#ffdfd5');tone.addColorStop(1,'#ffcec5')
  // Cover the original white catchlight just above the upper lashes. A
  // feathered outer edge avoids a sharp halo against the coloured fringe.
  g.save();g.beginPath();g.rect(-4,-45,66,45);g.clip()
  g.setTransform(atlas);g.lineJoin='round';g.lineCap='round'
  g.strokeStyle='#ffe3d9';g.globalAlpha=.37;g.lineWidth=7;g.stroke(area)
  g.globalAlpha=1;g.lineWidth=3.2;g.stroke(area)
  g.restore();g.setTransform(atlas);g.clip(area);place()
  g.fillStyle=tone;g.fillRect(-18,-44,96,81);g.restore()
  place()
  const lash=k===1?'#572924':'#512735'
  g.fillStyle=lash
  g.beginPath();g.moveTo(-4,-2)
  g.bezierCurveTo(13,arch-3,43,arch-5,58,end)
  g.bezierCurveTo(45,arch+1,15,arch+4,-4,-2)
  g.fill()
  g.strokeStyle='#88505a';g.lineWidth=1.2
  g.beginPath();g.moveTo(8,arch*.32);g.bezierCurveTo(17,arch*.70,26,arch*.76,43,arch*.5-1);g.stroke()
  g.strokeStyle=lash;g.lineCap='round';g.lineWidth=1.6
  for(const i of [6,11]){
   const h=i*.047*arch
   g.beginPath();g.moveTo(i,h);g.quadraticCurveTo(i-4,h+fade*3,i-7,h+fade*10-5);g.stroke()
  }
  g.strokeStyle='#ba665a';g.globalAlpha=.27*amount;g.lineWidth=1.25
  g.beginPath();g.moveTo(16,-5);g.quadraticCurveTo(28,-2,43,-4);g.stroke()
  g.restore()
 }
}
import * as T from 'three';
import {kit,label,glass,pi,tau,gold,ink,V} from './kit.js';
import {RoundedBoxGeometry} from '../vendor/RoundedBoxGeometry.js';
export function build(scene,mobile){
 const k=kit(scene),{box:b,cyl:c,ring:r,pipe:p,add}=k,L='e7b972',white='ffe5b0',stone=0x232630;
 let seed=71;const rand=()=> (seed=seed*16807%2147483647)/2147483647;
 let map=document.createElement('canvas');map.width=map.height=512;let ctx=map.getContext('2d');ctx.fillStyle='#44474b';ctx.fillRect(0,0,512,512);for(let i=0;i<45000;i++){ctx.fillStyle=rand()<.5?'#0001':'#fff1';ctx.fillRect(rand()*512,rand()*512,rand()*5,1)}ctx.strokeStyle='#16171c';ctx.lineWidth=4;ctx.strokeRect(0,0,512,512);let tex=new T.CanvasTexture(map);tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.repeat.set(22,31);tex.anisotropy=8;
 let floor=new T.Mesh(new T.PlaneGeometry(76,106),new T.MeshStandardMaterial({map:tex,bumpMap:tex,bumpScale:.014,metalness:.48,roughness:.28}));floor.rotation.x=-pi/2;floor.position.z=-32;floor.receiveShadow=true;scene.add(floor);
 for(let d of [4,4.18,6.9,7.02,12,16.4])r(L,0,.014,0,d,.019);for(let i=0;i<120;i++){let u=tau*i/120;b(gold,Math.sin(u)*6.63,.014,Math.cos(u)*6.63,.036,.026,i%5?.18:.48,u)}
 for(let i=0;i<32;i++){let u=tau*i/32,x=Math.sin(u),z=Math.cos(u);let open=Math.abs(z)<.34;
 b(stone,x*18,open?13:8,z*18,3.6,open?6:16,.45,u);if(!open){c(ink,x*16,7,z*16,.59,14,.42,12);for(let y of [.3,1,5.2,6.3,12.4])c(gold,x*16,y,z*16,.67,.12,.67,12);b(white,x*15.43,7.3,z*15.43,.09,9,.08,u);b(gold,x*15,5.4,z*15,2.95,.12,.13,u);for(let j=-3;j<=3;j++)b(gold,x*15+j*.38*z,5.95,z*15-j*.38*x,.035,1.15,.035);b(ink,x*16,5.25,z*16,3.21,.35,2.6,u);b(L,x*14.76,6.5,z*14.76,3,.06,.08,u)}
 p(gold,[[17*x,10,17*z],[15*x,15,15*z],[9*x,19,9*z],[3*x,20,3*z]],.081)}
 for(let d of [3,4.6,7.9,12,16])r(L,0,20-d*d*.021,0,d,.057);c('97bccd',0,20.2,0,3.5,.24);c(ink,0,20.6,0,18,.6);
 for(let x of [-24,24]){b(ink,x,9,8,24,18,.6);b(ink,x,9,-84,24,18,.5);b(stone,x,8, -38,24,16,.25+0).translate(0,0,-46.6);b(stone,x,8, -38,.45,16,92).translate(Math.sign(x)*12,0,0);b(ink,x,15,-38,24,.4,92);b(stone,x/2,7,-39,.42,14,62);for(let j=-78;j<=6;j+=6){r(gold,x,4,j,11.56,.18,0,0,pi);r(L,x,4,j,11.32,.041,0,0,pi);for(let sign of [-1,1]){let xx=x+sign*11.46;b(ink,xx,3.25,j,.82,6.5,.91);b(white,xx-sign*.45,3.1,j,.055,5.81,.11);b(L,x+sign*1.64,.017,j,.043,.026,6.01);b(gold,x+sign*1.82,.014,j,.022,.025,6.01)}}}
 for(let z of [-84,-70,-8])b(stone,0,7,z,24,14,.34);b(ink,0,14,-77,25,.5,14);for(let z of [-79,-75,1.64,-1.64])b(L,0,.02,z,48,.025,.039);
 for(let x of [-10,-5,0,5,10]){b('426378',x,5,-83.75,4.65,9,.1);for(let j=-2;j<=2;j++)b(gold,x+j*.83,5,-83.66,.042,9,.08)}
 for(let j=0;j<4;j++){r(j%2?L:gold,0,2.7,-7.7,4.15+j*.28,.048,0,0,pi);r(j%2?gold:L,0,6,-7.74,5.6+j*.29,.065,0,0,pi)}
 for(let i=0;i<190;i++){let x=rand()*22-11,h=rand()*4;b(ink,x,h/2,-82-rand(),.43,h,.34);b(L,x,h,-82,.09,.09,.09)}k.finish();
 let dust=[];for(let i=0;i<3600;i++)dust.push(rand()*60-30,rand()*11,rand()*90-80);let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(dust,3));scene.add(new T.Points(g,new T.PointsMaterial({color:gold,size:.029,transparent:true,opacity:.74})));
 const beams=new T.Group();scene.add(beams);for(let x of [-24,0,24])for(let j=0;j<(x?5:1);j++)for(let i=0;i<3;i++){let m=new T.Mesh(new T.CylinderGeometry(.48+i*.24,2.1+i*.58,21,24,1,true),new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:`varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec2 q;void main(){gl_FragColor=vec4(.63,.83,1.,.093*smoothstep(.01,.86,q.y)*(.85+.15*sin(q.x*85.)));}`}));m.rotation.z=-.39;m.position.set(x+.5+i*.93,8,x?-11-j*14:-2);beams.add(m)}
 scene.fog=new T.FogExp2(0x213142,.032);scene.background=new T.Color(0x1b2c39);scene.add(new T.HemisphereLight(0xfff2df,0x96a5be,1.35));let sun=new T.DirectionalLight(0xffe6c4,2.05);sun.position.set(7,13,6);scene.add(sun,sun.target);let lamp=new T.PointLight(0x96dcff,135,21);lamp.position.set(0,6,2);scene.add(lamp);let warm=new T.PointLight(0xffb86c,48,12);scene.add(warm);
 // Piers anchor the two families of arched ribs.
 for(let sign of [-1,1]){
  const pier=kit(scene);for(let [x,y] of [[4.56,2.7],[6.03,6]]){pier.box(0x444452,x*sign,y/2,-7.69,1,y,.42);pier.box(gold,x*sign,y,-7.43,1.15,.15,.68)}pier.finish();

 }
 // Diffused light through radial satin glass. The moving sector stays phase-locked to the dial.
 const lens=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{phase:{value:0}},vertexShader:`varying vec2 v;void main(){v=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`uniform float phase;varying vec2 v;void main(){float x=v.x-.55*v.y+.021*sin(phase);float halo=exp(-length(v-vec2(.0,.081))*8.);float stripes=.42+.4*pow(.5+.5*cos(84.*x),5.)+.18*pow(.5+.5*cos(211.*x+phase),8.);float a=(1.-smoothstep(.24,.5,length(v)))*(.41*halo+.56*stripes*exp(-18.*x*x)*smoothstep(-.23,.22,v.y));gl_FragColor=vec4(.46,.8,1.,a);}`});
 const canopy=new T.Mesh(new T.PlaneGeometry(31,31),lens);canopy.position.set(0,4.8,-7.81);scene.add(canopy);canopy.onBeforeRender=()=>lens.uniforms.phase.value=-dial.root.rotation.z*6.;
 const dial=kit(scene);dial.root.position.set(0,6,-7.28);dial.ball(white,0,5.59,0,.19);dial.finish();
 return {beams,update(camera,t){dial.root.rotation.z=t*.055;warm.position.copy(camera.position);warm.position.y=3.9;beams.children.forEach(m=>m.visible=Math.abs(camera.position.x-m.position.x)<17&&Math.abs(camera.position.z-m.position.z)<(mobile?16:35))}}
}
export function casework(parent,e){let k=kit(parent),{cyl:c,ring:r,box:b}=k;if(e.wing==='inventions'){label(parent,e.plaque.subtitle,0,4.28,2.94,4.05);return}
 for(let [y,d,h,col] of [[.1,2.23,.2,ink],[.225,2.14,.05,gold],[.6,1.98,.72,ink],[.96,2.1,.068,gold],[1.04,2.07,.09,ink],[1.11,1.88,.05,'72cbd6']])c(col,0,y,0,d,h,d,64);
 for(let i=0;i<64;i++){let u=tau*i/64;b(gold,Math.sin(u)*1.98,.59,Math.cos(u)*1.98,.02,.62,.028,u)}
 if(!e.featured){glass(parent,new RoundedBoxGeometry(3.83,3.03,3.83,2,.16),0,2.63,0,.094);for(let x of [-1.84,1.84])for(let z of [-1.84,1.84])b('91cbd1',x,2.64,z,.021,2.86,.021);for(let y of [1.18,4.08])for(let j of [-1,1]){b(gold,0,y,j*1.9,3.62,.045,.045);b(gold,j*1.9,y,0,.045,.045,3.62)}}
 label(parent,e.title,0,.62,2.017,2.92);k.finish()}

import * as T from './three.js';
export function grid(n,m,fn){let p=[],i=[];for(let a=0;a<=n;a++)for(let b=0;b<=m;b++){p.push(...fn(a/n,b/m));let j=a*(m+1)+b;if(a*b)i.push(j-m-2,j-1,j,j-m-2,j,j-m-1)}let g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(i);g.computeVertexNormals();return g}
export function batch(root){let bins=new Map;root.updateMatrixWorld(true);let inv=root.matrixWorld.clone().invert();root.traverse(o=>{if(!o.isMesh)return;let mat=o.material;if(!bins.has(mat))bins.set(mat,[[],[],[]]);let [p,n,i]=bins.get(mat),k=p.length/3,g=o.geometry.clone().applyMatrix4(inv.clone().multiply(o.matrixWorld));for(let a of g.attributes.position.array)p.push(a);for(let a of g.attributes.normal.array)n.push(a);if(g.index)for(let a of g.index.array)i.push(a+k);else for(let a=0;a<g.attributes.position.count;a++)i.push(a+k)});root.clear();for(let [mat,[p,n,i]] of bins){let g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setIndex(i);root.add(new T.Mesh(g,mat))}return root}
export function courier(style=2){let r=new T.Group,mat=c=>new T.MeshPhongMaterial({color:c,side:T.DoubleSide,shininess:45,specular:0x555866}),sun=mat(0xffae14),snow=mat(0xfff2cd),dark=mat(0x192638),steel=mat(0x657585),glass=mat(0x09526a),light=new T.MeshBasicMaterial({color:0x75edff,side:T.DoubleSide});
 function put(g,m,x=0,y=0,z=0){let a=new T.Mesh(g,m);a.position.set(x,y,z);r.add(a);return a}
 function loft(rows,m,x=0){put(grid(rows.length-1,36,(u,v)=>{let [z,y,w,h]=rows[Math.round(u*(rows.length-1))];return [x+w*Math.cos(v*6.283185),y+h*Math.sin(v*6.283185),z]}),m)}
 loft([[-2.45,.02,.01,.01],[-2.2,.02,.34,.21],[-1.45,0,.61,.42],[-.48,0,.73,.47],[.85,0,.62,.38],[1.56,.08,.34,.26],[1.57,.08,0,0]],sun);
 loft([[-2.43,0,.03,.02],[-1.42,-.18,.58,.34],[.6,-.24,.62,.29],[1.64,-.12,.3,.13],[1.65,-.12,0,0]],dark);
 loft([[-1.81,.26,.02,.01],[-1.23,.34,.41,.31],[-.54,.38,.49,.46],[.14,.41,.39,.31],[.51,.39,0,0]],glass);
 for(let z of [-.58,-.51,.1])loft([[z,.385,.498,.47],[z+.032,.385,.498,.47]],steel);
 for(let s of [-1,1]){let wing=x=>[style===0?.21*x:style===1?.28*(x-2)**2:.14*x+.45*Math.max(0,x-2.6)**2,style===0?-.11*x:style===1?.08*x:.39*Math.max(0,x-2.7)**2,1.16-.236*x];let cuts=[.38,1.5,1.56,2.75,2.79,3.18,3.26,3.55,3.6,3.92,4];
 for(let j=1;j<cuts.length;j++)put(grid(9,24,(u,v)=>{let x=cuts[j-1]+u*(cuts[j]-cuts[j-1]),[z,y,w]=wing(x),a=v*6.283185;return [s*x,y+.185*w*Math.sin(a),z+w*Math.cos(a)]}),[sun,sun,dark,sun,steel,snow,dark,sun,dark,snow,dark][j]);
 for(let j=0;j<15;j++){let x=1.6+j*.071,[z,y,w]=wing(x);put(new T.BoxGeometry(.051,.019,w*.53),j%5===0?steel:dark,s*x,y+w*.181,z+.11).rotation.x=.034;for(let b of [-1,1])put(new T.BoxGeometry(.023,.021,.023),snow,s*x,y+w*.144,z+b*w*.65)}
 let x=s*1.04;loft([[-1.7,-.2,0,0],[-1.4,-.16,.21,.22],[-.2,-.15,.36,.37],[1.24,-.12,.299,.31],[1.4,-.13,.26,.28]],snow,x);
 loft([[-1.52,-.32,0,0],[-.86,-.45,.21,.17],[1.28,-.48,.22,.16],[1.88,-.4,.05,.04],[1.89,-.4,0,0]],dark,x);
 loft([[-.82,.05,0,0],[.05,.07,.34,.3],[1.13,.08,.33,.32],[1.38,.08,.27,.28]],sun,x);
 for(let i=0;i<10;i++)put(new T.BoxGeometry(.27,.03,.046),dark,x,.374,.24+i*.074);
 for(let i=0;i<7;i++){let z=1.22+i*.053,w=.32-i*.012;loft([[z,.04,w,w],[z+.05,.04,w-.01,w-.01]],i===6?light:i%2?steel:dark,x)}
 put(new T.CircleGeometry(.218,36),light,x,.04,1.6);for(let i=0;i<16;i++){let a=i*.392699;put(new T.BoxGeometry(.026,.074,.11),steel,x+.278*Math.cos(a),.04+.278*Math.sin(a),1.48).rotation.z=a-1.571}
 let [z,y]=wing(4);loft([[z-.38,y,0,0],[z-.12,y,.094,.1],[z+.3,y,.076,.083],[z+.31,y,0,0]],light,4*s);
 for(let i=0;i<9;i++)put(new T.BoxGeometry(.3,.048,.057),dark,s*.17,.445-i*.011,.51+i*.094);
 }
 for(let panel of [sun,snow,steel,dark])panel.onBeforeCompile=f=>{f.vertexShader='varying vec3 localP;\n'+f.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlocalP=position;');f.fragmentShader='varying vec3 localP;\n'+f.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 vec2 q=localP.xz*vec2(2.4,3.2); q.y+=abs(q.x)*.21; q.x+=step(.5,fract(q.y*.5))*.5;
 vec2 edge=abs(fract(q)-.5);float seam=max(edge.x,edge.y);float bolt=length(edge-vec2(.413));
 diffuseColor.rgb*=1.-.58*smoothstep(.466,.5,seam)-.75*(1.-smoothstep(.022,.049,bolt));
 diffuseColor.rgb+=vec3(.14)*(1.-smoothstep(.0,.015,abs(seam-.46)));`)};
 return batch(r)}
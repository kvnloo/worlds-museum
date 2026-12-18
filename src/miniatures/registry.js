import {kit,pi,tau,blue,ivory,ink,oak,gold,glass,V} from '../kit.js';
import {booth} from './workshops.js';
export async function resolve(e){if(e.id==='tidelight' && e.status==='live')return import('../../worlds/tidelight/miniature/tidelightArchipelago.js');return registry[e.miniatureType]}
export const registry=Object.fromEntries('tidelightArchipelago earth aegean city parr ace sky nave fps steps blocks rail zen pie quad keys kitchen duck ice desk'.split(' ').map(id=>[id,{create:(T,o)=>create(T,{...o,id})}]));
export function create(T,o){
 const id=o.id,k=kit(),{root:group,box:b,cyl:c,ball:s,pipe:p,ring:r,add}=k,a=kit(group),anim=a.root,sea=0x127789,green=0x427957,red=0xb43d29,G='ffcd77',C='68e6f2';let seed=71;const rand=()=> (seed=seed*16807%2147483647)/2147483647;
 function repeat(n,f){for(let i=0;i<n;i++){let u=tau*i/n;f(i,Math.sin(u),Math.cos(u),u)}}
 function tree(x,y,z,h,col=green){c(oak,x,y+h*.31,z,h*.058,h*.62,h*.025,7);repeat(6,(i,X,Z)=>s(col,x+X*h*.14,y+h*(.65+rand()*.28),z+Z*h*.14,h*.17,h*.18,h*.18,7))}
 function beacon(x,y,z,h){c(ivory,x,y+.36*h,z,h*.14,h*.72,h*.086);for(let j of [.26,.56])c(red,x,y+j*h,z,h*(.146-j*.075),h*.09,h*(.14-j*.075));c(ink,x,y+.73*h,z,.16*h,.045*h);c(G,x,y+.815*h,z,h*.086,h*.13);c(red,x,y+.93*h,z,h*.15,h*.11,0,12);r(gold,x,y+.82*h,z,h*.145,h*.007);repeat(12,(_,X,Z)=>c(ink,x+X*h*.141,y+.78*h,z+Z*h*.141,h*.004,h*.09,h*.004,5));c(gold,x,y+h,z,h*.009,h*.12)}
 if(o.archetype==='expo_booth')booth(T,k,a,id,rand);
 else if(id==='tidelightArchipelago'){
 c(sea,0,.085,0,1.77,.17,1.77,72);r(C,0,.17,0,1.75,.012);repeat(105,(_,X,Z,u)=>{let d=rand()*1.62;b(rand()<.2?C:0x47acb9,X*d,.176,Z*d,.035+rand()*.13,.008,.009,u*.12)});
 for(let [x,z,h,w] of [[0,-.25,.86,.75],[-1,.35,.45,.38],[.95,.39,.36,.45],[.12,1.19,.23,.23]]){repeat(18,(i,X,Z)=>{let q=rand()*.8,H=h*(1-q*.73);c(0x465256,x+X*w*q,.15+H/2,z+Z*w*q,w*.38,H,w*.27,6);c(green,x+X*w*q,.16+H,z+Z*w*q,w*.29,.05,w*.25,6)});c(green,x,.14+h/2,z,w*.5,h,w*.43,9);for(let j=0;j<4;j++){let xx=x+w*(rand()-.5);c(0x1f5444,xx,h+.28,z+.14,.085,.32,0,7)}}
 beacon(0,1,-.25,1.44);b(ivory,-.94,.67,.37,.31,.24,.24);c(red,-.94,.835,.37,.254,.13,0,4);repeat(9,i=>b(oak,.45+i*.064,.34,.61,.058,.04,.19));anim.position.set(0,2.174,-.25);glass(anim,new T.CylinderGeometry(.018,.21,1.59,30,1,true).rotateZ(pi/2),-.79,0,0,.32);a.ball(G,0,0,0,.13);
 }else if(id==='earth'){
 s(0x105275,0,1.38,0,1,1,1,48);for(let i=-5;i<=5;i++)r(C,0,1.38+i*.17,0,Math.sqrt(1.01-(i*.17)**2),.005);repeat(10,(_,X,Z,u)=>add(new T.TorusGeometry(1.006,.005,4,48),C,0,1.38,0,0,u));anim.position.y=1.38;repeat(3,(_,X,Z,u)=>{a.box(ivory,X*1.41,0,Z*1.41,.2,.16,.17,u);for(let side of [-1,1])a.box(0x277ebe,X*1.41+side*Z*.24,0,Z*1.41-side*X*.24,.25,.026,.2,u);let beam=glass(anim,new T.ConeGeometry(.19,.49,16),X*1.19,0,Z*1.19,.36);beam.quaternion.setFromUnitVectors(V(0,1,0),V(X,0,Z))});anim.rotation.z=.42;
 }else if(id==='aegean'){
 c(sea,0,.08,0,1.77,.16);repeat(55,(_,X,Z)=>a.box(C,X*rand()*1.5,.17,Z*rand()*1.4,.1,.01,.012));for(let j=0;j<4;j++)for(let i=-2;i<=2;i++){let x=i*.52+rand()*.07,y=.46+j*.34+rand()*.16,z=.68-j*.46;b(0xb59276,x,y/3,z,.6,y*.65,.6);b(ivory,x,y-.16,z,.51,.48,.49,0,.027);b(0x24669d,x,y-.19,z+.25,.12,.27,.02);if((j+i)%3===0){c(ivory,x,y+.16,z,.215,.2);s(0x1666b7,x,y+.25,z,.216)}}
 }else if(id==='city'){
 c(sea,0,.05,0,1.78,.1);for(let i=0;i<46;i++){let x=i%9*.3-1.18,z=Math.floor(i/9)*.3-.94,h=.23+rand()**3*1.85;b(0x263646,x,h/2+.11,z,.23,h,.24);for(let j=.2;j<h;j+=.1)b(rand()<.4?G:C,x,j,z+.122,.142,.019,.01)}p(G,[[-1.45,.14,.51],[0,.14,.62],[1,.14,.47],[1.5,.14,.04]],.024);a.ball(C,0,.16,.61,.055);
 }else if(id==='parr'){
 b(sea,0,.09,.74,2.4,.15,.74);for(let j=0;j<2;j++){let x=j*.6-.36,y=j*.66+.14;b(ivory,x,y,-.24,2.48,.12,1.21);b(oak,x-.67,y+.32,-.25,.7,.62,1.08);glass(group,new T.BoxGeometry(1.45,.6,1),x+.42,y+.32,-.24,.33);for(let i=0;i<6;i++)b(ink,x-.36+i*.31,y+.3,.28,.026,.6,.026);b(G,x,y+.6,-.17,2.28,.04,1.03)}b(ink,.24,1.46,-.21,2.59,.14,1.29);tree(-1.36,0,.46,1.4);a.box(C,0,.17,.73,.66,.008,.015);
 }else if(id==='ace'){
 b(0x15787a,0,.08,0,2.86,.15,1.85);for(let x of [-1.29,-.68,.68,1.29])b(ivory,x,.16,0,.023,.01,1.55);for(let z of [-.77,0,.77])b(ivory,0,.16,z,2.58,.01,.024);for(let z of [-.9,.9]){for(let x of [-1.3,1.3])c(ink,x,.75,z,.035,1.5);b(gold,0,1.5,z,2.77,.07,.08);repeat(8,i=>b(G,i*.34-1.2,1.44,z,.16,.055,.09))}glass(group,new T.BoxGeometry(.02,.31,1.62),0,.32,0,.54);a.ball('daed71',0,.65,0,.066);
 }else if(id==='sky'){
 for(let x of [-.86,.86]){c(ink,x,1,0,.26,2);for(let i=0;i<4;i++){let y=.32+i*.55;c(ivory,x,y,0,.59,.12);r(C,x,y,0,.6,.015);repeat(12,(_,X,Z)=>s(green,x+X*.55,y-.06,Z*.55,.08,.09+rand()*.17,.075));if(i%2)b(gold,0,y,0,1.55,.08,.22)}tree(x,2,0,.61)}b(ink,0,1.24,.79,3,.04,.04);a.box(0xe5a14b,0,1.09,.79,.44,.23,.18,0,.06);
 }else if(id==='nave'){
 c(0x1e525e,0,.08,0,1.72,.16);for(let z of [-.94,0,.94]){for(let x of [-1,1]){c(0x685b5b,x,.85,z,.11,1.65,.085,8);c(gold,x,1.63,z,.18,.12);p(0x87797a,[[x,1.6,z],[x*.72,2.12,z],[0,2.56,z]],.078)}}a.ring('ff7744',0,0,0,.52,.026,0);anim.position.y=1.24;repeat(7,(_,X,Z,u)=>a.box(G,X*.39,Z*.39,0,.07,.2,.04,0));
 }else if(id==='fps'){
 b(0x946f52,0,.06,0,2.72,.12,2);repeat(25,i=>{let x=(i%5-2)*.52,z=Math.floor(i/5)*.38-.78;if(Math.abs(x)>.9||z<-.6||i===8){let h=rand()+.29;b(0xa48769,x,.12+h/2,z,.48,h,.36);b(ink,x,h+.12,z,.5,.04,.4)}});a.ring('ff6449',0,1.4,0,.23,.017,0);a.ball(G,0,1.4,0,.04);
 }else if(id==='steps'){
 for(let i=0;i<32;i++){let u=Math.floor(i/8)*pi/2,x=(i%8-4)*.21,z=.84,h=.19+i*.063;b([0xefab99,0x84c7cb,0xdba9cf,ivory][Math.floor(i/8)],x*Math.cos(u)+z*Math.sin(u),h/2,z*Math.cos(u)-x*Math.sin(u),.22,h,.41,u)}a.ball(G,0,2.15,0,.16);
 }else if(id==='blocks'){
 repeat(36,(i,X,Z,u)=>b(i%3?oak:gold,X*1.31,.11,Z*1.31,.204,.2,.44,u,.022));for(let d of [1.21,1.41])r(gold,0,.23,0,d,.025);repeat(4,i=>a.box([red,blue,green,gold][i],Math.sin(i*.31)*1.31,.4,Math.cos(i*.31)*1.31,.35,.32,.28,i*.31,.04));
 }else if(id==='rail'){
 c(ink,0,.1,0,1.63,.2);r(G,0,.21,0,1.58,.015);for(let z of [-.32,.32]){b(gold,0,.24,z,2.85,.06,.065);repeat(4,i=>{let x=i*.56-.85;c(red,x,.51,z,.27,.09,.27,24,pi/2);r(gold,x,.51,z*1.17,.23,.022,0);repeat(6,(_,X,Z,u)=>add(new T.BoxGeometry(.43,.018,.022),gold,x,.51,z*1.21,0,0,u))});b(ivory,0,.47,z*1.28,2,.053,.04)}b(ink,0,.79,0,2.57,.14,.86);add(new T.CylinderGeometry(.36,.36,1.73,24),0x234237,.36,1.19,0,0,0,pi/2);for(let x of [-.41,.06,.75,1.2])add(new T.TorusGeometry(.36,.023,6,24),gold,x,1.19,0,0,pi/2);c(ink,.89,1.67,0,.12,.43,.21);b(0x215144,-.86,1.26,0,.72,.89,.85);b(G,-.86,1.41,.43,.42,.34,.02);b(ink,-.86,1.76,0,.91,.12,1);a.ball(G,1.25,1.21,0,.1);
 }else if(id==='zen'){
 repeat(16,(_,X,Z)=>s(0x47554b,X,.42,Z,.38,.25+rand()*.43,.34,8));c(green,0,.65,0,1.2,.21);tree(-.77,.73,.43,1.63);for(let z of [-.48,.48])for(let x of [0,.96])c(red,x,1.16,z,.05,.94);for(let i=-9;i<=9;i++){let z=i*.075,y=1.6+.34*(1-Math.abs(z)*1.4)**2;p(ink,[[-.29,y+.2,z],[0,y,z],[.93,y,z],[1.25,y+.2,z]],.052)}a.ball(G,.47,1.29,0,.14);
 }else if(id==='pie'){
 repeat(3,(i,X,Z,u)=>add(new T.CylinderGeometry(1.61,1.61,.26,28,1,false,u-pi/3,2*pi/3-.035),[green,0xcfa15a,0x934338][i],0,.16,0));c(0x405580,0,.87,.79,.66,1.19,.08);c(ivory,0,1.34,.79,.235,.3,.082);for(let j=0;j<3;j++){c(gold,.55+j*.28,.65,-.72+j*.31,.44,.72,0,4);c(0xaf5533,-.59-j*.28,.62,-.79+j*.39,.26,.68+j*.16,.21,7)}
 }else{for(let x of [-.8,.8])for(let z of [-.8,.8])c(oak,x,.16,z,.65,.28);beacon(.8,.3,-.8,1.09);tree(-.8,.3,-.8,1.29,0xeaae34);b(ink,-.93,.68,.8,.64,.7,.35);b(ivory,-.93,.64,1,.65,.06,.22);s(0xd46429,-.46,.48,1,.18);for(let x of [-.56,-.36])c(0xd46429,x,.68,1,.07,.18,0,4);repeat(4,i=>r(gold,.8,.31,.8,.14+i*.12,.017));s(0x636764,.8,.41,.8,.2)}
 k.finish();a.finish();let lod=0;
 return {group,update(dt,t){if(lod)return;if(id==='city'||id==='sky'||id==='ace'||id==='parr')anim.position.x=Math.sin(t)*.87;else if(id==='nave')anim.rotation.z=t*.27;else if(['fps','steps','duck','keys','kitchen','desk'].includes(id))anim.position.y=Math.sin(t*1.8)*.035;else anim.rotation.y=t*.51;if(['quad','rail','pie','zen'].includes(id))group.rotation.y=t*.15},setLOD(l){lod=l;group.visible=l<2;anim.visible=l<1},dispose(){group.traverse(m=>{m.geometry?.dispose();m.material?.dispose()});group.removeFromParent()}}
}

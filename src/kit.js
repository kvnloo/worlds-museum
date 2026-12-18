import * as T from 'three';
import {mergeGeometries} from '../vendor/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from '../vendor/RoundedBoxGeometry.js';
export const pi=Math.PI, tau=2*pi, gold=0xd7b986, ink=0x16191d, ivory=0xede4d2, blue=0x45cede, oak=0x945739;
export const V=(...a)=>new T.Vector3(...a);
export function kit(parent){
 const root=new T.Group(); parent?.add(root);let chunks=[[],[]];
 function add(g,c,x,y,z,rx=0,ry=0,rz=0){let glow=typeof c==='string';let col=new T.Color(glow?parseInt(c,16):c);if(g.index)g=g.toNonIndexed();g.deleteAttribute('uv');g.rotateX(rx);g.rotateZ(rz);g.rotateY(ry);g.translate(x,y,z);let a=new Float32Array(g.attributes.position.count*3);for(let j=0;j<a.length;j+=3)col.toArray(a,j);g.setAttribute('color',new T.BufferAttribute(a,3));chunks[+glow].push(g);return g}
 const box=(c,x,y,z,w,h,d,r=0,b=0)=>add(b?new RoundedBoxGeometry(w,h,d,1,b):new T.BoxGeometry(w,h,d),c,x,y,z,0,r),
 cyl=(c,x,y,z,r,h,u=r,n=32,rx=0)=>add(new T.CylinderGeometry(u,r,h,n),c,x,y,z,rx),
 ball=(c,x,y,z,w,h=w,d=w,n=14)=>add(new T.SphereGeometry(1,n,10).scale(w,h,d),c,x,y,z),
 ring=(c,x,y,z,r,s,rx=pi/2,rz=0,arc=tau)=>add(new T.TorusGeometry(r,s,6,56,arc),c,x,y,z,rx,0,rz),
 pipe=(c,points,s)=>add(new T.TubeGeometry(new T.CatmullRomCurve3(points.map(p=>V(...p))),Math.max(20,points.length*2),s,6),c,0,0,0);
 function finish(){chunks.forEach((list,i)=>{if(!list.length)return;let m=new T.Mesh(mergeGeometries(list),i?new T.MeshBasicMaterial({vertexColors:true}):new T.MeshStandardMaterial({vertexColors:true,metalness:.23,roughness:.43}));m.castShadow=m.receiveShadow=!i;root.add(m)});chunks=[[],[]];return root}
 return {root,box,ball,cyl,ring,pipe,add,finish}
}
export function label(parent,text,x,y,z,width){let a=document.createElement('canvas');a.width=1024;a.height=128;let c=a.getContext('2d');c.fillStyle='#111319';c.fillRect(0,0,1024,128);c.textAlign='center';c.font='52px Georgia';c.fillStyle='#eddbb6';c.fillText(text,512,81,960);let tex=new T.CanvasTexture(a);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4;let mesh=new T.Mesh(new T.PlaneGeometry(width,width/8),new T.MeshBasicMaterial({map:tex}));mesh.position.set(x,y,z);parent.add(mesh);return mesh}
export function glass(parent,geo,x,y,z,opacity=.12){let m=new T.Mesh(geo,new T.MeshPhysicalMaterial({color:0x90e8ff,transparent:true,opacity,depthWrite:false,roughness:.15,metalness:.27,specularIntensity:1.8}));m.position.set(x,y,z);parent.add(m);return m}

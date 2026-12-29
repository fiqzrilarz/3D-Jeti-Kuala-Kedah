import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {Sky} from 'three/addons/objects/Sky.js';
const $=i=>document.getElementById(i), still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const MODEL='export/JetiKualaKedah_LOD0.glb',COL='export/JetiKualaKedah_COL.glb',SIZE={[MODEL]:10153272}; // saiz bait untuk bar kemajuan
const canvas=$('c'), touch=matchMedia('(pointer:coarse)').matches;
const R=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});
R.setPixelRatio(Math.min(devicePixelRatio,touch?1.5:2)); R.toneMapping=THREE.ACESFilmicToneMapping; R.shadowMap.enabled=true; R.shadowMap.type=THREE.PCFSoftShadowMap; R.shadowMap.autoUpdate=false;
const S=new THREE.Scene(), cam=new THREE.PerspectiveCamera(45,1,.3,4000);
const ctl=new OrbitControls(cam,canvas); ctl.enableDamping=!still; ctl.maxPolarAngle=1.54; ctl.minDistance=3; ctl.maxDistance=620; ctl.zoomToCursor=true;
// langit, matahari, persekitaran
const sky=new Sky(); sky.scale.setScalar(3500); S.add(sky);
const sun=new THREE.DirectionalLight(0xffffff,3); sun.castShadow=true; sun.shadow.mapSize.set(touch?2048:4096,touch?2048:4096); sun.shadow.bias=-.0004; sun.shadow.normalBias=.12;
Object.assign(sun.shadow.camera,{left:-150,right:150,top:135,bottom:-135,near:10,far:700}); sun.target.position.set(72,0,38); S.add(sun,sun.target);
const hemi=new THREE.HemisphereLight(0xcfe4f2,0x8a7a58,.7); S.add(hemi);
const pm=new THREE.PMREMGenerator(R), envS=new THREE.Scene(); const sky2=sky.clone(); sky2.material=sky.material; envS.add(sky2);
const stars=new THREE.Points(new THREE.BufferGeometry(),new THREE.PointsMaterial({color:0xffffff,size:2.2,sizeAttenuation:false,transparent:true,opacity:.75,fog:false}));
{const p=[];for(let i=0;i<900;i++){const a=Math.random()*6.283,h=.06+Math.random()*.94,q=Math.sqrt(1-h*h);p.push(Math.cos(a)*q*1700,h*1700,Math.sin(a)*q*1700)}stars.geometry.setAttribute('position',new THREE.Float32BufferAttribute(p,3));stars.visible=false;S.add(stars)}
// air: normal map prosedural
function waterTex(){const n=256,h=new Float32Array(n*n);for(let k=0;k<26;k++){const a=Math.random()*6.283,f=1+Math.floor(Math.random()*9),fx=Math.round(Math.cos(a)*f),fy=Math.round(Math.sin(a)*f),p=Math.random()*6.283,w=1/(1+f*.7);for(let y=0;y<n;y++)for(let x=0;x<n;x++)h[y*n+x]+=w*Math.sin(6.2832*(fx*x+fy*y)/n+p)}
const d=new Uint8Array(n*n*4);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const i=y*n+x,dx=h[y*n+(x+1)%n]-h[i],dy=h[((y+1)%n)*n+x]-h[i];d.set([128-dx*230,128-dy*230,255,255],i*4)}
const t=new THREE.DataTexture(d,n,n);t.wrapS=t.wrapT=1000;t.magFilter=1006;t.minFilter=1008;t.generateMipmaps=true;t.anisotropy=8;t.needsUpdate=true;return t}
const wt=waterTex(); wt.repeat.set(150,150);
const water=new THREE.Mesh(new THREE.PlaneGeometry(3600,3600),new THREE.MeshStandardMaterial({color:0x55684f,roughness:.16,metalness:.05,normalMap:wt,normalScale:new THREE.Vector2(.55,.55),transparent:true,opacity:.93,envMapIntensity:1.15})); water.rotation.x=-Math.PI/2; water.receiveShadow=true; S.add(water);
// tebing seberang & darat sekeliling (hiasan viewer sahaja)
const far=new THREE.Group(); S.add(far);
{const g=new THREE.MeshStandardMaterial({color:0x66773f,roughness:1}),land=(x,z,w,d)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,5,d),g);m.position.set(x,-2.7,z);far.add(m)};
land(72,-800,3400,1160);land(-860,560,1654,1120);land(1026,560,1652,1120);land(72,665,350,1000);
const ico=new THREE.IcosahedronGeometry(1,1),p=ico.attributes.position;for(let i=0;i<p.count;i++){const v=new THREE.Vector3().fromBufferAttribute(p,i),k=1+.16*Math.sin(v.x*9+v.y*7)*Math.cos(v.z*8);p.setXYZ(i,v.x*k,v.y*k,v.z*k)}ico.computeVertexNormals();
const N=1500,im=new THREE.InstancedMesh(ico,new THREE.MeshStandardMaterial({color:0xffffff,roughness:1}),N),o=new THREE.Object3D(),c=new THREE.Color();let s=5;const rn=()=>(s=(s*16807)%2147483647)/2147483647;
for(let i=0;i<N;i++){const row=rn()**2.4,r=3+rn()*3.6;o.position.set(-600+rn()*1350,1+rn()*1.8,-224-row*190);o.scale.set(r,r*.85,r);o.rotation.y=rn()*6;o.updateMatrix();im.setMatrixAt(i,o.matrix);im.setColorAt(i,c.setHSL(.25+rn()*.05,.34,.13+rn()*.09))}far.add(im);
const H=520,body=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshStandardMaterial({color:0xffffff,roughness:.95}),H),rg=new THREE.CylinderGeometry(.0,.5,1,4,1);
rg.dispose();const pr=new THREE.BufferGeometry();{const v=[[-.55,0,-.58],[.55,0,-.58],[.55,0,.58],[-.55,0,.58],[-.55,1,0],[.55,1,0]],t=[0,4,1,1,4,5,3,2,4,2,5,4,0,3,4,1,5,2,0,1,2,0,2,3],a=[];t.forEach(i=>a.push(...v[i]));pr.setAttribute('position',new THREE.Float32BufferAttribute(a,3));pr.computeVertexNormals()}
const roof=new THREE.InstancedMesh(pr,new THREE.MeshStandardMaterial({color:0xffffff,roughness:.85,side:2}),H);
for(let i=0;i<H;i++){const w=9+rn()*9,h=2.8+rn()*3,d=7+rn()*5,z=i%3,ry=(rn()-.5)*.1;const x=z===0?-44-rn()*300:z===1?214+rn()*300:-280+rn()*760,y=z===2?186+rn()*330:4+rn()*330;o.rotation.set(0,ry,0);o.position.set(x,h/2-.2,y);o.scale.set(w,h,d);o.updateMatrix();body.setMatrixAt(i,o.matrix);body.setColorAt(i,c.set(['#cfc9ba','#d8d3c6','#b9b6ac','#c4b79e'][i%4]));o.position.y=h-.2;o.scale.set(w,1.3+rn()*1.2,d);o.updateMatrix();roof.setMatrixAt(i,o.matrix);roof.setColorAt(i,c.set(['#8d4a38','#94523f','#7d7a74','#8e989c','#a0624a','#6d7f8c','#7a4034'][Math.floor(rn()*7)]))}
far.add(body,roof);

}
const TIMES={siang:{el:44,az:262,sun:3.4,col:0xfff3dc,hemi:.75,exp:.72,tur:3.2,ray:1.1,env:.42,fog:0xbdd3de,lamp:.0},senja:{el:7,az:286,sun:3.6,col:0xffa04e,hemi:.6,exp:.68,tur:5,ray:3.2,env:.55,fog:0xe0b48c,lamp:2.2},malam:{el:-12,az:292,sun:.55,col:0x9db8e8,hemi:1.5,exp:.95,tur:3,ray:.4,env:.8,fog:0x0f1d2e,lamp:3.4}};
let time='siang',lampM=null,glassM=[],pls=[];
S.fog=new THREE.Fog(0xbdd3de,320,1500);
[[30,5.6,-66],[-12,5.6,-66],[72,5.6,-66],[26.5,8,-40],[26.5,9.4,-10],[20,9.8,12],[52,9.8,30],[82,9.8,16],[20,4.6,32],[56,4.6,26],[116,9,15],[34,8,66]].forEach(p=>{const l=new THREE.PointLight(0xffdca8,0,46,1.6);l.position.set(...p);pls.push(l);S.add(l)});
function setTime(k){time=k;const t=TIMES[k],e=THREE.MathUtils.degToRad(t.el),a=THREE.MathUtils.degToRad(t.az),d=new THREE.Vector3(Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e)),u=sky.material.uniforms;
u.turbidity.value=t.tur;u.rayleigh.value=t.ray;u.mieCoefficient.value=.004;u.mieDirectionalG.value=.8;u.sunPosition.value.copy(d);
const l=k==='malam'?new THREE.Vector3(-.5,.75,.4).normalize():d;sun.position.copy(sun.target.position).addScaledVector(l,330);sun.color.set(t.col);sun.intensity=t.sun;hemi.intensity=t.hemi;hemi.color.set(k==='malam'?0x5b7ab8:0xcfe4f2);R.toneMappingExposure=t.exp;
sky.visible=k!=='malam';stars.visible=k==='malam';S.background=k==='malam'?new THREE.Color(0x0b1522):null;S.fog.color.set(t.fog);
if(S.environment)S.environment.dispose?.();envS.background=k==='malam'?new THREE.Color(0x1a2a42):null;sky2.visible=k!=='malam';S.environment=pm.fromScene(envS,0,.1,5000).texture;S.environmentIntensity=t.env;
if(lampM)lampM.emissiveIntensity=k==='siang'?1:6;glassM.forEach(m=>{m.emissive.set(0xffc97a);m.emissiveIntensity=t.lamp*.14});pls.forEach(p=>p.intensity=t.lamp*34);
R.shadowMap.needsUpdate=true;document.querySelectorAll('#time button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.t===k))}
// muat model
async function grab(f,on){const r=await fetch(f);if(!r.ok)throw Error(f+' '+r.status);const rd=r.body.getReader(),ch=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;ch.push(value);n+=value.length;on?.(n/SIZE[f])}return new Blob(ch).arrayBuffer()}
const LAY=[['Bumbung terminal',['Bumbung_Terminal']],['Kanopi jeti',['Bumbung_Jeti']],['Dinding kaca',['Fasad']],['Dalaman',['Dalaman']],['Feri dan bot',['Kapal']],['Kereta dan bas',['Kenderaan']],['Pokok dan bakau',['Pokok','Bakau']],['Parkir bertingkat',['Parkir']],['Sekeliling',['_far']]];
const G={_far:[far]},pick=[],evM={foto:0x1f9d5b,lukisan:0x2f74d0,anggaran:0xe0701f};for(const k in evM)evM[k]=new THREE.MeshLambertMaterial({color:evM[k],side:2});
let col=null,total=0;const colMat=new THREE.MeshBasicMaterial({color:0xff2e7e,wireframe:true,transparent:true,opacity:.6});
function ingest(root){root.updateMatrixWorld(true);const by=new Map();
root.traverse(o=>{if(!o.isMesh)return;let p=o;while(p&&!p.userData.kumpulan)p=p.parent;const d=p?.userData||{};const k=o.geometry.uuid+o.material.uuid+d.kumpulan;(by.get(k)||by.set(k,[]).get(k)).push({o,d,n:p?.name||o.name});const m=o.material;
if(!m.userData.ok){m.userData.ok=1;for(const t of[m.map,m.normalMap])if(t)t.anisotropy=8;if(m.name==='M_Lampu')lampM=m;if(/Kaca/.test(m.name)){m.depthWrite=false;glassM.push(m)}if(m.name==='M_Daun'){m.alphaTest=.45;m.transparent=false;m.side=2}if(m.name==='M_Kaca')m.opacity=.38}});
for(const L of by.values()){const {o,d}=L[0],many=L.length>1;let m;if(many){m=new THREE.InstancedMesh(o.geometry,o.material,L.length);L.forEach((e,i)=>m.setMatrixAt(i,e.o.matrixWorld));m.computeBoundingSphere()}else{m=new THREE.Mesh(o.geometry,o.material);m.matrixAutoUpdate=false;m.matrix.copy(o.matrixWorld)}
const kaca=/Kaca/.test(o.material.name);m.castShadow=!kaca&&!/Lampu$|Lumpur/.test(o.material.name);m.receiveShadow=true;m.userData={L,mat:o.material,b:d.bukti};if(kaca)m.renderOrder=2;
total+=(o.geometry.index?.count||0)/3*L.length;S.add(m);(G[d.kumpulan]||=[]).push(m);pick.push(m)}}
const st={hid:{},tide:-2.7};
function layer(i,on){st.hid[i]=!on;LAY[i][1].forEach(k=>(G[k]||[]).forEach(m=>m.visible=on));R.shadowMap.needsUpdate=true}
function tide(v){st.tide=+v;water.position.y=+v;(G.Kapal||[]).forEach(m=>{m.position.y=+v+2.7;if(m.isInstancedMesh)m.updateMatrix();else{m.matrix.copy(m.userData.L[0].o.matrixWorld);m.matrix.elements[13]+=+v+2.7}m.matrixWorldNeedsUpdate=true});$('tideT').textContent=+v>-1.6?'Air pasang':+v<-3.2?'Air surut, lumpur timbul':'Air sederhana';R.shadowMap.needsUpdate=true}
function looks(){const e=$('ev').checked,w=$('wire').checked;pick.forEach(m=>{m.material=e?evM[m.userData.b]||evM.anggaran:m.userData.mat});for(const m of new Set(pick.map(p=>p.material)))m.wireframe=w}
// kamera
const P={
 'Udara':[[-75,92,-190],[62,2,22]],'Depan':[[34,20,128],[44,8,20]],'Sungai':[[-22,13,-142],[38,4,-20]],'Kanopi':[[22.6,1.7,-50],[27.6,5.2,-10]],'Anjung':[[93,3.2,-46],[52,6,8]],'Dewan':[[33,8.9,37.5],[22,7.4,6]],'Parkir':[[98,30,108],[146,7,22]],'RORO':[[150,16,-96],[100,2,-28]],'Dari atas':[[70,330,22],[70,0,20]]};
let tw=null,walk=false;
function go(k,quick){setWalk(false);const[a,b]=P[k],asp=innerWidth/innerHeight,f=asp<1&&!/Kanopi|Dewan|Anjung/.test(k)?1.55:1,A=new THREE.Vector3(...a),B=new THREE.Vector3(...b);A.sub(B).multiplyScalar(f).add(B);cam.fov=/Kanopi|Dewan|Anjung/.test(k)?62:45;ctl.maxPolarAngle=/Kanopi|Dewan|Anjung/.test(k)?2.6:1.54;cam.updateProjectionMatrix();
if(quick||still){cam.position.copy(A);ctl.target.copy(B);ctl.update();return}tw={t:0,a:cam.position.clone(),b:ctl.target.clone(),A,B}}
const nav=$('nav');nav.innerHTML='<button id="bWalk" aria-pressed="false">Berjalan</button><button id="bMeas" aria-pressed="false">Ukur</button><i></i>'+Object.keys(P).map(k=>`<button data-p="${k}">${k}</button>`).join('');
nav.onclick=e=>{const p=e.target.dataset.p;if(p)go(p)};
// panel
const pan=[['bView','pView'],['bStudy','pStudy']];pan.forEach(([b,p])=>$(b).onclick=()=>{const on=!$(p).classList.contains('open');pan.forEach(([x,y])=>{const v=y===p&&on;$(y).classList.toggle('open',v);$(x).setAttribute('aria-pressed',v)})});
$('layers').innerHTML=LAY.map(([n],i)=>`<label class="r"><span>${n}</span><input type="checkbox" id="lay${i}" checked></label>`).join('');
$('layers').onchange=e=>layer(+e.target.id.slice(3),e.target.checked);$('time').onclick=e=>e.target.dataset.t&&setTime(e.target.dataset.t);$('tide').oninput=e=>tide(e.target.value);$('ev').onchange=$('wire').onchange=looks;$('colv').onchange=e=>{if(col)col.visible=e.target.checked};
// klik: butiran / ukur
const ray=new THREE.Raycaster(),mouse=new THREE.Vector2();let hl=[],meas=false,mp=[],mline=null,down=null;
const hint=t=>{$('hint').textContent=t||'';$('hint').style.display=t?'block':'none'};
const hlM=new THREE.MeshBasicMaterial({color:0xffb62e,transparent:true,opacity:.42,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});
function hit(e){mouse.set(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2);ray.setFromCamera(mouse,cam);return ray.intersectObjects(pick.filter(m=>m.visible),false)[0]}
function clearH(){hl.forEach(h=>S.remove(h));hl=[];$('info').style.display='none'}
const BK={foto:'Berdasarkan foto tapak',lukisan:'Berdasarkan lukisan rasmi',anggaran:'Anggaran, tiada rujukan awam'},VAR={foto:'--foto',lukisan:'--lukisan',anggaran:'--anggaran'};
canvas.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY,performance.now()]});
canvas.addEventListener('pointerup',e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>6||performance.now()-down[2]>500)return;const h=hit(e);
if(meas){if(!h)return;if(mp.length>1)mp=[];mp.push(h.point.clone());if(mline)S.remove(mline);mline=new THREE.Group();mp.forEach(p=>{const s=new THREE.Mesh(new THREE.SphereGeometry(.3,12,8),new THREE.MeshBasicMaterial({color:0xd4145a,depthTest:false}));s.position.copy(p);s.renderOrder=9;mline.add(s)});if(mp.length>1){const l=new THREE.Line(new THREE.BufferGeometry().setFromPoints(mp),new THREE.LineBasicMaterial({color:0xd4145a,depthTest:false}));l.renderOrder=9;mline.add(l);$('tag').textContent=mp[0].distanceTo(mp[1]).toFixed(2)+' m'}S.add(mline);hint(mp.length>1?'Klik titik baharu untuk ukur semula':'Klik titik kedua');return}
clearH();if(!h)return;const u=h.object.userData,en=u.L[h.instanceId??0],d=en.d,box=new THREE.Box3();let tr=0;
pick.forEach(m=>m.userData.L.forEach((x,i)=>{if(x.n!==en.n)return;const g=m.geometry;tr+=(g.index?.count||0)/3;g.boundingBox||g.computeBoundingBox();box.union(g.boundingBox.clone().applyMatrix4(x.o.matrixWorld));const q=new THREE.Mesh(g,hlM);q.matrixAutoUpdate=false;q.matrix.copy(x.o.matrixWorld);if(d.kumpulan==='Kapal')q.matrix.elements[13]+=st.tide+2.7;S.add(q);hl.push(q)}));
const s=box.getSize(new THREE.Vector3());$('iT').textContent=d.label||en.n;$('iB').textContent='';const k=document.createElement('span');k.className='k';k.style.background=`var(${VAR[d.bukti]||'--anggaran'})`;$('iB').append(k,BK[d.bukti]||'');$('iD').textContent=`${s.x.toFixed(1)} × ${s.z.toFixed(1)} m, tinggi ${s.y.toFixed(1)} m · ${Math.round(tr).toLocaleString('ms-MY')} segi tiga`;$('iN').textContent=en.n;$('info').style.display='block'});
$('iX').onclick=clearH;
$('bMeas').onclick=()=>{meas=!meas;$('bMeas').setAttribute('aria-pressed',meas);mp=[];if(mline)S.remove(mline);mline=null;hint(meas?'Klik titik pertama':'');clearH()};
// berjalan
const keys={},pos=new THREE.Vector3(26.5,0,-52);let yaw=0,pit=.05,vy=0,joy=[0,0];
function setWalk(v){if(v===walk)return;walk=v;$('bWalk').setAttribute('aria-pressed',v);ctl.enabled=!v;$('stick').style.display=v&&touch?'block':'none';if(v){tw=null;clearH();cam.fov=68;cam.updateProjectionMatrix();pos.set(26.5,.1,-52);yaw=0;yaw=Math.PI;pit=.08;hint(touch?'Kayu bedik untuk berjalan, seret skrin untuk memandang':'WASD atau anak panah untuk berjalan, Shift untuk lari, seret untuk memandang');setTimeout(()=>walk&&hint(''),6000);canvas.focus()}else{hint('');ctl.target.copy(cam.position).add(new THREE.Vector3(0,0,-1).applyQuaternion(cam.quaternion).multiplyScalar(14))}}
$('bWalk').onclick=()=>setWalk(!walk);
addEventListener('keydown',e=>{keys[e.code]=1;if(walk&&/Arrow|Space/.test(e.code))e.preventDefault()});addEventListener('keyup',e=>keys[e.code]=0);addEventListener('blur',()=>{for(const k in keys)keys[k]=0});
let lk=null;canvas.addEventListener('pointerdown',e=>{if(walk&&!lk){lk=[e.pointerId,e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)}});canvas.addEventListener('pointermove',e=>{if(!walk||!lk||lk[0]!==e.pointerId)return;yaw+=(e.clientX-lk[1])*.0042;pit=Math.max(-1.2,Math.min(1.3,pit+(e.clientY-lk[2])*.0042));lk=[e.pointerId,e.clientX,e.clientY]});for(const x of['pointerup','pointercancel'])canvas.addEventListener(x,e=>{if(lk&&lk[0]===e.pointerId)lk=null});
{const s=$('stick'),i=s.firstElementChild;const mv=e=>{const b=s.getBoundingClientRect();let x=(e.clientX-b.left-60)/50,y=(e.clientY-b.top-60)/50;const l=Math.hypot(x,y);if(l>1){x/=l;y/=l}joy=[x,-y];i.style.transform=`translate(${x*36}px,${y*36}px)`};s.onpointerdown=e=>{s.setPointerCapture(e.pointerId);mv(e)};s.onpointermove=e=>{if(e.buttons)mv(e)};s.onpointerup=s.onpointercancel=()=>{joy=[0,0];i.style.transform=''}}
const DN=new THREE.Vector3(0,-1,0),rc=new THREE.Raycaster();
function stepWalk(dt){const was=pos.clone();let f=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0)+joy[1],s=(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0)+joy[0];const v=(keys.ShiftLeft||keys.ShiftRight?9:4)*dt;
const F=new THREE.Vector3(-Math.sin(yaw),0,-Math.cos(yaw)),Q=new THREE.Vector3(-F.z,0,F.x),m=F.multiplyScalar(f).add(Q.multiplyScalar(s));if(m.lengthSq()>1)m.normalize();
if(col&&m.lengthSq()>1e-5)for(const ax of['x','z']){const d=Math.sign(m[ax]);if(!d)continue;const dir=new THREE.Vector3();dir[ax]=d;let ok=true;for(const h of[.75,1.5]){rc.set(new THREE.Vector3(pos.x,pos.y+h,pos.z),dir);rc.far=.4+Math.abs(m[ax]*v);if(rc.intersectObject(col,true).length)ok=false}if(ok)pos[ax]+=m[ax]*v}
if(col){rc.set(new THREE.Vector3(pos.x,pos.y+.8,pos.z),DN);rc.far=60;const h=rc.intersectObject(col,true)[0];if(h){const g=h.point.y;if(g>pos.y-.45){pos.y+=(g-pos.y)*Math.min(1,dt*14);vy=0}else{vy-=12*dt;pos.y=Math.max(g,pos.y+vy*dt)}}else pos.copy(was)}
cam.position.set(pos.x,pos.y+1.65,pos.z);cam.rotation.set(pit,yaw,0,'YXZ')}
function size(){R.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix()}addEventListener('resize',size);size();
let last=performance.now();function frame(n){const dt=Math.min(.05,(n-last)/1000);last=n;if(tw){tw.t=Math.min(1,tw.t+dt/1.5);const e=tw.t<.5?4*tw.t**3:1-((-2*tw.t+2)**3)/2;cam.position.lerpVectors(tw.a,tw.A,e);ctl.target.lerpVectors(tw.b,tw.B,e);if(tw.t>=1)tw=null}
if(walk)stepWalk(dt);else ctl.update();if(!still){wt.offset.x=n*2.2e-5;wt.offset.y=n*1.3e-5}
if(mp.length>1){const v=mp[0].clone().lerp(mp[1],.5).project(cam),t=$('tag');t.style.display=v.z<1?'block':'none';t.style.left=(v.x+1)/2*innerWidth+'px';t.style.top=(1-v.y)/2*innerHeight+'px'}else $('tag').style.display='none';
R.render(S,cam)}
canvas.addEventListener('pointerdown',()=>tw=null);canvas.addEventListener('wheel',()=>tw=null,{passive:true});
async function start(d){go('Udara',true);setTime('siang');try{const L=new GLTFLoader(),buf=await grab(MODEL,p=>{$('lb').style.width=Math.min(100,p*100)+'%';$('lt').textContent=`Memuatkan model jeti, ${Math.min(100,Math.round(p*100))}%`});ingest((await L.parseAsync(buf,'')).scene);tide(-2.7);setTime('siang');
if(d&&d.c){cam.position.fromArray(d.c);ctl.target.fromArray(d.t);setTime(d.time in TIMES?d.time:'siang');$('tide').value=d.tide;tide(d.tide);for(const i in d.hid)if(d.hid[i]&&LAY[i]){$('lay'+i).checked=false;layer(+i,false)}$('ev').checked=!!d.ev;$('wire').checked=!!d.wire;looks()}
R.setAnimationLoop(frame);$('load').remove();window.jeti={stepWalk,keys,go,setTime,tide,cam,ctl,layer,looks,setWalk,pos,R,S,frame,total:()=>total};
col=(await L.parseAsync(await grab(COL),'')).scene;col.traverse(o=>{if(o.isMesh)o.material=colMat});colMat.side=2;col.visible=false;S.add(col);col.updateMatrixWorld(true);window.jeti.ready=true}
catch(e){$('lt').textContent='Model gagal dimuatkan. Muat semula halaman ini. ('+e.message+')'}}
start({});

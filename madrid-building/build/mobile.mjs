// node mobile.mjs in.glb out.glb  -> the phone version of a finished GLB: fine meshes with fewer triangles, nothing a phone never draws
import {NodeIO} from '@gltf-transform/core'; import {EXTMeshoptCompression,KHRMeshQuantization} from '@gltf-transform/extensions'; import {prune,quantize,reorder,weld,dequantize,simplifyPrimitive,compactPrimitive} from '@gltf-transform/functions'; import {MeshoptEncoder,MeshoptDecoder,MeshoptSimplifier} from 'meshoptimizer'; import fs from 'fs';
await Promise.all([MeshoptEncoder.ready,MeshoptDecoder.ready,MeshoptSimplifier.ready]); console.warn=()=>{}; const [,,a,b]=process.argv;
const io=new NodeIO().registerExtensions([EXTMeshoptCompression,KHRMeshQuantization]).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder}); const d=await io.read(a); d.setLogger({debug(){},info(){},warn(){},error:console.error}); const city=/city/.test(a);
await d.transform(dequantize({pattern:/^(POSITION|NORMAL|TEXCOORD_\d)$/})); let t0=0,t1=0; const stat={};
// [ratio, largest error in metres] by name; null = leave out
const rule=(g,m,lm,n)=>{
  if(city){if(/^tree[012]$/.test(g))return null; if(g==='lm')return /^gate/.test(m)?[.30,.02]:[1]; if(/^C(?!bus|moto)/.test(g))return /tire|rubber|alloy|carpaint|carglass|black|chrome/.test(m)&&n>300?[.45,.004]:[1]; if(/^(lamp|cafe|umbrella|bench|bin|bollard|traffic|busstop|metro|C)/.test(g)&&n>200)return[.4,.008]; return[1]}
  if(lm||n<240)return[1]; if(/foliage/.test(m))return[.45,.012]; if(g==='shell'||g==='ceil')return[.6,.004]; return[.38,.006]};
for(const nd of d.getRoot().listNodes()){const me=nd.getMesh(); if(!me)continue; const nm=(nd.getExtras().name||nd.getName()).split('|'),[g,m,k]=nm; for(const p of me.listPrimitives()){const I=p.getIndices(); if(!I)continue; const n=I.getCount()/3,r=rule(g,m,k==='lm',n); t0+=n;
  if(!r){nd.dispose();stat[g]=0;break}
  if(r[0]<1){const s=nd.getWorldScale()[0]||1,q=p.getAttribute('POSITION'),lo=q.getMin([]),hi=q.getMax([]),ext=Math.max(...hi.map((v,i)=>v-lo[i]))*s; simplifyPrimitive(p,{simplifier:MeshoptSimplifier,ratio:r[0],error:r[1]/ext,lockBorder:false})}
  t1+=p.getIndices().getCount()/3}}
// plain texture coordinates in steps of 1/512 instead of full floats: no visible difference, packs far better
for(const q of d.getRoot().listAccessors())if(q.getType()==='VEC2'&&q.getArray() instanceof Float32Array&&q.getMax([]).concat(q.getMin([])).some(v=>v>1||v<0)){const A=q.getArray();for(let i=0;i<A.length;i++)A[i]=Math.round(A[i]*512)/512}
await d.transform(prune({keepExtras:true,keepLeaves:false,keepAttributes:true}),weld(),reorder({encoder:MeshoptEncoder}),quantize({quantizePosition:city?16:15,quantizeNormal:8,quantizeTexcoord:16,quantizeColor:8,quantizeGeneric:8,pattern:/^(POSITION|NORMAL|TEXCOORD_\d)$/}));
d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE}); await io.write(b,d); console.log(b.split('/').pop(),Math.round(t0/1e3)+'k ->',Math.round(t1/1e3)+'k',(fs.statSync(a).size/1e6).toFixed(2),'->',(fs.statSync(b).size/1e6).toFixed(2),'MB');

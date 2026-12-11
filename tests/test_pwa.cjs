const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const root='apps/web/dist/';
test('manifest limits installation to app scope and has PNG icons',()=>{
 const m=JSON.parse(fs.readFileSync(root+'manifest.webmanifest','utf8'));
 assert.equal(m.id,'/app/');assert.equal(m.scope,'/app/');assert.equal(m.start_url,'/app/');assert.equal(m.display,'standalone');
 for(const n of [192,512]){
  const icon=m.icons.find(i=>i.sizes===n+'x'+n);
  assert.equal(icon.type,'image/png');assert.equal(icon.src,'icon-'+n+'.png');
  const b=fs.readFileSync(root+icon.src);assert.equal(b.subarray(0,8).toString('hex'),'89504e470d0a1a0a');
  assert.equal(b.readUInt32BE(16),n);assert.equal(b.readUInt32BE(20),n);
 }
});
function worker(){
 const handlers={},calls=[];
 vm.runInNewContext(fs.readFileSync(root+'sw.js','utf8'),{URL,self:{location:{origin:'https://localhost:7043'},addEventListener:(n,h)=>handlers[n]=h},fetch:(r,o)=>{calls.push([r,o.cache]);return Promise.resolve('network');}});
 function invoke(url,method='GET'){let response;handlers.fetch({request:{url,method},respondWith:p=>response=p});return response;}
 return {invoke,calls};
}
test('worker forwards app GET without caching',async()=>{
 const w=worker();assert.equal(await w.invoke('https://localhost:7043/app/'),'network');assert.equal(w.calls.length,1);assert.equal(w.calls[0][1],'no-store');
});
test('worker does not intercept authentication, API, cross-origin or POST',()=>{
 const w=worker();
 for(const url of ['/auth/session','/auth/logout','/callback','/api/v1/catalog','/app-other/'])assert.equal(w.invoke('https://localhost:7043'+url),undefined);
 assert.equal(w.invoke('https://lotogames.us.auth0.com/app/'),undefined);assert.equal(w.invoke('https://localhost:7043/app/','POST'),undefined);assert.equal(w.calls.length,0);
});

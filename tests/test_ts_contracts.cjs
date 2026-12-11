const assert=require('node:assert/strict');const test=require('node:test');const path=require('node:path');const {parseCatalog,parsePlayers,validDemoAlias}=require(path.resolve(process.env.LOTO_TS_OUTPUT,'contracts.js'));
test('valid catalog',()=>assert.deepEqual(parseCatalog([{id:'a',name:'A',mode:'synthetic'}]),[{id:'a',name:'A',mode:'synthetic'}]));
test('reject catalog mode',()=>assert.throws(()=>parseCatalog([{id:'a',name:'A',mode:'production'}])));
test('reject non-array',()=>assert.throws(()=>parseCatalog({})));
test('valid synthetic player',()=>assert.equal(parsePlayers([{id:'a',publicAlias:'DEMO-A',synthetic:true}])[0].synthetic,true));
test('reject real player',()=>assert.throws(()=>parsePlayers([{id:'a',publicAlias:'A',synthetic:false}])));
test('alias validation',()=>{assert.equal(validDemoAlias('DEMO-abc_1'),true);assert.equal(validDemoAlias('DEMO-'),false);assert.equal(validDemoAlias('DEMO-abc\n'),false);assert.equal(validDemoAlias('Real'),false)});

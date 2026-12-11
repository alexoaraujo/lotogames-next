const test=require('node:test'), assert=require('node:assert/strict'),path=require('node:path');
const {parseWebSession}=require(path.join(process.env.LOTO_TS_OUTPUT,'webSession.js'));
test('web session accepts only mapped roles and CSRF',()=>{for(const role of ['admin','auditor'])assert.deepEqual(parseWebSession({role,csrf:'x'.repeat(32)}),{role,csrf:'x'.repeat(32)});});
test('web session rejects missing or invalid fields',()=>{for(const v of [null,[],{}, {role:'guest',csrf:'x'.repeat(32)}, {role:'admin',csrf:''},{role:'admin',csrf:'x'.repeat(4097)}])assert.throws(()=>parseWebSession(v));});
test('web session rejects leaked token or additional properties',()=>assert.throws(()=>parseWebSession({role:'admin',csrf:'x'.repeat(32),accessToken:'synthetic'})));

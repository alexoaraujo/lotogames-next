const test=require('node:test'),assert=require('node:assert/strict'),path=require('node:path');const {reportRows,formatCell,sessionPath}=require(path.join(process.env.LOTO_TS_OUTPUT,'reports.js'));
test('array rows',()=>assert.deepEqual(reportRows([{id:'a'}]),[{id:'a'}]));
test('summary object',()=>assert.deepEqual(reportRows({journals:1}),[{journals:1}]));
test('reject scalar',()=>assert.throws(()=>reportRows(1)));
test('reject mixed array',()=>assert.throws(()=>reportRows([{},1])));
test('preserve decimal',()=>assert.equal(formatCell('0.1000'),'0.1000'));
test('session route validation',()=>{assert.equal(sessionPath('50000000-0000-4000-8000-000000000001'),'/api/v1/sessions/50000000-0000-4000-8000-000000000001');assert.throws(()=>sessionPath('../admin'));});

import {loadPyodide} from '../runtime/pyodide.mjs';
import {readFileSync,readdirSync} from 'node:fs';
import assert from 'node:assert/strict';
const py=await loadPyodide({indexURL:new URL('../runtime/',import.meta.url).pathname,fullStdLib:false});
await py.loadPackage('sqlite3');
py.FS.mkdir('/humanova');for(const f of readdirSync('engine').filter(x=>x.endsWith('.py')))py.FS.writeFile('/humanova/'+f,readFileSync('engine/'+f));
py.runPython("import sys;sys.path.insert(0,'/humanova');import cloud_bridge as bridge");
const call=(url,method='GET',body='')=>{py.globals.set('url',url);py.globals.set('method',method);py.globals.set('body',body);return JSON.parse(py.runPython('bridge.render(method,url,body)'));};
for(const p of ['/dynamic','/quests','/cognition','/interests','/coach','/rescue','/practice','/pathways','/growth','/memory','/results','/backup'])assert.equal(call(p).status,200,p);
for(const slug of ['digital-logic','ohm-law','gpio','binary','frequency']){const r=call('/studio/open','POST','slug='+slug);assert.equal(r.status,303);assert.match(call(r.location).html,/Check understanding/);}
assert.match(call('/dynamic/check','POST','id=1&variant=0&answer=wrong').html,/Not quite yet/);
assert.match(call('/dynamic/check','POST','id=1&variant=1&answer=0').html,/Next spaced review/);
assert.equal(JSON.parse(py.runPython('bridge.summary()')).lessons.length,5);
console.log('12 workspace routes, all 5 labs, adaptive feedback and spaced review passed in WebAssembly.');

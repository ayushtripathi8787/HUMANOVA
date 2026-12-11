let py,revision,initializing,conflict=false;
const db='/workspace.db';
async function checked(r){
  if(r.status===401||r.status===403||r.redirected)throw Error('Sign in with your ChatGPT account, then reload this page.');
  if(!r.ok)throw Error('Cloud storage is unavailable. Check your connection and retry.');
  return r;
}
async function init(){
  const [source,snapshot]=await Promise.all([fetch('/engine.zip').then(checked),fetch('/api/workspace',{cache:'no-store'}).then(checked)]);
  importScripts('/runtime/pyodide.js');
  py=await loadPyodide({indexURL:new URL('/runtime/',location.href).href,fullStdLib:false});
  await py.loadPackage('sqlite3');
  py.unpackArchive(await source.arrayBuffer(),'zip',{extractDir:'/humanova'});
  const bytes=new Uint8Array(await snapshot.arrayBuffer());
  if(bytes.length)py.FS.writeFile(db,bytes);
  revision=snapshot.headers.get('etag');
  py.runPython("import sys;sys.path.insert(0,'/humanova');import cloud_bridge as bridge");
}
async function run(m){
  if(!initializing)initializing=init().catch(e=>{initializing=null;throw e;});
  await initializing;
  if(conflict)throw Error('Another device saved newer progress. Reload this page before continuing.');
  if(m.command==='summary')return {summary:JSON.parse(py.runPython('bridge.summary()'))};
  if(m.command==='backup')return {bytes:py.FS.readFile(db)};
  const write=m.method==='POST',before=write?py.FS.readFile(db):null;
  try{
    py.globals.set('method',m.method);py.globals.set('url',m.url);py.globals.set('body',m.body||'');
    const view=JSON.parse(py.runPython('bridge.render(method,url,body)'));
    const summary=JSON.parse(py.runPython('bridge.summary()'));
    if(write&&view.status<400){
      const headers={'Content-Type':'application/vnd.sqlite3',...(revision?{'If-Match':revision}:{'If-None-Match':'*'})};
      const r=await fetch('/api/workspace',{method:'PUT',headers,body:py.FS.readFile(db)});
      if(r.status===412){conflict=true;throw Error('Another tab or device saved newer progress. Reload the page to continue.');}
      await checked(r);revision=r.headers.get('etag');if(!revision)throw Error('Cloud storage did not confirm this save.');
    }
    return {view,summary};
  }catch(e){if(before)py.FS.writeFile(db,before);throw e;}
}
let queue=Promise.resolve();
onmessage=({data})=>{queue=queue.then(async()=>{try{postMessage({id:data.id,...await run(data)});}catch(e){postMessage({id:data.id,error:e.name==='PythonError'?'The activity could not be opened. Reload and retry.':e.message});}});};

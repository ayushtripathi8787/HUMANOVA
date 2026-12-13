// Public Pages has no server-side workspace. Store each SQLite snapshot locally.
const runtime='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
const files=[
  "app.py",
  "career_coach.py",
  "career_detail.py",
  "cloud_bridge.py",
  "cognition.py",
  "dynamic_learning.py",
  "future_routes.py",
  "growth.py",
  "hai.py",
  "integrations.py",
  "interests.py",
  "learning_path.py",
  "skill_quest.py",
  "video_rescue.py"
];
let py, storage, opening, revision=0;
const path='/workspace.db';

async function openStorage() {
  return new Promise((resolve,reject)=>{
    const request=indexedDB.open('humanova-learning-studio',1);
    request.onupgradeneeded=()=>request.result.createObjectStore('workspace');
    request.onsuccess=()=>resolve(request.result);
    request.onerror=()=>reject(new Error('Allow browser storage to use the studio.'));
  });
}
function snapshot(bytes) {
  return new Promise((resolve,reject)=>{
    const tx=storage.transaction('workspace',bytes?'readwrite':'readonly');
    const store=tx.objectStore('workspace');
    const read=store.get('current');
    let result, conflict=false;
    read.onsuccess=()=>{
      result=read.result;
      if (!bytes) return;
      if ((result?.revision||0)!==revision) {
        conflict=true;
        tx.abort();
        return;
      }
      store.put({revision:revision+1,bytes},'current');
    };
    tx.oncomplete=()=>resolve(result);
    tx.onabort=()=>reject(new Error(conflict?'A different tab saved newer progress. Reload to continue.':'Could not access your saved work. Check your browser storage.'));
  });
}
async function open() {
  storage=await openStorage();
  const last=await snapshot();
  revision=last?.revision||0;
  try {
    importScripts(runtime+'pyodide.js');
    py=await loadPyodide({indexURL:runtime,fullStdLib:false});
    py.FS.mkdir('/humanova');
    await Promise.all([py.loadPackage('sqlite3'),...files.map(async file=>{
      const source=await fetch('learning-studio/engine/'+file);
      if (!source.ok) throw Error(file);
      py.FS.writeFile('/humanova/'+file,await source.text());
    })]);
    if (last) py.FS.writeFile(path,last.bytes);
    py.runPython("import sys;sys.path.insert(0,'/humanova');import cloud_bridge as bridge;bridge.summary()");
  } catch {
    throw Error('The learning engine needs an internet connection and access to cdn.jsdelivr.net. Check your network, then reload.');
  }
}
async function run(message) {
  opening??=open().catch(error=>{opening=null;throw error;});
  await opening;
  if (message.command==='backup') return {bytes:py.FS.readFile(path)};
  const write=message.method==='POST';
  const before=write?py.FS.readFile(path):null;
  try {
    for (const key of ['url','method','body']) py.globals.set(key,message[key]||'');
    const view=JSON.parse(py.runPython('bridge.render(method,url,body)'));
    const summary=JSON.parse(py.runPython('bridge.summary()'));
    if (write && view.status<400) {
      await snapshot(py.FS.readFile(path));
      revision++;
    }
    return {view,summary};
  } catch(error) {
    if (before) py.FS.writeFile(path,before);
    throw error;
  }
}
let queue=Promise.resolve();
self.onmessage=({data})=>{
  queue=queue.then(async()=>{
    try {postMessage({id:data.id,...await run(data)});}
    catch (e) {postMessage({id:data.id,error:e.name==='PythonError'?'This activity could not load. Please try again.':e.message});}
  });
};

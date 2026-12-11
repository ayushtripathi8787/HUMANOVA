import http from 'node:http';
import {existsSync,statSync,createReadStream} from 'node:fs';
import {resolve,extname} from 'node:path';
import {createHash} from 'node:crypto';
import {workspace} from '../server/worker.js';
const objects=new Map(),BUCKET={async get(k){return objects.get(k)||null;},async put(k,data,{onlyIf}){
 const v=objects.get(k);if((onlyIf.has('If-None-Match')&&v)||(onlyIf.has('If-Match')&&v?.httpEtag!==onlyIf.get('If-Match')))return null;
 const obj={body:data,httpEtag:'"'+createHash('md5').update(new Uint8Array(data)).digest('hex')+'"'};objects.set(k,obj);return obj;}};
const root=resolve('dist/client');const p=process.argv.indexOf('--port');
http.createServer(async(req,res)=>{try{
 const path=new URL(req.url,'http://localhost').pathname;
 if(path==='/api/workspace'){const list=[];for await(const b of req)list.push(b);const headers={...req.headers,'oai-authenticated-user-id':'preview-only'};
 const r=await workspace(new Request((req.headers.origin||'http://localhost')+path,{method:req.method,headers,...(req.method==='PUT'?{body:Buffer.concat(list)}:{})}),{BUCKET});res.writeHead(r.status,Object.fromEntries(r.headers));res.end(Buffer.from(await r.arrayBuffer()));return;}
 const file=extname(path)?resolve(root,'.'+path):root+'/index.html';if(!file.startsWith(root+'/')||!existsSync(file)){res.writeHead(404).end();return;}
 const types={'.wasm':'application/wasm','.js':'application/javascript','.css':'text/css','.html':'text/html','.svg':'image/svg+xml','.mp4':'video/mp4','.json':'application/json'};
 res.setHeader('Content-Type',types[extname(file)]||'application/octet-stream');res.setHeader('Content-Length',statSync(file).size);createReadStream(file).pipe(res);
 }catch{res.writeHead(500).end();}}).listen(Number(p>=0?process.argv[p+1]:process.env.PORT||5173),'0.0.0.0');

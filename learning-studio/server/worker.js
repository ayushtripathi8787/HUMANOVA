const noCache={'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'};
function msg(body,status){return new Response(body,{status,headers:noCache});}
export async function workspace(request,env){
  const user=request.headers.get('oai-authenticated-user-id');
  if(!user)return msg('Sign in to continue.',401);
  if(!env.BUCKET)return msg('Storage unavailable.',503);
  const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(user));
  const key='accounts/'+Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,'0')).join('')+'/workspace.db';
  if(request.method==='GET'){
    const obj=await env.BUCKET.get(key);if(!obj)return new Response(null,{status:204,headers:noCache});
    return new Response(obj.body,{headers:{...noCache,'Content-Type':'application/vnd.sqlite3',ETag:obj.httpEtag}});
  }
  if(request.method!=='PUT')return msg('Method not allowed',405);
  if(request.headers.get('Origin')!==new URL(request.url).origin)return msg('Origin mismatch',403);
  if(request.headers.get('Content-Type')!=='application/vnd.sqlite3')return msg('Invalid type',415);
  const match=request.headers.get('If-Match'),first=request.headers.get('If-None-Match')==='*';
  if(Boolean(match)===first||(match&&!/^"[a-f0-9]{32}(-\d+)?"$/i.test(match)))return msg('Expected a valid revision',428);
  const max=50*1024*1024;const n=Number(request.headers.get('Content-Length'));
  if(!n||n>max)return msg('Invalid size',413);
  const body=await request.arrayBuffer();
  if(body.byteLength!==n||body.byteLength<100||new TextDecoder().decode(body.slice(0,16))!=='SQLite format 3\0')return msg('Invalid database',422);
  const obj=await env.BUCKET.put(key,body,{onlyIf:new Headers(first?{'If-None-Match':'*'}:{'If-Match':match})});
  if(!obj)return msg('A newer version exists',412);
  return new Response(null,{status:204,headers:{...noCache,ETag:obj.httpEtag}});
}
export default {async fetch(request,env){
 const path=new URL(request.url).pathname;
 if(path==='/api/workspace')return workspace(request,env);
 if(!['HEAD','GET'].includes(request.method))return msg('Method not allowed',405);
 if(path.startsWith('/api/'))return msg('Unknown endpoint',404);
 if(path in EMBEDDED){const item=EMBEDDED[path];const bytes=Uint8Array.from(atob(item[1]),c=>c.charCodeAt(0));return new Response(request.method==='HEAD'?null:bytes,{headers:{'Content-Type':item[0],'Cache-Control':'private, max-age=600'}});}
 if(path.startsWith('/runtime/') && RUNTIME_FILES.includes(path.slice(9))){
   if(env.ASSETS){const r=await env.ASSETS.fetch(request);if(r.ok)return r;}
   return fetch('https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'+path.slice(9));
 }
 if(/\.[a-z0-9]+$/i.test(path))return msg('Asset unavailable',404);
 return new Response(request.method==='HEAD'?null:SHELL,{headers:{...noCache,'Content-Type':'text/html; charset=utf-8','Referrer-Policy':'no-referrer'}});
}};

from pathlib import Path
import shutil,zipfile,json,hashlib,base64,mimetypes
d=Path(__file__).resolve().parents[1];out=d/'dist';client=out/'client'
if out.exists():shutil.rmtree(out)
shutil.copytree(d/'web',client)
# A returning browser can have an earlier copy of the studio controls cached.
page=client/'index.html'
markup=page.read_text()
for asset in ('studio.css','studio.js'):
    version=hashlib.sha256((client/asset).read_bytes()).hexdigest()[:12]
    markup=markup.replace(f'"/{asset}"',f'"/{asset}?v={version}"')
page.write_text(markup)
runtime=d/'runtime';rec=json.loads((runtime/'pyodide-lock.json').read_text())['packages']['sqlite3']
assert hashlib.sha256((runtime/rec['file_name']).read_bytes()).hexdigest()==rec['sha256']
files=['pyodide.js','pyodide.asm.js','pyodide.asm.wasm','python_stdlib.zip','pyodide-lock.json',rec['file_name']]
(client/'runtime').mkdir()
for name in files:shutil.copy(runtime/name,client/'runtime'/name)
with zipfile.ZipFile(client/'engine.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted((d/'engine').glob('*.py')):z.write(p,p.name)
 z.write(d/'engine/brand.svg','brand.svg')
embed={}
for p in client.rglob('*'):
 if p.is_file() and 'runtime' not in p.parts and p.name!='index.html':
  embed['/'+str(p.relative_to(client))]=[mimetypes.guess_type(p.name)[0] or 'application/octet-stream',base64.b64encode(p.read_bytes()).decode()]
(out/'server').mkdir()
(out/'server/index.js').write_text('const SHELL='+json.dumps((client/'index.html').read_text())+';\nconst EMBEDDED='+json.dumps(embed)+';\nconst RUNTIME_FILES='+json.dumps(files)+';\n'+(d/'server/worker.js').read_text())
(out/'.openai').mkdir();shutil.copy(d/'.openai/hosting.json',out/'.openai/hosting.json')

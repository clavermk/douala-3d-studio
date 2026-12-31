"""Download only approved public GLB dependencies, never private media or protected refs."""
from pathlib import Path
import urllib.request,json,hashlib
p=Path(__file__).resolve().parent;d=p/'assets';d.mkdir(exist_ok=True)
for name,v in json.loads((p/'asset-manifest.json').read_text()).items():
 target=d/name
 if target.exists():data=target.read_bytes()
 else:
  with urllib.request.urlopen('https://raw.githubusercontent.com/clavermk/douala-3d-studio/'+v['ref']+'/'+v['path'], timeout=30) as f:data=f.read()
 if hashlib.sha256(data).hexdigest()!=v['sha256']:raise RuntimeError('Unexpected SHA-256: '+name)
 if not target.exists():target.write_bytes(data)
 print('Verified',name)

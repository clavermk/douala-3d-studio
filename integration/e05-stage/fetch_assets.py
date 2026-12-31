"""Restore only the exact public GLBs used by the E05 stage. No audio or credentials."""
from pathlib import Path
import urllib.request, hashlib
ROOT=Path(__file__).resolve().parent/'assets';ROOT.mkdir(exist_ok=True)
REPO='https://raw.githubusercontent.com/clavermk/douala-3d-studio/'
orig='31ed68709dda1f30f585a59e0cca124685ab773a';chars='a3052a8046beed328b3bb33f528893ed229823f2'
items={
 'Huncho.glb':(orig,'Huncho.glb','20f9fc38872cbf585d4d8ce840e48a2713bd4294148577aa44b14a2ff5355add'),
 'Papatche.glb':(orig,'Papatche.glb','289764ca57cf630ae274040a9a8aff0e8aea4965e3f83aa1ab477d78204e0c7a'),
 'ciel_ekiee.glb':('08c68e41cf372f6042db3ee97517e126d1517c1a','assets/city/ciel_ekiee/ciel_ekiee.glb','9817945d5c7c60269848bde43be3823d184f4a8e311a44cef8d0ce897d8ec601'),
 'rue_pilote.glb':('dba7817d0b9f6da78207a3827862ec396d86e5e8','assets/city/rue_pilote/rue_pilote.glb','05c77f3f669e2bcffe93a544d5a0896d349cfce1f5f05e16bacbe9bf0cd87ea5'),
 'celeste.glb':('5f2ebcbf0163640de1a3a1eba315a42f9502d926','assets/characters/celeste/celeste.glb','d3df4bd288cd7d2ebcc490b9c449d1415edac9ac38ec1aefaabd6536a93197f6'),
 'macron.glb':('c212f1de6cba31d933f747aff1fe8e54b3b995e3','assets/characters/macron/macron.glb','f4856073f90a640bbb836ff75b7dfd946e4728812870dc8d81b1787f5277001f'),
}
for name,sha in {'miracle':'c3a4088312f0a82d81abaabdf661451ceeb85cbde2fd15d963458e1bd738c2f1','pokam':'cba5ed599f09106235f6e747d19eb25bde8f5de5a1187ce40e68aefd9670e599','pnj_commercant':'39421ba634364c28ba37efc57775b53f630eb2e2fa0beb47d805419844e0393c','pnj_eleve':'b2725655251fce92b3d5e5d42b8bd3816601b717ca4293d5727d318bd74ab36e','pnj_taximan':'8ba8d6ba8f00e1c4fa9ff49e83a3013a858c4c470d1def10f1bd60d132630ad9','pnj_vendeuse_beignets':'d7c024fbc06d6fb4c19f20d7d0c7aae98fd21d9febe9a143820f9382d3edd9ae'}.items():
 items[name+'.glb']=(chars,'assets/characters/'+name+'/'+name+'.glb',sha)
for name,(ref,path,digest) in items.items():
 target=ROOT/name
 if target.exists():data=target.read_bytes()
 else:
  with urllib.request.urlopen(REPO+ref+'/'+path,timeout=30) as resp:data=resp.read()
 if hashlib.sha256(data).hexdigest()!=digest:raise RuntimeError('Unexpected SHA-256: '+name)
 if not target.exists():target.write_bytes(data)
 print('Verified',name)

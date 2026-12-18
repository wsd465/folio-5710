"""Restore FOLIO with Python 3.11+ using the adjacent, pinned parts.json."""
from pathlib import Path
import hashlib, json, os, sys, time, urllib.request, zipfile, shutil, re
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
url='https://github.com/wsd465/folio-5710/releases/download/v1.1/'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def validate(p,v):
 return p.is_file() and p.stat().st_size==v['bytes'] and sha(p)==v['sha256']
def check(root):
 n=0
 for row in (root/'SHA256SUMS.txt').read_text('utf-8-sig').splitlines():
  hh,rel=row.split('  ',1);p=(root/rel).resolve()
  if not p.is_relative_to(root) or not p.is_file() or sha(p)!=hh:raise ValueError(rel)
  n+=1
 for j in range(1,7):
  folder=root/'04_render'/f'SH0{j}0'
  if sorted(p.name for p in folder.glob('*.png'))!=[f'{k:04d}.png' for k in range(1,241)]:raise ValueError(str(folder))
 print('SHA256 OK',n,'files + SHA256SUMS.txt / 6 shots / 1440 frames',flush=True)
def restore(out,local=None):
 out=out.resolve();root=out/'BB-0556';cache=out/'downloads'
 cache.mkdir(exist_ok=True,parents=True)
 index=json.loads((here/'parts.json').read_text('utf8'))
 if len(index)!=19:raise ValueError('Expected 19 volumes')
 def fetch(v):
  name=v['name']
  if not re.fullmatch(r'FOLIO_[A-Za-z0-9_-]+\.zip\.\d{3}',name):raise ValueError(name)
  p=(local or cache)/name
  if validate(p,v):return p
  if local:raise ValueError('Missing or damaged part: '+name)
  tmp=p.with_suffix(p.suffix+'.partial')
  for attempt in range(6):
   try:
    with urllib.request.urlopen(url+name,timeout=150) as src, tmp.open('wb') as f:
     shutil.copyfileobj(src,f,1024*1024)
    if not validate(tmp,v):raise ValueError('Checksum error: '+name)
    os.replace(tmp,p);return p
   except Exception:
    if attempt==5:raise
    time.sleep(4*(attempt+1))
 seen=set()
 for volume in index:
  name=volume['name']
  if not re.fullmatch(r'FOLIO_[A-Za-z0-9_-]+\.zip',name):raise ValueError(name)
  z=cache/name
  if not validate(z,volume):
   with ThreadPoolExecutor(4) as pool:pieces=list(pool.map(fetch,volume['parts']))
   temp=z.with_suffix('.joining')
   with temp.open('wb') as o:
    for p in pieces:
     with p.open('rb') as f:shutil.copyfileobj(f,o,1024*1024)
   if not validate(temp,volume):raise ValueError(name)
   os.replace(temp,z)
  print('ZIP SHA256 OK',name,flush=True)
  with zipfile.ZipFile(z) as src:
   for info in src.infolist():
    target=(out/info.filename).resolve()
    if not target.is_relative_to(root) or target in seen or info.is_dir():raise ValueError(info.filename)
    seen.add(target);target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():
     with src.open(info) as f:
      if sha(target)!=hashlib.file_digest(f,'sha256').hexdigest():raise FileExistsError('Please use an empty destination: '+str(target))
     continue
    tmp=target.with_suffix(target.suffix+'.restoring')
    with src.open(info) as f,tmp.open('wb') as o:shutil.copyfileobj(f,o,1024*1024)
    os.replace(tmp,target)
 check(root)
if __name__=='__main__':
 if len(sys.argv)==3 and sys.argv[1]=='--check':check(Path(sys.argv[2]).resolve())
 elif len(sys.argv)==2:restore(Path(sys.argv[1]))
 elif len(sys.argv)==4 and sys.argv[2]=='--parts-dir':restore(Path(sys.argv[1]),Path(sys.argv[3]).resolve())
 else:raise SystemExit('python restore.py ./restored [--parts-dir ./parts]  OR  python restore.py --check ./restored/BB-0556')

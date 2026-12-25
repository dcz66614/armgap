import zipfile,os,hashlib
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=ROOT+"/release/P076_RELEASE.zip"
include=[]
for base,dirs,files in os.walk(ROOT):
    dirs[:]=[d for d in dirs if d not in ("__pycache__","frame_pages","cache","cache_pilot","drive",".pytest_cache")]
    for f in files:
        p=os.path.join(base,f); rel=os.path.relpath(p,ROOT)
        if rel.startswith("release/") or rel.endswith((".pyc",".aux",".log",".out")): continue
        include.append(rel)
include.sort()
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as z:
    for rel in include:
        info=zipfile.ZipInfo(rel,date_time=(2026,12,24,0,0,0)); info.external_attr=0o644<<16
        z.writestr(info,open(os.path.join(ROOT,rel),"rb").read())
data=open(OUT,"rb").read()
info=f"files={len(include)}\nbytes={len(data)}\nsha256={hashlib.sha256(data).hexdigest()}\n"
open(ROOT+"/release/RELEASE_INFO.txt","w").write(info); print(info)

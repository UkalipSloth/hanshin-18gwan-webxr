from pathlib import Path
import zipfile,json,hashlib
root=Path(r'D:\Desktop\한고미v2');folder=root/'output'/'Hangomi_v2_Restored';dest=root/'output'/'Hangomi_v2_Restored_Unrigged_Package.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(folder.rglob('*')):
  if p.is_file():z.write(p,str(Path(folder.name)/p.relative_to(folder)))
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 print(json.dumps({'zip':str(dest),'bytes':dest.stat().st_size,'files':len(z.infolist()),'fbx_sha256':hashlib.sha256((folder/'Hangomi_v2_Restored_Unrigged.fbx').read_bytes()).hexdigest()},ensure_ascii=False))

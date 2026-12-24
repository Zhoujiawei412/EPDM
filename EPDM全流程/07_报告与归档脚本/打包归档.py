from pathlib import Path
import zipfile
r=Path(__file__).resolve().parent.parent
z=r.parent/'EPDM全流程_当前实验.zip'
with zipfile.ZipFile(z,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as out:
 for f in r.rglob('*'):
  if f.name.startswith('~$') or f.suffix in ['.aux','.out','.toc','.pyc'] or not f.is_file() or f.relative_to(r).parts[0] in ('04_复现记录','__pycache__','node_modules','论文式实验报告'):continue
  out.write(f,f.relative_to(r.parent),compress_type=zipfile.ZIP_STORED if f.suffix.lower() in ['.pdf','.png','.jpg','.body'] else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None
 print(len(a.namelist()),z.stat().st_size)

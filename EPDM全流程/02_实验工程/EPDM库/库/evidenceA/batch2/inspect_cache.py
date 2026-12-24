from pathlib import Path
import json,subprocess,re
for p in Path('cache').glob('*/body'):
 b=p.read_bytes();k=p.parent.name
 if b.startswith(b'%PDF'):
  dest=p.parent/'raw.txt'
  if not dest.exists():subprocess.run(['pdftotext','-layout','-enc','UTF-8',str(p),str(dest)],stderr=subprocess.DEVNULL)
  print(k[:5],' '.join(dest.read_text(encoding='utf8').split())[:85])
 else:print(k[:5],len(b),b[:15])

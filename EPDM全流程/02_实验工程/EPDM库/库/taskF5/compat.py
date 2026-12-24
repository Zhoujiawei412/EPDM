from core import *
import re,subprocess
s=(P.parent/'taskD/verify2.cjs').read_text(encoding='utf8')
s=s.replace("require('./","require('../taskD/").replace("file='D2离线","file='../taskD/D2离线")
s=re.sub(r'await (?:on|off)\.screenshot\(\{path:.*?\}\);','',s)
assert 'screenshot' not in s
(P/'compat.cjs').write_text(s,encoding='utf8')
subprocess.run(['node','compat.cjs',sys.executable],cwd=P,check=True)

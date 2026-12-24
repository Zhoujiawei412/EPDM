from prepare import *
import sys,subprocess
d=R.parent/'taskD'
src=(d/'verify2.cjs').read_text(encoding='utf8')
src=src.replace("require('./","require('../taskD/").replace("file='D2离线","file='../taskD/D2离线")
(R/'verifycopy.cjs').write_text(src,encoding='utf8')
subprocess.run(['node','verifycopy.cjs',sys.executable],cwd=R,check=True)

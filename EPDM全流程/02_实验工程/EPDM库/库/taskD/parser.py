"""Keep B3's parser and HTTPS credentials on the loopback server only."""
import sys
from pathlib import Path
B=str(Path(__file__).resolve().parents[1]/'taskB')
if B not in sys.path:
    sys.path.append(B)
from service import dispatch

def parse_request(text,online=False):
    result=dispatch('/parse',{'text':text,'online':online})

    # Preserve the user's text. Only expand numeric loss-tangent shorthand in local drafts.
    import re
    if '本地' in result['status']:
        expanded=re.sub(r'介损(?=\s*(?:[<>≤≥=]|不得|不能|不超|不低|不高|至多|低于|高于|小于|大于|上限|下限))','损耗角正切',text)
        if expanded!=text:
            result=dispatch('/parse',{'text':expanded,'online':False})
            result['card']['text']=text
            result['status']='本地草稿 · 介损按损耗角正切解析，请核对'
    return result

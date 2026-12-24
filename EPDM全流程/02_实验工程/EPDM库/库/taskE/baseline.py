# Run the frozen D2 parser in the local HTTP service for the pre-fix benchmark.
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from taskD import parser
from epdm.manager import main
def baseline(text,online=False):
    return parser.dispatch('/parse',{'text':text,'online':online})
parser.parse_request=baseline
main()

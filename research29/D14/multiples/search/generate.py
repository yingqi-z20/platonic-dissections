from local_forms import data56,data70
from pathlib import Path
import json,zlib
def rows(D):
    return sorted([sorted([list(v),list(h)]for v,h in m.items())for m in D.values()])
if __name__=='__main__':
    records=[rows(data56()),rows(data70())]
    path=Path(__file__).resolve().parent/'local.z'
    path.write_bytes(zlib.compress(json.dumps(records,separators=(',',':')).encode(),9))
    print('Written',path,[len(x)for x in records])

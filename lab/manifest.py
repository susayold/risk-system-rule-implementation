from pathlib import Path
import json,hashlib
p=Path('public')
(p/'manifest.json').write_text(json.dumps({x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(p.iterdir()) if x.suffix in ['.csv','.xlsx','.pdf','.json'] and x.name!='manifest.json'},indent=2))

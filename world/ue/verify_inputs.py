"""Non-mutating source-art gate for a clean MoonGarden project."""
import hashlib
import json
from pathlib import Path

def verify(root):
    rows=json.loads((root/'source-art.json').read_text())['assets']
    expected={r['file'] for r in rows}
    actual={p.relative_to(root).as_posix() for p in (root/'SourceArt').glob('*/*')
            if p.suffix.lower() in ('.fbx','.png')}
    if len(expected)!=21 or len(rows)!=21 or actual!=expected:
        raise RuntimeError(f'Incomplete input set. Missing {sorted(expected-actual)}, extra {sorted(actual-expected)}')
    for row in rows:
        path=root/row['file']
        if path.stat().st_size!=row['bytes'] or hashlib.sha256(path.read_bytes()).hexdigest()!=row['sha256']:
            raise RuntimeError(f'Unverified source file: {path}')

if __name__=='__main__':
    verify(Path(__file__).resolve().parent)
    print('Source art OK')

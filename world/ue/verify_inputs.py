"""Check the retained source art and the aligned FBXs before mutating the project."""
import hashlib
import json
from pathlib import Path

def check_set(root, folder, rows, count):
    expected={r['file'] for r in rows}
    actual={p.relative_to(root).as_posix() for p in (root/folder).glob('*/*')
            if p.suffix.lower() in ('.fbx','.png','.wav')}
    if len(expected)!=count or len(rows)!=count or actual!=expected:
        raise RuntimeError(f'Incomplete {folder}. Missing {sorted(expected-actual)}, extra {sorted(actual-expected)}')
    for row in rows:
        path=root/row['file']
        if path.stat().st_size!=row['bytes'] or hashlib.sha256(path.read_bytes()).hexdigest()!=row['sha256']:
            raise RuntimeError(f'Unverified input: {path}')
    return expected

def verify(root):
    manifest=json.loads((root/'source-art.json').read_text())
    sources=check_set(root,'SourceArt',manifest['assets'],23)
    imports=check_set(root,'ImportArt',manifest['imports'],21)
    if imports!={p.replace('SourceArt/','ImportArt/',1) for p in sources if p.endswith('.fbx')}:
        raise RuntimeError('Import copies must match the FBX inventory')

if __name__=='__main__':
    verify(Path(__file__).resolve().parent)
    print('Source art and UE import copies OK')

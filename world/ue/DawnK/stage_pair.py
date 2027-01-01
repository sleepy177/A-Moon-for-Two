"""Carry the shared flower quest into a cold K build from the original J archive."""
from pathlib import Path
import hashlib

ORIGINAL = {
    'PetalPair.h': 'e306e3659cbb7347bdd816bb275d0a3a0c11f69769cdd8fb49c6b12ccdedb35c',
    'PetalMode.cpp': 'eb716bb5cf9cccfdf672916aad83ebed8d8df9638cf9b96af66c82dd1b1f8066',
}

def stage(target):
    source = Path(__file__).resolve().parent.parent / 'DawnJ'
    updates = {}
    for name, expected in ORIGINAL.items():
        path = target / name
        current = path.read_bytes()
        replacement = (source / name).read_bytes()
        if current == replacement:
            continue
        if hashlib.sha256(current).hexdigest() != expected:
            raise ValueError(f'Preserve unknown quest revision: {path}')
        updates[path] = replacement
    for path, data in updates.items():
        path.write_bytes(data)

if __name__ == '__main__':
    stage(Path('Source/MoonGarden'))

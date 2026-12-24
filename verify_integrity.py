"""Verify the archived inventory and SHA-256 digests."""
import hashlib
import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / 'Archive_Manifest.json').read_text(encoding='utf-8'))
    expected = {row['file']: (row['bytes'], row['sha256']) for row in manifest['files']}
    files = {p.relative_to(root).as_posix(): p for p in root.rglob('*')
             if p.is_file() and p.name != 'Archive_Manifest.json' and '__pycache__' not in p.parts}
    if set(expected) != set(files):
        raise ValueError(f'Inventory difference: {sorted(set(files) ^ set(expected))}')
    for name, path in sorted(files.items()):
        data = path.read_bytes()
        if (len(data), hashlib.sha256(data).hexdigest()) != expected[name]:
            raise ValueError(f'Content differs: {name}')
    print(f'Verified {len(files)} archived files.')


if __name__ == '__main__':
    main()

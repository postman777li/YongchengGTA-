"""Fetch only the pinned actor source inputs for an optional offline rebuild.
Usage: python scripts/actors_sources.py   (Python 3.11+)
No downloads are needed by the shipped game or by actor_blend.py.
"""
from pathlib import Path
import urllib.request, hashlib, shutil, zipfile, json

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work/v3'
CACHE = WORK / 'dl'
ASSETS = WORK / 'mh'

def digest(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def fetch(name, entry):
    assert Path(name).name == name
    dest = CACHE / name
    if dest.exists():
        if digest(dest) != entry['sha256']:
            raise ValueError('Existing cache differs from manifest: ' + name)
        return dest
    tmp = dest.with_suffix(dest.suffix + '.part')
    with urllib.request.urlopen(entry['url'], timeout=120) as raw, tmp.open('wb') as out:
        shutil.copyfileobj(raw, out)
    if digest(tmp) != entry['sha256']:
        raise ValueError('Checksum mismatch: ' + name)
    tmp.replace(dest)
    return dest

def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((ROOT / '01_reference/actor_sources.json').read_bytes())
    for name, entry in manifest.items():
        print(name, flush=True)
        path = fetch(name, entry)
        if path.suffix != '.zip':
            continue
        with zipfile.ZipFile(path) as pack:
            for f in pack.infolist():
                if f.is_dir() or (name.startswith('mpfb-') and not f.filename.startswith('mpfb/data/')):
                    continue
                item = (ASSETS / f.filename).resolve()
                if not item.is_relative_to(ASSETS.resolve()):
                    raise ValueError(f.filename)
                if not item.exists():
                    item.parent.mkdir(exist_ok=True, parents=True)
                    with pack.open(f) as data, item.open('xb') as dest:
                        shutil.copyfileobj(data, dest)

if __name__ == '__main__':
    main()

"""Materialize reviewed, hash-pinned inputs. Never execute upstream tooling."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
from urllib.parse import quote
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def path(name):
    dest = ROOT / name
    if (not name or dest != dest.resolve() or dest.relative_to(ROOT).as_posix() != name
            or '\\' in name or ':' in name or any(p.lower() == '.git' for p in dest.parts)):
        raise ValueError(f'Invalid relative path {name!r}')
    return dest


def verify(data, expected, label):
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f'{label}: expected SHA256 {expected}, got {actual}')
    return data


def download(item):
    dest, repo, commit, src, expected = item
    target = path(dest)
    if target.is_file():
        data = target.read_bytes()
        if hashlib.sha256(data).hexdigest() == expected:
            return dest, data
    if repo not in ('bizic-apps', 'bizic-dictionary', 'bizic-translator') or not re.fullmatch('[0-9a-f]{40}', commit):
        raise ValueError(f'Invalid upstream {repo}@{commit}')
    path(src)
    local = os.environ.get('BIZIC_SOURCES')
    if local:
        data = subprocess.check_output(['git', '-C', str(Path(local) / repo),
                                        'cat-file', 'blob', commit + ':' + src])
    else:
        url = f'https://raw.githubusercontent.com/luggroo/{repo}/{commit}/{quote(src)}'
        for retry in range(3):
            try:
                with urlopen(url, timeout=60) as response:
                    data = response.read()
                break
            except OSError:
                if retry == 2:
                    raise
                time.sleep(2 ** retry)
    return dest, verify(data, expected, src)


def render(name, template, lines):
    fragments = {}
    for line in lines.decode().splitlines():
        row = json.loads(line)
        key = row['id']
        if key in fragments or row['scope'] != 'grammar-only' or row['legacyPath'] != name:
            raise ValueError(f'Invalid citation {key} in {name}')
        fragments[key] = row['fragment']
    text = re.sub(r'\{\{evidence:([\w-]+)\}\}', lambda m: fragments.pop(m[1]), template.decode())
    if fragments or '{{evidence:' in text:
        raise ValueError(f'Unresolved citations in {name}')
    return text.encode()


def outputs(lock):
    result = [dest for group in lock['inputs'] for dest in group['files']]
    result += list(lock.get('views', {}))
    if len(result) != len(set(result)):
        raise ValueError('Duplicate output')
    return sorted(result)


def materialize(lock, check=False):
    names = sorted(set(outputs(lock)) - set(lock['verifyOnly']))
    for name in names:
        path(name)
    ignored = subprocess.run(['git', 'check-ignore', '-z', '--stdin'], cwd=ROOT,
                             input=''.join(n + '\0' for n in names).encode(), stdout=subprocess.PIPE)
    if ignored.returncode or sorted(ignored.stdout.decode().split('\0')[:-1]) != names:
        raise ValueError('All generated files must be ignored and untracked')
    items = [(dest, g['repository'], g['commit'], src, sha)
             for g in lock['inputs'] for dest, (src, sha) in g['files'].items()]
    with ThreadPoolExecutor(max_workers=6) as pool:
        data = dict(pool.map(download, items))

    def read(name):
        return data[name] if name in data else path(name).read_bytes()

    for name, (template, evidence, expected) in lock.get('views', {}).items():
        data[name] = verify(render('docs/reference-grammar.md', read(template), read(evidence)), expected, name)
    for name, raw in data.items():
        dest = path(name)
        if dest.exists() and dest.read_bytes() == raw:
            continue
        if check or name in lock['verifyOnly']:
            raise ValueError(f'Outdated file {name}')
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
            tmp.write(raw)
        Path(tmp.name).chmod(0o644)
        Path(tmp.name).replace(dest)
    print(f'Verified {len(data)} locked files')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify generated tables without replacing them')
    args = parser.parse_args()
    materialize(json.loads((ROOT / 'inputs.lock.json').read_text(encoding='utf8')), args.check)

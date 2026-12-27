import os
from pathlib import Path
blocked = {'.ssh', '.aws', '.codex', '.agents', '.netrc', '.npmrc', '.pypirc'}
for root, dirs, files in os.walk('/repo', topdown=True):
    if '/.git' in root:
        continue
    for name in list(dirs) + files:
        s = name.lower()
        p = Path(root) / name
        if s in blocked or s.startswith('.env') or s.endswith(('.pem','.key','.p12','.pfx')) or any(x in s for x in ('secret','credential','keys.env')):
            import shutil
            if p.is_dir() and not p.is_symlink():
                shutil.rmtree(p)
                if name in dirs: dirs.remove(name)
            else: p.unlink(missing_ok=True)

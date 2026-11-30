"""Build an independent Windows bundle. Run with packaging-requirements installed."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import ssl
import zipfile

ROOT=Path(__file__).resolve().parents[1]
VERSION=(ROOT/'VERSION').read_text().strip()
BUILD=ROOT/'validation/local-only/frozen-build'
DIST=BUILD/'dist'
command=[sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir',
         '--contents-directory','.','--windowed','--name','Faithful Remaster',
         '--icon',str(ROOT/'assets/faithful_remaster.ico'),
         '--distpath',str(DIST),'--workpath',str(BUILD/'work'),'--specpath',str(BUILD)]
for module in ROOT.glob('*.py'):
    if module.stem!='windows_entry':command+=['--hidden-import',module.stem]
command.append(str(ROOT/'windows_entry.py'))
subprocess.run(command,cwd=ROOT,check=True)
bundle=DIST/'Faithful Remaster'
# Some Python distributions add a required SSL sidecar beside ssl.py. Preserve
# that distribution's certificate policy/data instead of disabling verification.
ssl_sidecar=Path(ssl.__file__).with_name('codex-rejected-cas.pem')
if ssl_sidecar.is_file():shutil.copyfile(ssl_sidecar,bundle/ssl_sidecar.name)
for directory in ('assets','workflows','backends','artwork','docs'):
    shutil.copytree(ROOT/directory,bundle/directory,dirs_exist_ok=True)
for name in ('VERSION','README.md','CHANGELOG.md','LICENSE','CONTRIBUTING.md',f'RELEASE_NOTES_v{VERSION}.md'):
    shutil.copyfile(ROOT/name,bundle/name)
for source in ROOT.glob('RELEASE_NOTES_*.md'):
    shutil.copyfile(source,bundle/source.name)
# Frozen ZIP users always launch the actual bundled executable.
(bundle/'Run Faithful Remaster.cmd').write_text('@echo off\ncd /d "%~dp0"\nstart "Faithful Remaster" "%~dp0Faithful Remaster.exe"\n',encoding='utf-8')
shutil.copyfile(ROOT/'Create Faithful Remaster Desktop Shortcut.bat',bundle/'Create Faithful Remaster Desktop Shortcut.bat')
assert (bundle/'python312.dll').is_file()
assert (bundle/'_tkinter.pyd').is_file()
assert (bundle/'PIL/_imaging.cp312-win_amd64.pyd').is_file()
files=[p for p in bundle.rglob('*') if p.is_file()]
assert not any(p.suffix in ('.safetensors','.pth') for p in files)
archive=ROOT/'dist'/f'Faithful-Remaster-v{VERSION}-Windows.zip'
archive.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in files:z.write(p,f'Faithful-Remaster-v{VERSION}/'+str(p.relative_to(bundle)))
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
digest=hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix('.zip.sha256.txt').write_text(digest+'  '+archive.name+'\n')
(BUILD/'manifest.json').write_text(json.dumps({str(p.relative_to(bundle)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))
print(json.dumps({'zip':str(archive),'bytes':archive.stat().st_size,'files':len(files),'sha256':digest},indent=2))

"""Test the actual release ZIP with Python removed from the launched app's PATH."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import zipfile

ROOT=Path(__file__).resolve().parents[1]
version=(ROOT/'VERSION').read_text().strip()
zip_path=ROOT/'dist'/f'Faithful-Remaster-v{version}-Windows.zip'
run=ROOT/'validation/local-only'/('standalone-startup-'+str(time.time_ns()))
run.mkdir(parents=True)
with zipfile.ZipFile(zip_path) as archive:
    assert archive.testzip() is None
    archive.extractall(run/'extracted folder with spaces')
bundle=run/'extracted folder with spaces'/f'Faithful-Remaster-v{version}'
exe=bundle/'Faithful Remaster.exe'
cwd=run/'unrelated working directory';cwd.mkdir()
env=os.environ.copy()
env['PATH']=str(Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32')
env['APPDATA']=str(run/'isolated appdata')
for key in list(env):
    if key.upper().startswith(('PYTHON','VIRTUAL_ENV','CONDA')):env.pop(key)
assert shutil.which('python.exe',path=env['PATH']) is None
assert shutil.which('py.exe',path=env['PATH']) is None
report=run/'startup-report.json'
proc=subprocess.run([str(exe),'--smoke-test',str(report)],env=env,cwd=cwd,timeout=90)
if proc.returncode or not report.exists():
    error=Path(env['APPDATA'])/'Faithful Remaster/logs/startup-error.txt'
    raise RuntimeError(error.read_text() if error.exists() else f'Exit {proc.returncode}; no report')
data=json.loads(report.read_text())
assert data['frozen'] and data['version']==version
assert Path(data['executable']).resolve()==exe.resolve()
assert Path(data['app_dir']).resolve()==bundle.resolve()
for field in ('pillow_extension','tk_extension'):
    assert Path(data[field]).resolve().is_relative_to(bundle.resolve()),data[field]
assert data['native_icon_applied'] and data['header_icon_loaded'] and data['app_icon_loaded']
assert data['ssl_context_created']
assert data['tls_verification_required']
if env.get('FAITHFUL_SMOKE_COMFY_URL'):
    assert data['backend_status']['online']
    if env.get('FAITHFUL_SMOKE_COMFY_ROUNDTRIP')=='1':
        assert data['comfy_upload_prompt_poll_download_passed']
assert data['profiles']==['Clean Heart','Strong Believer','Fruitful Seed']
data['no_python_on_path']=True
data['unrelated_cwd']=True
data['extracted_zip_tested']=str(zip_path)
(ROOT/'validation/local-only/standalone-startup-final.json').write_text(json.dumps(data,indent=2))
print(json.dumps(data,indent=2))

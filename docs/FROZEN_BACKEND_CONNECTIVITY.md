# Frozen backend connectivity (11.10.95)

The local API responded normally outside the frozen app. The frozen traceback
showed SSLContext construction trying to load a missing certificate-policy sidecar
from its Python distribution. urllib constructs its default HTTPS handler even
when the requested URL uses HTTP, so the local health check failed before making
a request. The retry loop then mistakenly treated the healthy backend as offline.

The standalone builder now carries the distribution's required SSL data file
beside the frozen ssl module. It does not disable certificate/hostname validation
or replace the backend's URL. This applies to any ComfyUI backend using these
network helpers, not a particular game or texture.

Release validation always constructs a TLS context. For an idle/local test API:

```powershell
$env:FAITHFUL_SMOKE_COMFY_URL='http://127.0.0.1:8188'
$env:FAITHFUL_SMOKE_COMFY_ROUNDTRIP='1'
python tools/test_windows_bundle.py
```

The test extracts the actual ZIP, removes Python from the child PATH, uses isolated
AppData and constructs the GUI. It checks API status and sends a small synthetic
image through built-in LoadImage/Scale/Save nodes, then polls and downloads the
128x128 result. No model inference, game outputs or source textures are modified.

The stale Settings text stating that no alpha model was used was also corrected:
eligible cutouts use the existing Separate Alpha workflow; continuous opacity and
protected effects retain their existing safeguards.

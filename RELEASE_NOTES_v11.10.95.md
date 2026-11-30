# Faithful Remaster v11.10.95 — frozen backend connectivity fix

Fixes the standalone Windows app reporting **Offline: [Errno 2] No such file or
directory** while ComfyUI is actually online. A required SSL runtime data file
was missing from the bundle; Python constructs HTTPS support even for a local
HTTP request. The bundle now includes the required sidecar without disabling
certificate verification.

Frozen release checks now create a TLS context, check the live ComfyUI API and
optionally exercise upload, prompt submission, polling and output download from
the actual EXE. Source tests alone do not cover this packaging dependency.

The Settings transparency description now reflects Separate Alpha cutout recovery
and independent continuous-opacity protection. All v11.10.94 general routing fixes
and the new icon remain included. ComfyUI and model weights remain separate.

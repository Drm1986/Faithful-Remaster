# Faithful Remaster v11.10.58

Workflow audit / safety hotfix.

## Fixed

- Create Rules protect/include rules now win before exclusion or quarantine rules during startup, live watch, and final pre-ComfyUI guard.
- Startup Create Rules no longer quarantines files matched by an Included / protect rule.
- Legacy / Advanced dump guard defaults are forced OFF only once, then manual Advanced / Legacy choices can persist.

## Notes

- Create Rules remain the preferred cleanup path.
- No permanent dump deletion is performed by Create Rules.

# Faithful Remaster v11.10.68

Resource-use optimization pass focused on long watching sessions and huge dump folders.

## Improved

- Reworked watcher queues to use memory-efficient deque operations instead of list front-pop shifts.
- Queue counters are now throttled and approximate during heavy watching to avoid constant Path.exists() checks across huge queues.
- Initial indexing streams files by default instead of building and sorting an entire dump list in memory.
- Live watching processes newly discovered files in small batches so game restarts or cutscene bursts do not create massive temporary lists.
- Cache metadata JSON is no longer loaded into RAM during normal watching; digest cache restore still works from `_hash_cache/<digest>.png`.
- Added periodic Python garbage collection after processed textures.
- Added a tiny texture guard so 1px/8px strips do not enter SDXL/ControlNet workflows and trigger expensive ComfyUI errors.

## Defaults

- `sort_initial_queue_by_mtime` defaults to OFF for lower memory use.
- `save_cache_index_metadata` defaults to OFF.
- `skip_tiny_textures_before_comfy` defaults to ON with minimum side 16px.

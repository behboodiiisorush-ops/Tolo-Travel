# PERSIAN_VOICE_SYSTEM — shared by every film in this repository

- `CONFIG/voice_registry.json` — one permanent ElevenLabs voice per character (model `eleven_v4`, Persian).
- `VOICE_SAMPLES/<role>/` — test samples to approve by ear before any bulk generation.
- `AUDIO_OUTPUT/<PROJECT>/` — one file per line: `S01_E01_SC01_CHARACTER01_001.mp3`.
- `QUALITY_CONTROL/` — per-line checks (transcript vs script, loudness, clipping).

Nothing in the older films is changed or deleted by this folder.

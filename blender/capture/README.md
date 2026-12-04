# capture — the user as a 3D character, and motion from phone videos

- `me3d.py` — «سروش» (the user) as a cast member: look-alike built from his video IMG_3974 (short dark hair,
  short full beard as a soft hair shell, sunglasses, white tee, black jeans, white sneakers, watch).
  `import me3d; ch = me3d.spawn()` (works with `mocap.apply` like every cast character).
- `track.py` — MediaPipe Pose (heavy) on a video -> per-frame image + world landmarks JSON
  (venv with `pip install mediapipe`; models in `models/`, downloaded from storage.googleapis.com).
- `landmarks.py` — landmarks -> Mixamo-named source armature -> `mocap.apply` onto any cast rig.
  Legs are rebuilt from the image (segment foreshortening) because a front camera can't see stride depth;
  the clip is levelled (phone tilt) and can be looped.
- `moves.py` / `moves.blend` — saved moves (treadmill walk, the video walk); `save_moves.py` rebuilds moves.blend.
- `treadmill.py` — test film: the look-alike walking on a treadmill (Mixamo walking_3; belt speed measured from
  the planted foot). `render.py` + `chain.sh A B` render, `post.py` encodes.

## What the user's video needs for a good capture (IMG_3974 was an edited reel: slow motion, moving camera)
Phone fixed on a stand, whole body in frame (head to feet), 3–4 m away, side view for walking/running
(front view loses the stride), normal speed (no slow-mo, no edits/cuts), good light, 8–15 s per action.

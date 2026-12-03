"""Track body pose in a phone video with MediaPipe Pose Landmarker (heavy) -> JSON per frame:
   image landmarks (x,y in 0..1, z, visibility) and world landmarks (metres, hip-centred).
   usage: python track.py video.mp4 out.json"""
import json, sys
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
import subprocess

src, dst = sys.argv[1], sys.argv[2]
probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")
W, H = int(probe[0]), int(probe[1])
num, den = probe[2].split("/")
FPS = float(num) / float(den)
raw = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
opts = vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path="models/pose_landmarker_heavy.task"),
                                    running_mode=vision.RunningMode.VIDEO, num_poses=1,
                                    min_pose_detection_confidence=0.5, min_tracking_confidence=0.5)
out = {"fps": FPS, "w": W, "h": H, "frames": []}
with vision.PoseLandmarker.create_from_options(opts) as lm:
    i = 0
    while True:
        buf = raw.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(buf, np.uint8).reshape(H, W, 3))
        r = lm.detect_for_video(img, int(i * 1000 / FPS))
        if r.pose_landmarks:
            im = [[p.x, p.y, p.z, p.visibility] for p in r.pose_landmarks[0]]
            wd = [[p.x, p.y, p.z] for p in r.pose_world_landmarks[0]]
            out["frames"].append({"i": i, "img": im, "world": wd})
        else:
            out["frames"].append({"i": i})
        i += 1
json.dump(out, open(dst, "w"))
print(i, "frames,", sum(1 for f in out["frames"] if "img" in f), "with a pose")

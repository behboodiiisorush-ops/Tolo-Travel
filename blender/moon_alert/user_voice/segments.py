"""The user's take (take1.mp3: narrator, then the TV, then the voice behind the door) cut into lines:
(key, start, end) in seconds.  Cut points from faster-whisper + silencedetect (-35 dB, middle of each pause)."""
SEG = [
    ("n1", 0.00, 5.70), ("n2", 5.70, 13.34), ("n3", 13.34, 16.62), ("n4", 16.62, 20.77), ("n5", 20.77, 24.40),
    ("n6", 24.40, 27.14),
    ("tv1", 27.14, 31.55), ("tv2", 31.55, 34.61), ("tv3", 34.61, 38.59), ("tv4", 38.59, 42.21),
    ("st1", 42.21, 46.32), ("st2", 46.32, 50.52),
]

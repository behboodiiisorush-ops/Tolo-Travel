"""The user's take (take1.mp3: narrator lines, then Daniel, then the child) cut into lines: (key, start, end) s.
Cut points from faster-whisper word times + silencedetect (-35 dB, middle of each pause)."""
SEG = [
    ("n1", 0.00, 1.63), ("n2", 1.63, 5.23), ("n3", 5.23, 9.24), ("n4", 9.24, 13.94), ("n5", 13.94, 19.60),
    ("n6", 19.60, 25.60), ("n7", 25.60, 29.25), ("n8", 29.25, 35.49), ("n9", 35.49, 39.13), ("n10", 39.13, 42.05),
    ("n11", 42.05, 43.70), ("n12", 43.70, 48.66), ("n13", 48.66, 50.69),
    ("dan1", 50.69, 54.22), ("dan2", 54.30, 54.85),
    ("kid1", 54.91, 58.43),
]

"""The user's take (take1.mp3: narrator, Lena, Grandma, Mom, Rahim) cut into lines: (key, start, end) in seconds.
Cut points from faster-whisper + silencedetect (-35 dB, middle of each pause; -38 dB / RMS minimum where two lines
run into each other)."""
SEG = [
    ("n1", 0.00, 4.21), ("n2", 4.21, 8.09), ("n3", 8.09, 12.07), ("n4", 12.07, 16.08), ("n5", 16.08, 18.66),
    ("n6", 18.66, 22.11), ("n7", 22.11, 26.60),
    ("lena1", 26.60, 28.03), ("lena2", 28.03, 30.93), ("lena3", 30.93, 33.55), ("lena4", 33.55, 35.45),
    ("lena5", 35.45, 37.77),
    ("gran1", 37.77, 41.84),
    ("mom1", 41.84, 44.93),
    ("rahim1", 44.93, 48.80), ("rahim2", 48.80, 51.29), ("rahim3", 51.29, 54.83),
]

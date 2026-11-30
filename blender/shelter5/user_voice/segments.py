"""Cut points (s) of the user's take1.mp3 (one take, by speaker), snapped to the middle of the silences."""
_C = [("n1", 0.0), ("n2", 6.01), ("n3", 10.6), ("n4", 15.47), ("me1", 21.37), ("n5", 24.37), ("n6", 29.18),
      ("me2", 34.75), ("me3", 36.6), ("n7", 39.51), ("me4", 44.49), ("n8", 47.29), ("me5", 51.86),
      ("lena1", 54.6), ("lena2", 59.07), ("lena3", 63.78), ("mom1", 66.09), ("mom2", 69.29),
      ("resc1", 71.88), ("resc2", 74.27), ("old1", 78.67), ("old2", 81.75),
      ("str1a", 83.6), ("str1b", 87.42), ("str1c", 90.86), ("str2a", 95.81), ("str2b", 99.77)]
_END = 102.92
SEG = [(k, a, _C[i + 1][1] if i + 1 < len(_C) else _END) for i, (k, a) in enumerate(_C)]

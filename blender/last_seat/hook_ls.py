"""4-second hook in front of every delivered version of «آخرین صندلی»: the soldier blocks the bus door
(«فقط یه نفر!») with the name big on it, then the whole film.  -> out/*_hook.mp4"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
from brand import prepend_hook  # noqa: E402
from lines_ls import T  # noqa: E402
T0 = float(sys.argv[1]) if len(sys.argv) > 1 else T("03_soldier_one") - 0.4
for n in ("ls_final", "ls_clean", "ls_captions", "ls_sfx_captions", "ls_wide"):
    src = os.path.join(HERE, "out", n + ".mp4")
    clean = os.path.join(HERE, "out", "ls_clean.mp4") if n != "ls_wide" else src
    print(prepend_hook(src, T0, os.path.join(HERE, "out", n + "_hook.mp4"), "آخرین صندلی", "فقط یه نفر جا داره!",
                       hook_src=clean))

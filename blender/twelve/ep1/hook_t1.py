"""4-second hook in front of every delivered version of «۱۲ دقیقه» ep1: from the roof I see the wave for the first time
(«اون... اون موجه؟»), the clock running — with the name big on it, then the whole film.  -> out/*_hook.mp4"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "brand"))
from brand import prepend_hook  # noqa: E402
import beats_t1 as B  # noqa: E402
T0 = float(sys.argv[1]) if len(sys.argv) > 1 else B.T_WAVE - 0.2
for n in ("t1_final", "t1_clean", "t1_captions", "t1_sfx_captions", "t1_wide"):
    src = os.path.join(HERE, "out", n + ".mp4")
    clean = os.path.join(HERE, "out", "t1_clean.mp4") if n != "t1_wide" else src
    print(prepend_hook(src, T0, os.path.join(HERE, "out", n + "_hook.mp4"), "۱۲ دقیقه", "سد شکست... موج داره میاد!",
                       hook_src=clean))

"""Story beats of «فقط یک صدا» from the real line times (voice/placed.json) — the same formulas as scene.py."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
PL = {int(k): v for k, v in json.load(open(os.path.join(HERE, "voice", "placed.json"))).items()}
L = lambda i: PL[i][0]   # noqa: E731
E = lambda i: PL[i][1]   # noqa: E731
T_PICK = E(2) + 0.1
T_ALERT = (T_PICK + 0.4, L(3) - 0.2)
T_BACK = L(6) + 0.1
T_RUN = L(7) - 0.1
T_SLIP = L(8) - 0.3
T_OPEN = L(9) - 0.7
T_PULL = E(9) - 0.2
T_IN = T_PULL + 0.4
T_CLOSE = L(10) + 0.2
T_KNEEL = L(12) - 0.4
T_WHIMPER = L(17) - 0.9
T_TURN = L(18) - 0.6
T_FREEZE = E(25) + 0.1
M_ARRIVE = [L(12) + 0.5, L(13) + 1.5, L(14) + 0.5, L(14) + 3.0, L(15) - 0.6, L(16) + 0.8]

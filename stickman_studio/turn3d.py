"""Fake 3D: turn a traced stickman to see it from another side (Stickman Studio 3.4).

A trace is flat: every joint has an x and a y. To see the figure from the side when it was traced facing the camera
(or from the front when it was traced side-on), each joint gets a depth z, the figure is turned about its upright
axis and drawn flat again. No AI and no guessing from pictures: the depth comes from plain geometry.

  Traced facing the camera (or with its back to it)
      A bone never changes length. Each bone's full length is the longest it is anywhere in the trace; when it
      looks shorter than that, the rest of its length points toward or away from the camera:
          depth = sqrt(full length^2 - seen length^2)
      Only the direction (toward or away) has to be chosen. It is chosen like this:
        * knees and elbows bend one way only: a shin goes back from the thigh, a forearm forward from the
          upper arm (the hinge rule)
        * any other bone keeps going the way it was going at the key before (so an arm swinging through
          stays on course)
        * a thigh with nothing to go on swings the opposite way to the other thigh, and an upper arm the opposite
          way to the thigh on its own side, as legs and arms do when walking and running (from the front, which leg
          is forward can't be seen: if it's the wrong one, flip it)
        * otherwise it starts the way a body usually does: spine and head lean toward the camera, thighs come
          forward, elbows go back
        * you can flip any joint at any key ("Flip depth"); the keys after it follow from there
  Traced side-on
      The near arm and leg ("front") are put half a body-width toward the camera and the far ones away from it.

Then the figure turns by `view` degrees about a vertical line through its hip (x right, y down, z toward the
camera; at 90 degrees a figure traced facing the camera faces right). The side nearer the camera becomes the
"front" arm and leg, decided once for the whole trace so the in-betweens never swap limbs.

usage (from a console, for a quick look at the numbers):
    python -I turn3d.py <trace.json> <view degrees> [front | back | side]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # python -I leaves the script's folder out
import trace_io  # noqa: E402

TRACED = ("front", "back", "side")
TRACED_TEXT = {"front": "facing the camera", "back": "back to the camera", "side": "side-on"}
# The first key's guess for a bone that isn't on a hinge: +1 toward the way the figure faces, -1 away from it
PRIOR = {"waist": 1, "neck": 1, "head": 1, "frontKnee": 1, "backKnee": 1, "frontElbow": -1, "backElbow": -1,
         "frontShoulder": 1, "backShoulder": 1, "frontToe": 1, "backToe": 1, "frontHandTip": 1, "backHandTip": 1}
# Hinges: joint -> +1 when the bone ending at it bends forward from the bone before (elbow), -1 back (knee)
HINGE = {"frontFoot": -1, "backFoot": -1, "frontHand": 1, "backHand": 1}
# Partners: a thigh or upper arm with no history swings the opposite way to the other side's (walking, running)
# (an upper arm looks first at the thigh on its own side: arms swing against the legs)
PARTNER = {"frontKnee": ("backKnee",), "backKnee": ("frontKnee",), "frontElbow": ("frontKnee", "backElbow"),
           "backElbow": ("backKnee", "frontElbow")}
UNSURE = 0.08          # a bone pointing toward / away from the camera by less than this of its length gives no hint
SIDE_WIDTH = 0.09      # traced side-on: near and far limbs this many body heights from the middle
SWAP_MARGIN = 0.01     # body heights: the far side must be at least this much nearer before front and back swap


def label(name):
    """backKnee -> back knee"""
    out = "".join(" " + c.lower() if c.isupper() else c for c in name)
    return out.replace("hand tip", "hand tip").strip()


def bones(P):
    """(parent, child) pairs of pose P, root first, the optional joints in their places."""
    out, seen = [], set()
    for ch in trace_io.chains(P):
        for a, b in zip(ch, ch[1:]):
            if (a, b) not in seen:
                seen.add((a, b))
                out.append((a, b))
    return out


def full_lengths(keys):
    """Each bone's full length: the longest it is in any key."""
    L = {}
    for _, P in keys:
        for a, b in bones(P):
            L[(a, b)] = max(L.get((a, b), 0.0), math.dist(P[a], P[b]))
    return L


def height(keys):
    """A body height for the trace (median over the keys, in trace pixels)."""
    hs = sorted(max(P[n][1] for n in trace_io.ORDER) - min(P[n][1] for n in trace_io.ORDER) + 1e-6
                for _, P in keys)
    return hs[len(hs) // 2] if hs else 1.0


def flips_at(flips, f):
    return set((flips or {}).get(str(int(f)), ()))


def lift(keys, traced="front", flips=None):
    """-> [(frame, {joint: (x, y, z)})]: the keys with a depth for every joint (z toward the camera)."""
    if not keys:
        return []
    if traced == "side":
        w = SIDE_WIDTH * height(keys)
        out = []
        for f, P in keys:
            Q = {}
            for n, (x, y) in P.items():
                z = w if n.startswith("front") else -w if n.startswith("back") else 0.0
                Q[n] = (x, y, -z if n in flips_at(flips, f) else z)
            out.append((f, Q))
        return out
    L = full_lengths(keys)
    hist = {}          # (parent, child) -> [(time, dz)] of the keys so far
    out = []
    for f, P in keys:
        flip = flips_at(flips, f)
        z = {"hip": 0.0}
        here = {}          # child joint -> this key's dz
        for a, b in bones(P):
            if a not in z:
                continue
            ax, ay = P[a]
            bx, by = P[b]
            m = math.sqrt(max(L[(a, b)] ** 2 - (bx - ax) ** 2 - (by - ay) ** 2, 0.0))
            sign = 0
            if b in HINGE:          # the bone before: parent's parent -> parent, in the side plane (y down, z)
                g = next((p for p, c in bones(P) if c == a), None)
                if g is not None and m > 1e-9:
                    ty = ay - P[g][1]
                    c = ty * m       # cross(thigh, shin) in (y, z) for +m minus that for -m, halved
                    if abs(c) > 1e-6 * (L[(a, b)] ** 2 + 1e-9):
                        sign = HINGE[b] * (1 if c > 0 else -1)
            if sign == 0:
                past = hist.get((a, b), [])
                if past:
                    t1, d1 = past[-1]
                    pred = d1
                    if len(past) > 1:
                        t0, d0 = past[-2]
                        if t1 > t0:
                            pred = d1 + max(-1.0, min(1.0, (f - t1) / (t1 - t0))) * (d1 - d0)
                    if abs(pred) > UNSURE * L[(a, b)]:
                        sign = 1 if pred > 0 else -1
            if sign == 0 and b in PARTNER and m > UNSURE * L[(a, b)]:
                for o in (here.get(j, 0.0) for j in PARTNER[b]):
                    if abs(o) > UNSURE * L[(a, b)]:
                        sign = -1 if o > 0 else 1
                        break
            if sign == 0:
                sign = PRIOR.get(b, 1)
            if b in flip:
                sign = -sign
            dz = sign * m
            z[b] = z[a] + dz
            here[b] = dz
            hist.setdefault((a, b), []).append((float(f), dz))
        Q = {n: (x, y, z.get(n, 0.0)) for n, (x, y) in P.items()}
        if traced == "back":
            Q = {n: (x, y, -d) for n, (x, y, d) in Q.items()}
        out.append((f, Q))
    return out


def swap_sides(P):
    """front* <-> back* in a pose's joint names."""
    out = {}
    for n, v in P.items():
        if n.startswith("front"):
            n = "back" + n[5:]
        elif n.startswith("back"):
            n = "front" + n[4:]
        out[n] = v
    return out


def spin(keys, view, traced="front", flips=None):
    """-> (keys seen from `view` degrees round, info). info: {"swapped": front and back changed sides,
    "depth": {frame: {joint: depth toward the camera}}}."""
    if not keys:
        return keys, {"swapped": False, "depth": {}}
    th = math.radians(view)
    c, s = math.cos(th), math.sin(th)
    ox = keys[0][1]["hip"][0]
    out, depth, near = [], {}, 0.0
    for f, P3 in lift(keys, traced, flips):
        Q, D = {}, {}
        for n, (x, y, z) in P3.items():
            dx = x - ox
            Q[n] = (ox + dx * c + z * s, y)
            D[n] = -dx * s + z * c
        out.append((f, Q))
        depth[f] = D
        near += sum(d for n, d in D.items() if n.startswith("back")) \
            - sum(d for n, d in D.items() if n.startswith("front"))
    swapped = near / max(1, len(out)) > SWAP_MARGIN * height(keys)
    if swapped:
        out = [(f, swap_sides(P)) for f, P in out]
        depth = {f: swap_sides(D) for f, D in depth.items()}
    return out, {"swapped": swapped, "depth": depth}


def main(args):
    import trace_player as tp
    if len(args) < 2:
        print(__doc__.split("usage")[1])
        return 2
    keys, _ = tp.read_trace(tp.trace_path(args[0]))
    out, info = spin(keys, float(args[1]), args[2] if len(args) > 2 else "front")
    for (f, P), (_, Q) in zip(keys, out):
        print(f, {n: (round(Q[n][0]), round(Q[n][1])) for n in ("head", "hip", "frontHand", "backHand")})
    print("front and back swapped" if info["swapped"] else "front and back as traced")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

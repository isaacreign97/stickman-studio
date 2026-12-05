"""The Animate camera (Stickman Studio 3.4): a 2D camera that fakes 3D.

A camera key says where the camera looks and how:
  x, y     the stage point in the middle of the picture
  zoom     1 = the whole stage, 2 = twice as close
  roll     degrees the picture is turned (a "dutch" angle)
  orbit    degrees the camera has walked round the scene: 0 = side-on (as you posed it), 90 = in front of a
           figure facing right, 180 = behind it
  tilt     degrees the camera looks down from above (+) or up from below (-)

Orbit and tilt are the fake 3D. Stickmen are posed flat, side-on, so every joint is given a depth first: the near
arm and leg ("front") a little toward the camera and the far ones away from it (turn3d's side-on lift). The
scene is then turned about a vertical line through the camera's middle (orbit), then about a level one (tilt),
with a little perspective so near things are bigger. The side nearer the camera is drawn in front.
Drawings, pictures and figures are flat cut-outs: they stand where their root ends up and face the camera.
Pan, zoom and roll then move the whole picture.

Camera keys are in-betweened like a character's (smooth, linear, or hold = straight cuts between shots).
No AI: plain geometry.
"""
import math

FIELDS = ("x", "y", "zoom", "roll", "orbit", "tilt")
PERSPECTIVE = 1.6      # the camera stands this many stage heights from the middle of the scene
NEAREST = 0.8          # nothing is drawn nearer than this share of that distance (no blow-ups)


def default(proj):
    W, H = proj.size
    return {"x": W / 2, "y": H / 2, "zoom": 1.0, "roll": 0.0, "orbit": 0.0, "tilt": 0.0}


def get(proj):
    """The project's camera (None when it has none): {"keys": {frame: key}, "interp", "on"}."""
    return proj.doc.get("camera")


def ensure(proj):
    cam = proj.doc.get("camera")
    if cam is None:
        cam = proj.doc["camera"] = {"keys": {}, "interp": "smooth", "on": True}
    return cam


def used(proj):
    """True when the camera changes the picture (it is on and has keys)."""
    cam = get(proj)
    return bool(cam and cam.get("on", True) and cam.get("keys"))


def at(proj, f):
    """The camera on frame f (key or in-between)."""
    import animate as A
    cam = get(proj)
    base = default(proj)
    if not cam or not cam.get("keys"):
        return base
    keys = {int(k): dict(base, **v) for k, v in cam["keys"].items()}
    if f in keys:
        return keys[f]
    fs = sorted(keys)
    if f <= fs[0]:
        return keys[fs[0]]
    if f >= fs[-1]:
        return keys[fs[-1]]
    interp = cam.get("interp", "smooth")
    if interp == "hold":
        return keys[max(k for k in fs if k <= f)]
    if interp == "linear":
        fs = [max(k for k in fs if k <= f), min(k for k in fs if k > f)]
    ks = [keys[k] for k in fs]
    out = {}
    for n in FIELDS:
        vals = [k[n] for k in ks]   # angles go the way the numbers go: 0 to 180 turns through 90
        if n == "zoom":   # zoom in-betweens evenly in steps (x2 then x2 again), not in sizes
            out[n] = math.exp(A.monotone(fs, [math.log(max(1e-3, v)) for v in vals], f))
        else:
            out[n] = A.monotone(fs, vals, f)
    return out


def set_key(proj, f, key):
    cam = ensure(proj)
    cam["keys"][int(f)] = {n: float(key[n]) for n in FIELDS}


# ---------------------------------------------------------------- the maths
def flat(cam):
    """True when the camera has no orbit or tilt (no 3D needed)."""
    return abs(cam["orbit"]) % 360 < 1e-6 and abs(cam["tilt"]) < 1e-6


def space(proj, cam):
    """(x, y, z) on the stage -> (x, y, depth toward the camera, scale) seen through the camera's orbit and tilt
    (still in stage coordinates: pan, zoom and roll come after)."""
    th, ph = math.radians(cam["orbit"]), math.radians(cam["tilt"])
    ct, st, cp, sp = math.cos(th), math.sin(th), math.cos(ph), math.sin(ph)
    cx, cy = cam["x"], cam["y"]
    dist = PERSPECTIVE * proj.size[1]

    def to(x, y, z=0.0):
        dx = x - cx
        x1 = dx * ct + z * st
        d1 = -dx * st + z * ct
        dy = y - cy
        y2 = dy * cp + d1 * sp
        d2 = -dy * sp + d1 * cp
        k = dist / max(dist - d2, (1 - NEAREST) * dist)
        return cx + x1 * k, cy + y2 * k, d2, k
    return to


def screen(proj, cam):
    """-> (to, k): stage point -> picture point for pan, zoom and roll; k = picture pixels per stage pixel."""
    W, H = proj.size
    z, r = cam["zoom"], math.radians(cam["roll"])
    c, s = math.cos(r), math.sin(r)
    cx, cy = cam["x"], cam["y"]

    def to(x, y):
        dx, dy = x - cx, y - cy
        return W / 2 + z * (dx * c + dy * s), H / 2 + z * (-dx * s + dy * c)
    return to, z


def affine(proj, cam):
    """Image.transform AFFINE data for pan, zoom and roll (picture -> stage, as PIL wants it)."""
    W, H = proj.size
    z, r = max(1e-3, cam["zoom"]), math.radians(cam["roll"])
    c, s = math.cos(r), math.sin(r)
    a, b, d, e = c / z, -s / z, s / z, c / z
    return (a, b, cam["x"] - a * W / 2 - b * H / 2, d, e, cam["y"] - d * W / 2 - e * H / 2)


def stick(proj, cam, P):
    """A stickman's joints seen through the camera's orbit and tilt.
    -> (points on the stage, depth per joint, scale at the hip, front and back swapped, cos of the turn)."""
    import turn3d
    to = space(proj, cam)
    P3 = turn3d.lift([(0, P)], "side")[0][1]
    Q, D = {}, {}
    for n, (x, y, z) in P3.items():
        qx, qy, d, _ = to(x, y, z)
        Q[n], D[n] = (qx, qy), d
    k = to(*P["hip"])[3]
    near = sum(d for n, d in D.items() if n.startswith("back")) - sum(d for n, d in D.items()
                                                                       if n.startswith("front"))
    swapped = near > 1e-6
    if swapped:
        Q = turn3d.swap_sides(Q)
    return Q, D, k, swapped, math.cos(math.radians(cam["orbit"]))


def frame_corners(proj, cam):
    """The camera's picture as 4 stage points (for drawing its frame on the stage)."""
    W, H = proj.size
    z, r = max(1e-3, cam["zoom"]), math.radians(cam["roll"])
    c, s = math.cos(r), math.sin(r)
    out = []
    for u, v in ((0, 0), (W, 0), (W, H), (0, H)):
        dx, dy = (u - W / 2) / z, (v - H / 2) / z
        out.append((cam["x"] + dx * c - dy * s, cam["y"] + dx * s + dy * c))
    return out


def describe(cam):
    parts = [f"zoom {cam['zoom']:.2g}×"]
    o = (cam["orbit"] + 180) % 360 - 180
    o = 180 if o == -180 else o
    if abs(o) > 0.5:
        parts.append(f"orbit {o:g}°")
    if abs(cam["tilt"]) > 0.5:
        parts.append(("high" if cam["tilt"] > 0 else "low") + f" angle {abs(cam['tilt']):g}°")
    if abs(cam["roll"]) > 0.5:
        parts.append(f"roll {cam['roll']:g}°")
    return ", ".join(parts)

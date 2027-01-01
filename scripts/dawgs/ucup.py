"""01 Ucup: cream merino, droopy ram horns, calm pill eyes. Values traced from sheet_1_refs_1_2.jpg."""
SLUG = "01_ucup"
WOOL = (0.82, 0.745, 0.640)

# Viewer-left horn centreline (x, y, z, radius); the right one is mirrored.
HORN = [
    (-0.48, -0.25, 0.64, 0.205),
    (-0.66, -0.23, 0.757, 0.224),
    (-0.87, -0.18, 0.745, 0.227),
    (-1.070, -0.10, 0.605, 0.206),
    (-1.178, -0.07, 0.40, 0.176),
    (-1.172, -0.15, 0.215, 0.148),
    (-1.075, -0.32, 0.120, 0.126),
    (-0.985, -0.47, 0.165, 0.106),
    (-0.975, -0.53, 0.28, 0.088),
    (-0.990, -0.54, 0.40, 0.078),
]
EYES = dict(kind="pill", dx=0.254, z=0.048, w=0.121, h=0.336)

# Reference framing: crop origin/size in sheet_1 pixels, body centre, pixels per unit, pose in degrees.
VIEWS = {
    "front": dict(sheet="sheet_1_refs_1_2.jpg", crop=(20, 225, 420, 540), centre=(200.2, 158.2), scale=135.3, yaw=-1.5, pitch=0.0, roll=0.0),
    "side": dict(sheet="sheet_1_refs_1_2.jpg", crop=(411, 225, 735, 540), centre=(154.5, 159.5), scale=132.5, yaw=38.5, pitch=0.0, roll=0.0),
}


def parts():
    ref = (0, -1, 0)
    return [(HORN, dict(ref=ref)), ([(-x, y, z, r) for x, y, z, r in HORN], dict(ref=ref))]

# board close-ups per view, in crop pixels: horn + forehead, then chin; near horn, then cheek
CLOSEUPS = [[(10, 5, 210, 105), (90, 215, 290, 315)], [(0, 5, 200, 105), (15, 175, 215, 275)]]

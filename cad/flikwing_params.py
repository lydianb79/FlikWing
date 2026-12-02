"""Hardware envelopes and layout constants shared by the CAD build, mass model and viewer (mm).

Measure your own parts and change the numbers here before printing: every pocket and tray is built from them.
"""
import geom as G

# ---------------------------------------------------------------- hardware envelopes
CAM = dict(w=10.5, h=16.5, d=11.5, fit=0.4, tilt=15.0, recess=2.0)   # DJI O4 Lite camera (W x H x depth), uptilt in deg
O4 = dict(l=30.5, w=30.5, h=5.0, pattern=25.5)                      # DJI O4 Air Unit Lite, M2 25.5 x 25.5
BAT = dict(l=75.0, w=38.0, h=24.0)                                   # largest pack the tray takes (inner size)
# packs the tray is laid out for (l, w, h, grams)
PACKS = {
    "3S 850 LiPo": (60.0, 31.0, 24.0, 75.0),
    "3S 1100 LiPo": (72.0, 35.0, 22.0, 95.0),
    "2S1P 18650 Li-ion": (68.0, 37.0, 19.0, 100.0),
}
FC = dict(l=37.0, w=26.0, h=14.0, x0=122.0)                         # SpeedyBee F405 Wing Mini stack
FC_PATTERNS = (20.0, 25.5)                                          # FC plate slots take 20 x 20 to 25.5 x 25.5 (M2)
SERVO = dict(l=28.5, w=23.5, t=8.7)                                 # 4-5 g servo (EMAX ES9051 class) lying flat, incl. ears
SPAR = dict(x=215.0, z=0.8, d=5.0, half=200.0)                      # 5 x 3 mm CF tube, 400 mm, through the pod
FIT = 0.3                                                           # diametral clearance for rods in LW-PLA

# ---------------------------------------------------------------- body / bay
SKIN = 1.6                      # pod wall
RIM = 3.6                       # thickened wall band where canopy and body meet
FLOOR_Z = -10.0                 # flat bay floor (the trays stand on it)
Z_CAN = 15.0                    # canopy split plane
BAY_X = (28.0, 182.0)           # electronics bay, nose to rear bulkhead
CANOPY_X = (34.0, 200.0)
TENT_C = 13.5                   # canopy roof: flat for +-13.5 mm, then 45 deg (prints rim-down without support)
INTAKES = dict(y=(7.4, 10.4), h=9.0)  # cooling intakes beside the camera, straight onto the O4 Lite
MAGNETS = [(192.0, 11.0), (192.0, -11.0)]   # 5 x 2 mm, rear bulkhead
NACA = dict(x0=38.0, x1=72.0, w0=7.0, w1=15.0, depth=6.0)     # NACA duct in the canopy, over the O4 Lite
EXHAUST_X = (126.0, 154.0)      # rear canopy vents over the FC: four slots along the flow
EXHAUST_Y = (-7.5, -2.5, 2.5, 7.5)
X_MID = 152.0                   # centre body is printed as a front and a rear piece
MID_KEYS_Y = (-36.0, 36.0)

# ---------------------------------------------------------------- trays (PLA)
BTRAY = dict(x0=39.0, l=80.0, t=1.6, wall=1.2, lip=6.0, rail=2.0)   # battery tray: base, side walls, feet
O4TRAY = dict(x0=28.6, foot=10.0, w=35.0, t=1.6, post=3.0, zc=7.4)  # upright O4 Lite tray: foot, back plate, 3 mm standoffs; board centre height

# ---------------------------------------------------------------- wing
SERVO_POCKET = dict(x0=160.0, y0=84.0)
HORN_Y = 118.0
SPLIT_KEYS_X = (150.0, 185.0)   # upright keys in the inner / outer panel joint
ROOT_KEYS_X = (125.0, 200.0, 237.0)   # flat keys in the glued wing root
KEY = dict(w=8.0, l=16.0, t=2.0, fit=0.3)
SLIT = 0.12                     # vase-mode slit width (ribs, keyholes)
TOP_SKIN = 0.8                  # skin left above a slit: well above one line width (0.42)
RIB_A = dict(slope=0.9, c0=105, c1=315, step=45)      # ribs along the sweep: x = c + slope * (y - 60)
RIB_B = dict(slope=-0.5, c0=155, c1=445, step=48)    # crossing ribs
HINGE_S = (10.0, 40.0, 108.0, 140.0)                 # TPU hinge links along the hinge line, clear of the horn pocket and the split (asserted)
HINGE_LINK = dict(l=13.0, w=9.4, t=0.8)
SKID = dict(x0=36.0, x1=246.0, w=8.0, t=1.0)
NOSE_KEYS = ((13.0, 0.0),)      # (y, z) of the flat keys in the nose / body joint, mirrored, beside the camera pocket

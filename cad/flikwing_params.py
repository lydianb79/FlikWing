"""Hardware envelopes and layout constants shared by the CAD build, mass model and viewer (mm).

Measure your own parts and change the numbers here before printing: every pocket and tray is built from them.
"""
import geom as G

# ---------------------------------------------------------------- hardware envelopes
CAM = dict(w=10.5, h=16.5, d=11.5, fit=0.4, tilt=15.0, recess=2.0)   # DJI O4 Lite camera (W x H x depth), uptilt in deg
O4 = dict(l=30.5, w=30.5, h=5.0, pattern=25.5)                      # DJI O4 Air Unit Lite, M2 25.5 x 25.5
BAT = dict(l=62.0, w=32.0, h=22.0)                                   # largest pack the tray takes (inner size): 3S 650-750 class
# packs the tray is laid out for (l, w, h, grams)
PACKS = {
    "3S 750 LiPo (Tattu)": (58.0, 31.0, 21.0, 68.0),      # the reference pack: balances with no nose weight
    "3S 650 LiPo": (57.0, 30.0, 20.0, 58.0),
}
REF_PACK = "3S 750 LiPo (Tattu)"
FC = dict(l=37.0, w=26.0, h=14.0, x0=96.0)                         # SpeedyBee F405 Wing Mini stack
FC_PATTERNS = (20.0, 25.5)                                          # FC plate slots take 20 x 20 to 25.5 x 25.5 (M2)
SERVO = dict(l=28.5, w=23.5, t=8.7)                                 # 4-5 g servo (EMAX ES9051 class) lying flat, incl. ears
SPAR = dict(x=205.0, z=1.0, d=5.0, half=200.0)                      # 5 x 3 mm CF tube, 400 mm, through the pod
FIT = 0.3                                                           # diametral clearance for rods in LW-PLA

# ---------------------------------------------------------------- body / bay
SKIN = 1.6                      # pod wall
RIM = 3.6                       # thickened wall band where canopy and body meet
FLOOR_Z = -14.0                 # flat bay floor (the trays stand on it)
Z_CAN = 14.0                    # canopy split plane
BAY_X = (22.0, 190.0)           # electronics bay, nose to rear bulkhead
CANOPY_X = (28.0, 215.0)
TENT_C = 12.0                   # canopy roof: flat for +-12 mm, then 45 deg (prints rim-down without support)
INTAKES = dict(y=(7.4, 10.4), z=(-9.0, -2.0))  # cooling intakes beside the camera, into the tunnel under the battery deck
MAGNETS = [(205.0, 14.0), (205.0, -14.0)]   # 5 x 2 mm, rear bulkhead
NACA = dict(x0=34.0, x1=66.0, w0=8.0, w1=16.0, depth=6.0)     # NACA duct in the canopy roof (as on the Flik)
EXHAUST_X = (100.0, 128.0)      # rear canopy vents over the FC: four slots along the flow
EXHAUST_Y = (-7.5, -2.5, 2.5, 7.5)
X_MID = 150.0                   # body is printed as a front and a rear piece
MID_KEYS_Y = (-56.0, 56.0)

# ---------------------------------------------------------------- trays (PLA)
BTRAY = dict(x0=23.0, l=72.0, t=1.6, wall=1.2, lip=6.0, skirt=1.6)   # battery deck: base, side walls; side skirts to the floor form the O4/ESC tunnel
O4TRAY = dict(x0=23.6, l=33.0, w=31.0, t=1.6, post=1.5, gap=0.6)    # flat O4 Lite tray on the floor, under the battery deck; gap = board top to deck

# ---------------------------------------------------------------- wing
SERVO_POCKET = dict(x0=156.0, y0=106.0)     # servo arm ends up at about y = 128, straight ahead of the horn
HORN_Y = 128.0
# flush servo cover: drops into the pocket opening, top = wing skin, flat underside on the servo; slot for the arm
SERVO_COVER = dict(deepen=0.8, fit=0.15, slot_w=6.0, slot_end=2.0, slot_out=0.5, min_t=0.75)
# pin horn (as the usual moulded ones): arm with 4 holes over the hinge line, base bar on the elevon, a pin through the
# elevon and a backing plate underneath. x values are measured from the hinge line.
HORN = dict(t=2.0, pin_x=10.0, pin_w=4.0, holes=(8.0, 11.5, 15.0, 18.5), hole_d=1.5, base=(2.0, 17.0), base_h=2.0,
            plate=(10.0, 8.0, 1.5), fit=0.15)
SPLIT_KEYS_X = (165.0, 222.0)   # flat keys in the inner / outer panel joint (the wing is too thin for upright ones)
ROOT_KEYS_X = (112.0, 140.0, 226.0)   # flat keys in the glued wing root
KEY = dict(w=8.0, l=16.0, t=2.0, fit=0.3)
SLIT = 0.12                     # vase-mode slit width (ribs, keyholes)
TOP_SKIN = 0.8                  # skin left above a slit: well above one line width (0.42)
RIB_A = dict(slope=0.9, c0=60, c1=330, step=45)      # ribs along the sweep: x = c + slope * (y - 60)
RIB_B = dict(slope=-0.5, c0=120, c1=460, step=48)    # crossing ribs
HINGE_S = (4.0, 24.0, 93.5, 118.0)          # TPU hinge links along the hinge line, clear of the horn pocket and the split (asserted)
HINGE_LINK = dict(l=13.0, w=9.4, t=0.8)
ELEVON_GAP = 1.5                # clearance at both elevon ends, square to the hinge axis
SKID = dict(x0=30.0, x1=250.0, w=8.0, t=1.0)
NOSE_KEYS = ((16.0, 0.0),)      # (y, z) of the flat keys in the nose / body joint, mirrored, beside the camera pocket
WINGLET = dict(t=1.2, h=70.0, plug=7.0, plug_off=0.7, plug_wall=1.2, flange=0.8, sheet=2.0)   # tip cap (plug + flange) + flat winglet

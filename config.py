import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CLIPS_DIR = os.path.join(BASE_DIR, "clips")

# Motion detection
MOTION_THRESHOLD = 1.5
COOLDOWN_SECONDS = 6
MIN_CONTOUR_AREA = 800

# Aura edit behavior
FREEZE_HOLD_SECONDS = 1.6
FREEZE_INSERT_POINT = 0.5

# --- Freeze frame FX ---
ZOOM_PUNCH_ENABLED = True
ZOOM_PUNCH_FRAMES = 6        # frames for the punch-in
ZOOM_PUNCH_START_SCALE = 1.25

GLITCH_ENABLED = True
GLITCH_FRAMES = 4            # frames of glitch/flash right after the punch

TEXT_OVERLAY_ENABLED = True
AURA_TEXT_PREFIX = "AURA +"
AURA_TEXT_MIN = 1000
AURA_TEXT_MAX = 9999
TEXT_PULSE_SPEED = 6         # higher = faster pulse

# --- Audio ---
AUDIO_ENABLED = True

CAM_INDEX = 0
WINDOW_NAME = "AURA CAM"

# Playback duration
MIN_EDIT_DURATION_SECONDS = 3   # total time the aura edit plays, minimum
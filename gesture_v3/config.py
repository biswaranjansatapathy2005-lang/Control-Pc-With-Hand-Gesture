
"""
Centralized source of truth for all physics, UI, and logic constants.
"""
import math
import pyautogui

# --- SYSTEM ---
APP_NAME = "J.A.R.V.I.S Gesture Interface"
WINDOW_WIDTH, WINDOW_HEIGHT = pyautogui.size()
CAMERA_WIDTH, CAMERA_HEIGHT = 640, 480
TARGET_FPS = 60

# --- PERCEPTION (OneEuroFilter) ---
# Low-jitter smoothing parameters
# --- PERCEPTION (OneEuroFilter) ---
# Low-jitter smoothing parameters
ONE_EURO_MIN_CUTOFF = 0.5   # Hz. Higher = less lag
ONE_EURO_BETA = 1.0         # Higher = more responsive

# --- GESTURE CONFIG ---
PINCH_THRESHOLD_RATIO = 0.3 # Stricter (was 0.5) to prevent ghost clicks
PINCH_THRESHOLD_NORM = 0.08 # For backward compatibility in logic

# --- V6 RELATIVE PHYSICS (AIR MOUSE) ---
DEAD_ZONE = 0.002        # Slightly higher deadzone
BASE_SENSITIVITY = 3.0   # 
ACCELERATION_FACTOR = 5.0 # Reduced extreme accel
MAX_SENSITIVITY = 12.0   # Cap
DELTA_SMOOTHING = 0.5    # Less smoothing = less lag

# --- GESTURES ---
# Pinch
CLICK_COOLDOWN = 0.4 # Increased checks

# Scroll
SCROLL_SPEED = 25 # Faster to compensate for throttling
SCROLL_DEADZONE = 0.05

# Drag (Toggle)
DRAG_TOGGLE_COOLDOWN = 1.0 # Prevent double-toggle
COLOR_DRAG_ACTIVE = (0, 255, 0) # Green (Locked)

# --- UI COLORS (BGR) ---
COLOR_IDLE = (255, 255, 0)      # Cyan
COLOR_MOVE = (255, 255, 255)    # White (Open Palm)
COLOR_CLICK = (0, 0, 255)       # Red
COLOR_RIGHT_CLICK = (255, 0, 0) # Blue
COLOR_SCROLL = (255, 0, 255)    # Magenta
COLOR_LOCK = (0, 255, 255)      # Yellow/Cyan
COLOR_TEXT = (255, 255, 255)

# --- SAFETY ---
FAILSAFE_FPS = 1  # Almost disabled to prevent freeze loops

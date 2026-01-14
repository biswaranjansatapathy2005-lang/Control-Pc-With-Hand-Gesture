from collections import deque
import time
import math
from gesture_v3 import config

class GestureClassifier:
    """
    Intent Engine.
    Uses confidence buckets to determine gesture state.
    States:
    - IDLE: No hand or erratic movement
    - HOVER: Hand detected, cursor moving
    - CLICK_PENDING: Pinch detected, accumulating confidence
    - CLICK: Pinch confirmed
    - DRAG: Pinch held + movement (Future)
    """
    def __init__(self):
        self.state = "IDLE"
        self.pinch_confidence = 0.0
        self.last_update = time.time()
        
        # Tip Indices
        self.THUMB_TIP = 4
        self.INDEX_TIP = 8

    def process(self, landmarks):
        """
        Analyze landmarks to determine intent.
        """
        if not landmarks:
            self.state = "IDLE"
            return self.state, {}

        # 1. References
        wrist = landmarks[0]
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        index_pip = landmarks[6]
        middle_tip = landmarks[12]
        middle_pip = landmarks[10]
        ring_tip = landmarks[16]
        ring_pip = landmarks[14]
        pinky_tip = landmarks[20]
        pinky_pip = landmarks[18]
        
        # Hand size reference
        hand_size = math.hypot(landmarks[5].x - landmarks[17].x, landmarks[5].y - landmarks[17].y)
        if hand_size < 0.01: hand_size = 0.01

        # 2. Basic States
        index_up = index_tip.y < index_pip.y
        middle_up = middle_tip.y < middle_pip.y
        ring_up = ring_tip.y < ring_pip.y
        pinky_up = pinky_tip.y < pinky_pip.y # Required to distinguish from Palm
        
        # 3. Pinch Distances
        dist_index_pinch = math.hypot(thumb_tip.x - index_tip.x, thumb_tip.y - index_tip.y)
        dist_middle_pinch = math.hypot(thumb_tip.x - middle_tip.x, thumb_tip.y - middle_tip.y)
        
        # Thresholds relative to hand size
        thresh = hand_size * config.PINCH_THRESHOLD_RATIO
        
        new_state = "IDLE"

        # Thumb Logic: Check if thumb is tucked in (distance to Pinky MCP vs Hand Size)
        # Thumb TIP to Pinky MCP is small -> Tucked. Large -> Open (Palm)
        dist_thumb_tuck = math.hypot(thumb_tip.x - landmarks[17].x, thumb_tip.y - landmarks[17].y)
        thumb_tucked = dist_thumb_tuck < (hand_size * 0.8) # 1.0 is roughly fully open
        
        # --- PRIORITY BASED GESTURES ---
        
        # A. CLICKs (Pinch)
        if dist_index_pinch < thresh:
            new_state = "CLICK_LEFT"
        elif dist_middle_pinch < thresh:
            new_state = "CLICK_RIGHT"
            
        # B. SCROLL LOCKED (3 Fingers: Index, Middle, Ring UP. Thumb Tucked. Pinky ignored)
        elif index_up and middle_up and ring_up and thumb_tucked:
            new_state = "SCROLL_LOCKED"
            
        # C. SCROLL (Peace Sign: Index & Middle UP, Ring DOWN)
        elif index_up and middle_up and not ring_up:
            new_state = "SCROLL"
            
        # D. MOVE (Any primarily vertical finger or palm)
        elif index_up or middle_up or ring_up:
            new_state = "MOVE"
            
        # E. IDLE / FIST
        else:
            new_state = "IDLE"

        # Stability history
        if not hasattr(self, 'state_history'): self.state_history = deque(maxlen=3)
        self.state_history.append(new_state)
        
        # Debounce: Clicks need to be instant (1 frame), SCROLL_LOCKED needs consistency (3/3)
        if new_state in ["CLICK_LEFT", "CLICK_RIGHT"]:
            self.state = new_state  # Instant response for clicks
        elif new_state == "SCROLL_LOCKED":
            if self.state_history.count("SCROLL_LOCKED") >= 3:
                self.state = "SCROLL_LOCKED"
        else:
            # Other states require 2/3 frames
            if self.state_history.count(new_state) >= 2:
                self.state = new_state
            
        return self.state, {"hand_size": hand_size}

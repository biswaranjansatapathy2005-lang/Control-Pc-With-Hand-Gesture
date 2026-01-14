
import cv2
import time
import numpy as np
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtGui import QImage

# Import V3 logic to reuse it (Facade Pattern)
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from gesture_v3.perception.tracker import HandTracker
from gesture_v3.perception.smoothing import OneEuroFilter
from gesture_v3.intent.classifier import GestureClassifier
from gesture_v3.control.mouse_physics import PhysicsCursor
from gesture_v3.ui.hud import CinematicHUD
from gesture_v3 import config

class GestureService(QThread):
    """
    Background worker that runs the CV loop.
    Decouples processing from the GUI thread.
    """
    frame_processed = pyqtSignal(QImage)
    status_update = pyqtSignal(dict) # FPS, State, etc.
    
    def __init__(self, shared_state):
        super().__init__()
        self.shared_state = shared_state
        self.running = False
        self.paused = False
        
        # PERFORMANCE TWEAKS
        import pyautogui
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0 # Critical for smooth cursor
        
    def stop(self):
        self.running = False
        self.wait()

    def run(self):
        self.running = True
        
        # Initialize Logic (V3 modules)
        tracker = HandTracker()
        smoother = OneEuroFilter(time.time(), [0.5, 0.5], min_cutoff=0.1, beta=0.5)
        classifier = GestureClassifier()
        cursor = PhysicsCursor()
        hud = CinematicHUD()
        
        # Camera Setup
        cap = cv2.VideoCapture(self.shared_state.get("camera_id"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 60)
        
        last_time = time.time()
        
        # Initialize State Variables
        self.drag_active = False
        self.last_toggle_time = 0
        self.last_click_time = 0
        self.cursor_locked = False
        self.last_lock_trigger = 0
        self.cursor_locked = False
        self.last_lock_trigger = 0
        self.last_scroll_y = 0 # Initialize scroll reference
        self.last_scroll_time = 0
        
        # PERFORMANCE TWEAKS
        import pyautogui
        pyautogui.PAUSE = 0 # Critical for smooth cursor
        pyautogui.FAILSAFE = False
        
        self.frame_count = 0
        
        while self.running:
            if self.paused:
                time.sleep(0.1)
                continue
                
            success, img = cap.read()
            if not success:
                time.sleep(0.01)
                continue
                
            # Mirror
            img = cv2.flip(img, 1)
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # --- Logic Loop ---
            current_time = time.time()
            dt = current_time - last_time
            last_time = current_time
            
            # 1. Tracking
            ts = int(current_time * 1000)
            res = tracker.process(img_rgb, ts)
            
            state = "IDLE"
            confidence = 0.0
            
            if res.hand_landmarks:
                marks = res.hand_landmarks[0]
                
                # 2. Smoothing (Index Tip)
                raw = marks[8] 
                norm_x, norm_y = raw.x, raw.y # Needed for scrolling
                filtered = smoother(current_time, [norm_x, norm_y])
                
                # 3. Classifier
                state, meta = classifier.process(marks)
                # Raw state needed for drag logic check
                raw_state = state 
                confidence = meta.get("confidence", 0.0)
                
                # 4. Physics & Mouse
                curr_x, curr_y = filtered[0], filtered[1]
                delta_x, delta_y = 0.0, 0.0
                
                if hasattr(self, 'prev_hand_x'):
                    delta_x = curr_x - self.prev_hand_x
                    delta_y = curr_y - self.prev_hand_y
                
                self.prev_hand_x = curr_x
                self.prev_hand_y = curr_y

                # Apply Sensitivity
                sens = self.shared_state.get("sensitivity")
                delta_x *= sens
                delta_y *= sens

                # --- V6 STATE MACHINE & ACTION EXECUTION ---
                
                # 0. CURSOR LOCK TOGGLE (SCROLL_LOCKED state)
                if state == "SCROLL_LOCKED":
                    if (current_time - self.last_lock_trigger) > 0.5:
                        self.cursor_locked = not self.cursor_locked
                        self.last_lock_trigger = current_time

                # 1. DRAG TOGGLE LOGIC (FIST)
                if state == "FIST":
                    if (current_time - self.last_toggle_time) > config.DRAG_TOGGLE_COOLDOWN:
                        self.drag_active = not self.drag_active
                        self.last_toggle_time = current_time
                        
                        if self.drag_active:
                            pyautogui.mouseDown()
                        else:
                            pyautogui.mouseUp()

                # 2. EXECUTE ACTIONS
                # A. DRAG MODE (Active)
                if self.drag_active:
                    state = "DRAG_ACTIVE" # Override state for HUD
                    # Allow movement if not doing exclusive action
                    if raw_state in ["MOVE", "IDLE", "FIST"]: 
                         cursor.update_relative(delta_x, delta_y, dt)
                
                # B. NORMAL MODE
                else:
                    # Cursor Control: Skip if locked or clicking
                    if not self.cursor_locked and state not in ["CLICK_LEFT", "CLICK_RIGHT", "SCROLL_LOCKED"]:
                         cursor.update_relative(delta_x, delta_y, dt)
                    
                    # Clicks
                    if state == "CLICK_LEFT":
                        if (current_time - self.last_click_time) > config.CLICK_COOLDOWN:
                             pyautogui.click()
                             self.last_click_time = current_time
                             # Visual feedback on camera
                             cv2.circle(img, (int(norm_x*640), int(norm_y*480)), 50, (0, 0, 255), 4)

                    elif state == "CLICK_RIGHT":
                        if (current_time - self.last_click_time) > config.CLICK_COOLDOWN:
                             pyautogui.rightClick()
                             self.last_click_time = current_time
                    
                    elif state == "SCROLL" or self.cursor_locked:
                        # Scroll Logic
                        if hasattr(self, 'last_scroll_y_val'): # Use different name to avoid init issues
                             dy = norm_y - self.last_scroll_y_val
                             current_time = time.time()
                             if abs(dy) > 0.003 and (current_time - self.last_scroll_time) > 0.08: # THROTTLE: Reduced frequency for stability
                                 scroll_amount = int(-dy * config.SCROLL_SPEED * 8)
                                 pyautogui.scroll(scroll_amount)
                                 self.last_scroll_time = current_time
                        self.last_scroll_y_val = norm_y
                    else:
                        # Start tracking scroll from fresh point next time
                        if hasattr(self, 'last_scroll_y_val'): 
                             del self.last_scroll_y_val

                # Pass to HUD
                display_state = "LOCKED" if self.cursor_locked else state
                if self.shared_state.get("show_hud"):
                   hud.draw(img, marks, display_state, confidence)
                   
                self.shared_state.update_runtime(int(1/dt) if dt>0 else 0, state, True)
                
            else:
                # HAND LOST SAFETY
                if self.drag_active:
                    pyautogui.mouseUp()
                    self.drag_active = False
                    print("Hand lost. Safety Drop.")

                # Reset Delta
                if hasattr(self, 'prev_hand_x'): 
                    del self.prev_hand_x
                    del self.prev_hand_y
                
                self.shared_state.update_runtime(int(1/dt) if dt>0 else 0, "IDLE", False)
                hud.draw(img, None, "IDLE", 0.0)

            # --- Convert to Qt Image ---
            # OPTIMIZATION: Only update GUI every 2nd frame (30 FPS) to free up resources for Physics (60 FPS)
            # This prevents the "Freeze" caused by flooding the GUI event loop
            if self.frame_count % 2 == 0:
                h, w, ch = img.shape
                bytes_per_line = ch * w
                img_disp = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                qt_img = QImage(img_disp.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
                
                self.frame_processed.emit(qt_img.copy())
            
            self.frame_count += 1
            
        cap.release()

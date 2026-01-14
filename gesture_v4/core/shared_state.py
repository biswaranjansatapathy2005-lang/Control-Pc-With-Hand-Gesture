
from PyQt6.QtCore import QObject, pyqtSignal, QMutex

class SharedState(QObject):
    """
    Thread-safe store for settings shared between GUI and Logic.
    """
    settings_changed = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self._mutex = QMutex()
        
        # Default Settings
        self._settings = {
            "camera_id": 0,
            "min_detection_confidence": 0.7,
            "min_tracking_confidence": 0.5,
            "smoothing_factor": 0.5,
            "sensitivity": 1.0, # Multiplier for mouse movement
            "click_cooldown": 0.3,
            "use_gpu": False,
            "show_hud": True
        }
        
        # Runtime State (Read-only for GUI, Write by Service)
        self.fps = 0
        self.gesture_state = "IDLE"
        self.is_tracking = False

    def get(self, key):
        self._mutex.lock()
        val = self._settings.get(key)
        self._mutex.unlock()
        return val

    def set(self, key, value):
        self._mutex.lock()
        self._settings[key] = value
        self._mutex.unlock()
        self.settings_changed.emit()

    def update_runtime(self, fps, state, tracking):
        # fast update, maybe no mutex if we accept tearing, 
        # but better safe for now.
        self._mutex.lock()
        self.fps = fps
        self.gesture_state = state
        self.is_tracking = tracking
        self._mutex.unlock()

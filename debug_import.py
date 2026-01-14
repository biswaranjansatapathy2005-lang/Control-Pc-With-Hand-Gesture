
import sys
import os
import traceback

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("Testing Imports...")

try:
    import PyQt6
    print("PyQt6: OK")
except ImportError:
    print("PyQt6: FAILED")
    traceback.print_exc()

try:
    from PyQt6.QtWidgets import QApplication
    print("PyQt6.QtWidgets: OK")
except ImportError:
    print("PyQt6.QtWidgets: FAILED")
    traceback.print_exc()

try:
    import gesture_v4.ui.main_window
    print("gesture_v4.ui.main_window: OK")
except ImportError:
    print("gesture_v4.ui.main_window: FAILED")
    traceback.print_exc()
except Exception:
    print("gesture_v4.ui.main_window: CRASHED")
    traceback.print_exc()

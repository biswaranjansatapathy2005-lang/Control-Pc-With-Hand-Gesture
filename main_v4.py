
import sys
import os

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from PyQt6.QtWidgets import QApplication
    from gesture_v4.ui.main_window import MainWindow
except ImportError as e:
    print(f"CRITICAL ERROR: Missing Dependencies. Details: {e}")
    import traceback
    traceback.print_exc()
    print("Please run 'python setup_wizard.py' first to install PyQt6 and other requirements.")
    input("Press Enter to exit...")
    sys.exit(1)

def main():
    print("[J.A.R.V.I.S V4] Initializing Professional Interface...")
    
    app = QApplication(sys.argv)
    
    # Modern font
    font = app.font()
    font.setFamily("Segoe UI")
    font.setPointSize(10)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()

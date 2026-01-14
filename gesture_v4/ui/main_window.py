
import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QTabWidget, 
                             QSlider, QGroupBox, QGridLayout, QFrame)
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QImage, QPixmap, QFont, QIcon
# import qdarktheme (Removed due to compatibility issues)

from gesture_v4.core.shared_state import SharedState
from gesture_v4.core.service import GestureService

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S | Gesture Interface V4")
        self.resize(1200, 800)
        
        # State & Service
        self.shared_state = SharedState()
        self.service = GestureService(self.shared_state)
        
        # Signals
        self.service.frame_processed.connect(self.update_video_feed)
        self.shared_state.settings_changed.connect(self.on_settings_changed)
        
        # UI Setup
        self.setup_ui()
        
        # Apply Manual Dark Theme
        self.apply_dark_theme()

    def apply_dark_theme(self):
        from PyQt6.QtGui import QPalette, QColor
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor(53, 53, 53))
        palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
        palette.setColor(QPalette.ColorRole.Base, QColor(25, 25, 25))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(53, 53, 53))
        palette.setColor(QPalette.ColorRole.ToolTipBase, Qt.GlobalColor.white)
        palette.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)
        palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
        palette.setColor(QPalette.ColorRole.Button, QColor(53, 53, 53))
        palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
        palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
        palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
        palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)
        QApplication.setPalette(palette)
        QApplication.setStyle("Fusion")

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # --- LEFT PANEL: CAMERA PREVIEW ---
        video_container = QGroupBox("Live Feed")
        video_layout = QVBoxLayout(video_container)
        
        self.video_label = QLabel("Camera Offline")
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setMinimumSize(640, 480)
        video_layout.addWidget(self.video_label)
        
        # Controls below video
        controls_layout = QHBoxLayout()
        self.btn_start = QPushButton("INITIALIZE SYSTEM")
        self.btn_start.setCheckable(True)
        self.btn_start.setFixedHeight(40)
        self.btn_start.clicked.connect(self.toggle_service)
        controls_layout.addWidget(self.btn_start)
        
        video_layout.addLayout(controls_layout)
        
        # --- RIGHT PANEL: DASHBOARD & SETTINGS ---
        right_panel = QTabWidget()
        
        # Tab 1: Dashboard
        self.inputs_tab = QWidget()
        self.setup_dashboard_tab()
        right_panel.addTab(self.inputs_tab, "Dashboard")
        
        # Tab 2: Configuration
        self.config_tab = QWidget()
        self.setup_settings_tab()
        right_panel.addTab(self.config_tab, "Configuration")
        
        # Layout Assembly
        main_layout.addWidget(video_container, 70)
        main_layout.addWidget(right_panel, 30)

    def setup_dashboard_tab(self):
        layout = QVBoxLayout(self.inputs_tab)
        
        # Status Box
        status_group = QGroupBox("System Status")
        status_layout = QGridLayout(status_group)
        
        self.lbl_fps = QLabel("FPS: 0")
        self.lbl_state = QLabel("STATE: OFF")
        self.lbl_tracking = QLabel("TRACKING: NO")
        
        font_large = QFont()
        font_large.setPointSize(12)
        font_large.setBold(True)
        
        for lbl in [self.lbl_fps, self.lbl_state, self.lbl_tracking]:
            lbl.setFont(font_large)
            
        status_layout.addWidget(QLabel("Frame Rate:"), 0, 0)
        status_layout.addWidget(self.lbl_fps, 0, 1)
        status_layout.addWidget(QLabel("Gesture:"), 1, 0)
        status_layout.addWidget(self.lbl_state, 1, 1)
        status_layout.addWidget(QLabel("Hand Found:"), 2, 0)
        status_layout.addWidget(self.lbl_tracking, 2, 1)
        
        layout.addWidget(status_group)
        layout.addStretch()

    def setup_settings_tab(self):
        layout = QVBoxLayout(self.config_tab)
        
        # Sensitivity
        sens_group = QGroupBox("Control Physics")
        sens_layout = QVBoxLayout(sens_group)
        
        sens_label = QLabel("Sensitivity (1.0)")
        sens_slider = QSlider(Qt.Orientation.Horizontal)
        sens_slider.setRange(1, 50) # 0.1 to 5.0
        sens_slider.setValue(10)
        sens_slider.valueChanged.connect(lambda v: self.update_setting("sensitivity", v/10.0, sens_label))
        
        sens_layout.addWidget(sens_label)
        sens_layout.addWidget(sens_slider)
        layout.addWidget(sens_group)
        
        layout.addStretch()
        
    def update_setting(self, key, value, label_widget=None):
        self.shared_state.set(key, value)
        if label_widget:
            label_widget.setText(f"{key.capitalize()} ({value})")

    def toggle_service(self, checked):
        if checked:
            self.btn_start.setText("TERMINATE SYSTEM")
            self.btn_start.setStyleSheet("background-color: #ff3333; color: white;")
            self.service.start()
        else:
            self.btn_start.setText("INITIALIZE SYSTEM")
            self.btn_start.setStyleSheet("")
            self.service.stop()

    @pyqtSlot(QImage)
    def update_video_feed(self, qt_img):
        # Scale to fit label while keeping aspect ratio
        scaled_pixmap = QPixmap.fromImage(qt_img).scaled(
            self.video_label.size(), 
            Qt.AspectRatioMode.KeepAspectRatio, 
            Qt.TransformationMode.SmoothTransformation
        )
        self.video_label.setPixmap(scaled_pixmap)
        
        # Update Status Labels from Shared State
        self.lbl_fps.setText(f"FPS: {self.shared_state.fps}")
        self.lbl_state.setText(f"STATE: {self.shared_state.gesture_state}")
        
        color = "#00ff00" if self.shared_state.is_tracking else "#ff0000"
        self.lbl_tracking.setStyleSheet(f"color: {color}")
        self.lbl_tracking.setText("YES" if self.shared_state.is_tracking else "NO")

    @pyqtSlot()
    def on_settings_changed(self):
        pass # Optional: Feedback in UI

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

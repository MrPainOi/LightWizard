import sys
from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QColor, QFont, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QSlider,
    QLineEdit,
    QTextEdit,
    QProgressBar,
    QColorDialog,
    QFrame,
    QGroupBox,
    QComboBox,
    QCheckBox
)
from controller import Controller


class WizMusicSyncUI(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.controller: Controller = Controller(log_callback=self.log_message)

        self.setWindowTitle("LightWizard - WiZ Music Sync")
        self.resize(950, 650)
        self.setMinimumSize(900, 600)

        # Apply Global Dark Theme CSS
        self.setStyleSheet("""
            QMainWindow {
                background-color: #12121e;
            }
            QWidget {
                color: #e0e0ed;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
            }
            QGroupBox {
                border: 2px solid #23233a;
                border-radius: 12px;
                margin-top: 15px;
                padding-top: 15px;
                font-weight: bold;
                color: #00d2ff;
                background-color: #1a1a2e;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 10px;
                background-color: #12121e;
            }
            QLabel {
                font-weight: 500;
            }
            QLineEdit {
                background-color: #0c0c16;
                border: 1px solid #333352;
                border-radius: 6px;
                padding: 6px 10px;
                color: #ffffff;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #00d2ff;
            }
            QPushButton {
                background-color: #2b2b48;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                min-height: 20px;
            }
            QPushButton:hover {
                background-color: #3b3b5c;
            }
            QPushButton:pressed {
                background-color: #1b1b30;
            }
            QSlider::groove:horizontal {
                border: 1px solid #2b2b48;
                height: 8px;
                background: #0c0c16;
                margin: 2px 0;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #00d2ff;
                border: 1px solid #00a8ff;
                width: 18px;
                height: 18px;
                margin: -5px 0;
                border-radius: 9px;
            }
            QSlider::handle:horizontal:hover {
                background: #60efff;
            }
            QProgressBar {
                border: 1px solid #23233a;
                border-radius: 8px;
                text-align: center;
                background-color: #0c0c16;
                height: 24px;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #00f0ff, stop:0.4 #00ff87, stop:0.7 #ffaa00, stop:1 #ff007f);
                border-radius: 8px;
            }
            QTextEdit {
                background-color: #08080f;
                border: 1px solid #23233a;
                border-radius: 8px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 12px;
                color: #00ff87;
            }
            QComboBox {
                background-color: #0c0c16;
                border: 1px solid #333352;
                border-radius: 6px;
                padding: 6px 10px;
                color: #ffffff;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #00d2ff;
                width: 0;
                height: 0;
                margin-right: 10px;
            }
            QComboBox QAbstractItemView {
                background-color: #0c0c16;
                border: 1px solid #333352;
                selection-background-color: #2b2b48;
                color: #ffffff;
            }
            QCheckBox {
                spacing: 6px;
                font-weight: bold;
                color: #e0e0ed;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                background-color: #0c0c16;
                border: 1px solid #333352;
                border-radius: 4px;
            }
            QCheckBox::indicator:checked {
                background-color: #00d2ff;
                border: 1px solid #00a8ff;
            }
        """)

        # Main Layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # ----------------- Left Panel (Light Controls) -----------------
        left_panel = QFrame()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(15)

        # Header Title
        title_label = QLabel("LIGHTWIZARD")
        title_label.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00d2ff, stop:1 #ff007f); margin-bottom: 5px;")
        left_layout.addWidget(title_label)

        # Connection Group
        conn_group = QGroupBox("CONNECTION")
        conn_layout = QVBoxLayout(conn_group)
        
        ip_hbox = QHBoxLayout()
        ip_label = QLabel("IP Address:")
        self.ip_input = QLineEdit("192.168.1.5")
        ip_hbox.addWidget(ip_label)
        ip_hbox.addWidget(self.ip_input)
        conn_layout.addLayout(ip_hbox)

        self.connect_btn = QPushButton("Connect")
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background-color: #00d2ff;
                color: #0c0c16;
            }
            QPushButton:hover {
                background-color: #60efff;
            }
        """)
        self.connect_btn.clicked.connect(self.connect_light)
        conn_layout.addWidget(self.connect_btn)

        # Status Indicator
        status_hbox = QHBoxLayout()
        status_lbl = QLabel("Status Lamp:")
        self.status_val = QLabel("DISCONNECTED")
        self.status_val.setStyleSheet("color: #ff3366; font-weight: bold;")
        self.status_led = QFrame()
        self.status_led.setFixedSize(12, 12)
        self.status_led.setStyleSheet("background-color: #ff3366; border-radius: 6px;")
        status_hbox.addWidget(status_lbl)
        status_hbox.addWidget(self.status_led)
        status_hbox.addWidget(self.status_val)
        status_hbox.addStretch()
        conn_layout.addLayout(status_hbox)
        left_layout.addWidget(conn_group)

        # Manual Control Group
        ctrl_group = QGroupBox("MANUAL CONTROLS")
        ctrl_layout = QVBoxLayout(ctrl_group)

        # ON/OFF Buttons
        power_hbox = QHBoxLayout()
        self.on_btn = QPushButton("ON")
        self.on_btn.setStyleSheet("""
            QPushButton {
                background-color: #00ff87;
                color: #0c0c16;
            }
            QPushButton:hover {
                background-color: #50ffaa;
            }
        """)
        self.on_btn.clicked.connect(self.turn_on)
        self.off_btn = QPushButton("OFF")
        self.off_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff3366;
                color: #ffffff;
            }
            QPushButton:hover {
                background-color: #ff6699;
            }
        """)
        self.off_btn.clicked.connect(self.turn_off)
        power_hbox.addWidget(self.on_btn)
        power_hbox.addWidget(self.off_btn)
        ctrl_layout.addLayout(power_hbox)

        # Brightness Slider
        bright_label_hbox = QHBoxLayout()
        bright_label = QLabel("Brightness:")
        self.bright_val = QLabel("100%")
        bright_label_hbox.addWidget(bright_label)
        bright_label_hbox.addWidget(self.bright_val)
        ctrl_layout.addLayout(bright_label_hbox)

        self.bright_slider = QSlider(Qt.Horizontal)
        self.bright_slider.setRange(10, 100)
        self.bright_slider.setValue(100)
        self.bright_slider.valueChanged.connect(self.brightness_changed)
        ctrl_layout.addWidget(self.bright_slider)

        # Color & White Controls
        color_grid = QGridLayout()
        self.color_picker_btn = QPushButton("Select RGB Color")
        self.color_picker_btn.clicked.connect(self.open_color_picker)
        self.color_indicator = QFrame()
        self.color_indicator.setFixedSize(24, 24)
        self.color_indicator.setStyleSheet("background-color: #ffffff; border-radius: 12px; border: 1px solid #333352;")
        
        color_grid.addWidget(self.color_picker_btn, 0, 0)
        color_grid.addWidget(self.color_indicator, 0, 1)

        # White Temperature Buttons
        white_hbox = QHBoxLayout()
        self.warm_white_btn = QPushButton("Warm White")
        self.warm_white_btn.clicked.connect(lambda: self.set_white_mode(2700))
        self.cool_white_btn = QPushButton("Cool White")
        self.cool_white_btn.clicked.connect(lambda: self.set_white_mode(6500))
        white_hbox.addWidget(self.warm_white_btn)
        white_hbox.addWidget(self.cool_white_btn)
        
        ctrl_layout.addLayout(color_grid)
        ctrl_layout.addLayout(white_hbox)
        left_layout.addWidget(ctrl_group)
        main_layout.addWidget(left_panel, stretch=1)

        # ----------------- Right Panel (Music & Logs) -----------------
        right_panel = QFrame()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(15)

        # Music Mode Group
        music_group = QGroupBox("MUSIC MODE")
        music_layout = QVBoxLayout(music_group)

        music_btns = QHBoxLayout()
        self.start_music_btn = QPushButton("Start Music")
        self.start_music_btn.setStyleSheet("""
            QPushButton {
                background-color: #8a2be2;
                color: #ffffff;
            }
            QPushButton:hover {
                background-color: #a154ec;
            }
        """)
        self.start_music_btn.clicked.connect(self.start_music)

        self.stop_music_btn = QPushButton("Stop Music")
        self.stop_music_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b3b5c;
                color: #e0e0ed;
            }
            QPushButton:hover {
                background-color: #4b4b7c;
            }
        """)
        self.stop_music_btn.clicked.connect(self.stop_music)
        music_btns.addWidget(self.start_music_btn)
        music_btns.addWidget(self.stop_music_btn)
        music_layout.addLayout(music_btns)

        # Color Template Selector
        template_hbox = QHBoxLayout()
        template_lbl = QLabel("Color Template:")
        self.template_combo = QComboBox()
        self.template_combo.addItems(["Default Gradient", "RGB Rainbow", "Monochrome", "Sunset Fire"])
        self.template_combo.currentTextChanged.connect(self.template_changed)
        template_hbox.addWidget(template_lbl)
        template_hbox.addWidget(self.template_combo)
        music_layout.addLayout(template_hbox)

        # Beat Visualizer Bar
        beat_lbl = QLabel("Beat Visualizer:")
        music_layout.addWidget(beat_lbl)
        self.beat_bar = QProgressBar()
        self.beat_bar.setValue(0)
        music_layout.addWidget(self.beat_bar)

        # Sensitivity Mode (Auto Checkbox)
        sens_mode_hbox = QHBoxLayout()
        self.auto_sens_checkbox = QCheckBox("Auto Sensitivity")
        self.auto_sens_checkbox.setChecked(True)
        self.auto_sens_checkbox.toggled.connect(self.auto_sens_toggled)
        sens_mode_hbox.addWidget(self.auto_sens_checkbox)
        sens_mode_hbox.addStretch()
        music_layout.addLayout(sens_mode_hbox)

        # Sensitivity Slider
        sens_label_hbox = QHBoxLayout()
        sens_label = QLabel("Sensitivity:")
        self.sens_val = QLabel("1.0")
        sens_label_hbox.addWidget(sens_label)
        sens_label_hbox.addWidget(self.sens_val)
        music_layout.addLayout(sens_label_hbox)

        self.sens_slider = QSlider(Qt.Horizontal)
        self.sens_slider.setRange(1, 40)
        self.sens_slider.setValue(10)  # Default 1.0 (value/10.0)
        self.sens_slider.valueChanged.connect(self.sensitivity_changed)
        
        # Disabled by default since auto is active initially
        self.sens_slider.setEnabled(False)
        self.sens_val.setEnabled(False)
        
        music_layout.addWidget(self.sens_slider)
        
        right_layout.addWidget(music_group)

        # Console / Logs Group
        console_group = QGroupBox("LOG CONSOLE")
        console_layout = QVBoxLayout(console_group)
        self.console_text = QTextEdit()
        self.console_text.setReadOnly(True)
        console_layout.addWidget(self.console_text)
        right_layout.addWidget(console_group, stretch=1)

        main_layout.addWidget(right_panel, stretch=1)

        # Update Visuals Timer (for the GUI level representation)
        self.gui_timer = QTimer()
        self.gui_timer.setInterval(25)  # 40 FPS UI Refresh
        self.gui_timer.timeout.connect(self.update_gui_beat)
        self.gui_timer.start()

        # Initial Log Message
        self.log_message("LightWizard initialised. Ready to connect.")

    @Slot()
    def connect_light(self) -> None:
        ip = self.ip_input.text().strip()
        if not ip:
            self.log_message("Error: IP Address field cannot be empty.")
            return

        success = self.controller.connect_light(ip)
        if success:
            self.status_val.setText("CONNECTED")
            self.status_val.setStyleSheet("color: #00ff87; font-weight: bold;")
            self.status_led.setStyleSheet("background-color: #00ff87; border-radius: 6px;")
        else:
            self.status_val.setText("DISCONNECTED")
            self.status_val.setStyleSheet("color: #ff3366; font-weight: bold;")
            self.status_led.setStyleSheet("background-color: #ff3366; border-radius: 6px;")

    @Slot()
    def turn_on(self) -> None:
        self.controller.turn_on()

    @Slot()
    def turn_off(self) -> None:
        self.controller.turn_off()

    @Slot(int)
    def brightness_changed(self, value: int) -> None:
        self.bright_val.setText(f"{value}%")
        self.controller.set_brightness(value)

    @Slot()
    def open_color_picker(self) -> None:
        color = QColorDialog.getColor(initial=Qt.white, parent=self, title="Choose Light Color")
        if color.isValid():
            r, g, b = color.red(), color.green(), color.blue()
            self.color_indicator.setStyleSheet(f"background-color: rgb({r},{g},{b}); border-radius: 12px; border: 1px solid #333352;")
            self.controller.set_color(r, g, b)

    @Slot(int)
    def set_white_mode(self, temp: int) -> None:
        brightness = self.bright_slider.value()
        self.controller.set_white(temp, brightness)

    @Slot()
    def start_music(self) -> None:
        self.controller.start_music()

    @Slot()
    def stop_music(self) -> None:
        self.controller.stop_music()
        self.beat_bar.setValue(0)

    @Slot(int)
    def sensitivity_changed(self, value: int) -> None:
        sens = value / 10.0
        self.sens_val.setText(f"{sens:.1f}")
        self.controller.set_sensitivity(sens)

    @Slot(bool)
    def auto_sens_toggled(self, checked: bool) -> None:
        self.sens_slider.setEnabled(not checked)
        self.sens_val.setEnabled(not checked)
        self.controller.set_auto_sensitivity(checked)

    @Slot(str)
    def template_changed(self, text: str) -> None:
        mapping = {
            "Default Gradient": "gradient",
            "RGB Rainbow": "rainbow",
            "Monochrome": "monochrome",
            "Sunset Fire": "sunset"
        }
        template = mapping.get(text, "gradient")
        self.controller.set_color_template(template)

    @Slot(str)
    def log_message(self, text: str) -> None:
        self.console_text.append(text)
        # Scroll to bottom
        self.console_text.ensureCursorVisible()

    @Slot()
    def update_gui_beat(self) -> None:
        """Poll the beat level from the controller and update the UI progress bar."""
        if self.controller.music_active:
            level = self.controller.audio.get_level()
            self.beat_bar.setValue(level)
        else:
            self.beat_bar.setValue(0)

    def closeEvent(self, event) -> None:
        # Cleanup threads before closing application
        self.controller.stop_music()
        event.accept()


def run_app() -> None:
    app = QApplication(sys.argv)
    window = WizMusicSyncUI()
    window.show()
    sys.exit(app.exec())

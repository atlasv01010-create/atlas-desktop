from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QCheckBox,
    QSlider,
    QPushButton,
)


def read_int(prefs, key, default, low, high):
    try:
        value = int(prefs.value(key, default))
    except (TypeError, ValueError):
        value = default
    return max(low, min(high, value))


class Settings(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.setWindowTitle("Atlas Settings")
        self.setStyleSheet("""
        QDialog{background:#100e19}
        QLabel,QCheckBox{color:#eeeaf8;font-size:14px}
        QSlider::groove:horizontal{background:#35294d;height:6px;border-radius:3px}
        QSlider::handle:horizontal{background:#b392ff;width:16px;margin:-5px 0;border-radius:8px}""")
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Atlas Settings"))
        layout.addWidget(QLabel("Personalize your experience"))
        label = QLabel(f"Zoom — {window.zoom}%")
        layout.addWidget(label)
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(50, 200)
        slider.setValue(window.zoom)
        slider.valueChanged.connect(window.set_zoom)
        slider.valueChanged.connect(lambda n: label.setText(f"Zoom — {n}%"))
        layout.addWidget(slider)
        top = QCheckBox("Always on top")
        top.setChecked(window.always_on_top)
        layout.addWidget(top)
        privacy = QCheckBox("Start Atlas in Sleep Mode")
        privacy.setChecked(window.prefs.value("privacy", False, type=bool))
        layout.addWidget(privacy)
        layout.addStretch()
        layout.addWidget(QLabel("Atlas 0.8.1 beta 1  ·  Unofficial client"))
        save = QPushButton("Save Settings")
        layout.addWidget(save)

        def commit():
            window.prefs.setValue("privacy", privacy.isChecked())
            window.set_always_on_top(top.isChecked())

        self.accepted.connect(commit)
        save.clicked.connect(self.accept)

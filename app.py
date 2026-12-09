import sys
import time
import cv2
import numpy as np
import mss
import pygetwindow as gw

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QSlider, QSpinBox, QMessageBox
)


class JbkVision(QWidget):
    """Visual assistant: detects configurable colored markers in the game window.
    It does not send game inputs, read game memory, inject code, or bypass anti-cheat.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JBK AUTO BOT — Vision")
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.resize(520, 440)
        self.running = False
        self.sct = mss.mss()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.process_frame)

        self.status = QLabel("Статус: ожидание")
        self.status.setWordWrap(True)
        self.preview = QLabel("Запусти поиск окна игры")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumSize(480, 270)
        self.preview.setStyleSheet("background:#151923;color:#d8deea;border-radius:8px;")

        self.h_min = self.spin(0, 179, 20)
        self.h_max = self.spin(0, 179, 40)
        self.s_min = self.spin(0, 255, 100)
        self.v_min = self.spin(0, 255, 100)

        controls = QHBoxLayout()
        self.start_btn = QPushButton("Старт")
        self.stop_btn = QPushButton("Стоп")
        self.stop_btn.setEnabled(False)
        self.start_btn.clicked.connect(self.start)
        self.stop_btn.clicked.connect(self.stop)
        controls.addWidget(self.start_btn)
        controls.addWidget(self.stop_btn)

        color_row = QHBoxLayout()
        for label, widget in [
            ("H min", self.h_min), ("H max", self.h_max),
            ("S min", self.s_min), ("V min", self.v_min)
        ]:
            color_row.addWidget(QLabel(label))
            color_row.addWidget(widget)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Поиск цветных меток в окне MTA: Province"))
        layout.addWidget(self.preview)
        layout.addLayout(color_row)
        layout.addLayout(controls)
        layout.addWidget(self.status)
        layout.addWidget(QLabel(
            "Подсказка: настрой HSV под цвет метки. Это визуальный помощник; "
            "персонажем он не управляет."
        ))

    def spin(self, low, high, value):
        box = QSpinBox()
        box.setRange(low, high)
        box.setValue(value)
        return box

    def find_game_window(self):
        candidates = []
        for title in gw.getAllTitles():
            if title and ("province" in title.lower() or "mta" in title.lower()
                          or "gta" in title.lower()):
                candidates.extend(gw.getWindowsWithTitle(title))
        visible = [w for w in candidates if w.width > 200 and w.height > 150]
        return visible[0] if visible else None

    def start(self):
        self.game = self.find_game_window()
        if not self.game:
            QMessageBox.information(
                self, "Окно игры не найдено",
                "Открой MTA: Province в оконном режиме, затем нажми «Старт»."
            )
            return
        self.running = True
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.timer.start(100)
        self.status.setText(f"Статус: анализ окна «{self.game.title}»")

    def stop(self):
        self.running = False
        self.timer.stop()
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.status.setText("Статус: остановлено")

    def process_frame(self):
        if not self.running:
            return
        try:
            self.game = self.find_game_window()
            if not self.game:
                self.stop()
                self.status.setText("Окно игры закрыто или не найдено. Анализ остановлен.")
                return

            left, top = max(0, self.game.left), max(0, self.game.top)
            width, height = self.game.width, self.game.height
            shot = np.array(self.sct.grab({
                "left": left, "top": top, "width": width, "height": height
            }))
            frame = cv2.cvtColor(shot, cv2.COLOR_BGRA2BGR)
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            lower = np.array([self.h_min.value(), self.s_min.value(), self.v_min.value()])
            upper = np.array([self.h_max.value(), 255, 255])
            mask = cv2.inRange(hsv, lower, upper)
            mask = cv2.medianBlur(mask, 5)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            found = 0
            for contour in contours:
                area = cv2.contourArea(contour)
                if area < 35:
                    continue
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(frame, (x, y), (x+w, y+h), (60, 220, 130), 2)
                found += 1

            cv2.putText(frame, f"Color candidates: {found}", (12, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (60, 220, 130), 2)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb.shape
            qimg = QImage(rgb.data, w, h, ch*w, QImage.Format_RGB888).copy()
            pix = QPixmap.fromImage(qimg).scaled(
                self.preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            self.preview.setPixmap(pix)
            self.status.setText(
                f"Окно: {self.game.title} | Цветовых кандидатов: {found} | "
                f"Обновлено: {time.strftime('%H:%M:%S')}"
            )
        except Exception as exc:
            self.stop()
            self.status.setText(f"Остановлено из-за ошибки захвата: {exc}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = JbkVision()
    window.show()
    sys.exit(app.exec())

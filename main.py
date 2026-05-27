# main.py
"""
Ventana de prueba para FishingCompassWidget.
Universidad de Narino ·  Programacion III · Unidad 8
"""

import sys
from PySide6.QtWidgets import (
 QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
 QLabel, QPushButton,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from fishing_compass_widget import FishingCompassWidget
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Brujula de Pesca — Costa Pacifica")
        self.resize(480, 540)
        central = QWidget()
        root = QVBoxLayout(central)
        # Widget personaliz

        self.compass = FishingCompassWidget()
        root.addWidget(self.compass, stretch=1)

        # Etiqueta que muestra el ultimo rumbo seleccionado
        self.status = QLabel("Clica en la brujula para fijar un rumbo.")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setFont(QFont("Arial", 12))
        root.addWidget(self.status)

        # Botones de rumbos predefinidos (caladeros conocidos)
        buttons = QHBoxLayout()
        for nombre, deg in [("Norte (0°)", 0), ("Este (90°)", 90),
            ("Sur (180°)", 180), ("Oeste (270°)", 270)]:
            btn = QPushButton(nombre)
            btn.clicked.connect(lambda _, d=deg: self.compass.setBearing(d))
            buttons.addWidget(btn)
        root.addLayout(buttons)

        self.setCentralWidget(central)
        # Conectar la senal del widget para actualizar el estado
        self.compass.bearingChanged.connect(self._on_bearing_changed)

    def _on_bearing_changed(self, degrees: int):
        cardinal = self._bearing_to_cardinal(degrees)
        self.status.setText(
        f"Rumbo fijado: {degrees:03d}° ({cardinal})"
        )

    @staticmethod
    def _bearing_to_cardinal(deg: int) -> str:
        """Mapea un rumbo numerico a un nombre aproximado."""
        cardinals = ["N", "NE", "E", "SE", "S", "SO", "O", "NO"]
        index = round(deg / 45) % 8
        return cardinals[index]
    
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

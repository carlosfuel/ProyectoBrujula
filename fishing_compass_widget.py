""" 
FishingCompassWidget — Brujula clicable para faenas de pesca. 
Universidad de Narino · Programacion III · Unidad 8 
""" 
import math 

from PySide6.QtWidgets import QWidget 
from PySide6.QtGui import ( 
    QPainter, QPen, QBrush, QColor, QFont, QPolygonF, ) 
from PySide6.QtCore import Qt, QPointF, QRect, QSize, Signal 

class FishingCompassWidget(QWidget):
    """Brujula interactiva: el usuario clica y la aguja apunta hacia el clic.     Senales:
    bearingChanged(int) : nuevo rumbo (0..359, 0 = Norte)
    """
    bearingChanged = Signal(int)
    # Cardinales que se dibujan: (letra, angulo_visual_en_grados)
    # angulo_visual: convencion de Qt -> 0 = Este, crece a contra-reloj
    _CARDINAL_POINTS = [
    ("N", -90),
    ("E", 0),
    ("S", 90),
    ("O", 180),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._bearing = 0 # 0..359, N = 0, sentido horario
        self._color_ring = QColor("#0D47A1")
        self._color_needle = QColor("#FF7043")
        self._color_north = QColor("#FF7043")
        self.setMinimumSize(220, 220)
        # Cursor de mano para indicar que es clicable
        self.setCursor(Qt.CursorShape.PointingHandCursor)    

# --- API publica ---

    def setBearing(self, degrees: int):
        """Cambia el rumbo mostrado y emite la senal."""
        normalized = int(degrees) % 360
        if normalized == self._bearing:
            return
        self._bearing = normalized
        self.bearingChanged.emit(self._bearing)
        self.update()

    def bearing(self) -> int:
        return self._bearing

    def minimumSizeHint(self) -> QSize:
        return QSize(220, 220)
    
    def sizeHint(self) -> QSize:
        return QSize(320)
    
# --- Interaccion ---
    def mousePressEvent(self, event):
        """Convierte el punto clicado en un rumbo y actualiza el widget."""
        if event.button() != Qt.MouseButton.LeftButton:
            return
        pos = event.position()
        cx, cy = self.width() / 2, self.height() / 2
        bearing = self._point_to_bearing(pos.x(), pos.y(), cx, cy)
        self.setBearing(bearing)

    @staticmethod
    def _point_to_bearing(px: float, py: float, cx: float, cy: float) -> int:
        """Calcula el rumbo (0..359, N=0) desde el centro hasta el punto."""
        dx = px - cx
        dy = py - cy
        # Caso borde: clic exactamente en el centro
        if abs(dx) < 1 and abs(dy) < 1:
            return 0
        deg = math.degrees(math.atan2(dy, dx)) # [-180, +180], 0 = Este
        bearing = (deg + 90) % 360 # 0 = Norte, 90 = Este
        return int(round(bearing))

    # --- Pintura ---
    def paintEvent(self, event):
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            side = min(self.width(), self.height())
            cx, cy = self.width() // 2, self.height() // 2
            radius = side // 2 - 28
            self._draw_ring(painter, cx, cy, radius)
            self._draw_tick_marks(painter, cx, cy, radius)
            self._draw_cardinals(painter, cx, cy, radius)
            self._draw_needle(painter, cx, cy, radius)
            self._draw_pivot(painter, cx, cy)
            self._draw_reading(painter, cx, cy, radius)

    def _draw_ring(self, painter, cx, cy, r):
        painter.setPen(QPen(self._color_ring, 3))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(cx - r, cy - r, 2 * r, 2 * r)

    def _draw_tick_marks(self, painter, cx, cy, r):
        """Marcas cada 30 grados alrededor del circulo."""
        painter.setPen(QPen(QColor("#90A4AE"), 2))
        for deg in range(0, 360, 30):
            # angulo visual: -90 porque norte arriba
            a = math.radians(deg - 90)
            x1 = cx + (r - 6) * math.cos(a)
            y1 = cy + (r - 6) * math.sin(a)
            x2 = cx + r * math.cos(a)
            y2 = cy + r * math.sin(a)
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))
            

    def _draw_cardinals(self, painter, cx, cy, r):
        painter.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        for letra, ang_visual in self._CARDINAL_POINTS:
            a = math.radians(ang_visual)
            mx = cx + (r - 18) * math.cos(a)
            my = cy + (r - 18) * math.sin(a)
            color = self._color_north if letra == "N" else QColor("#37474F")
            painter.setPen(QPen(color))
            # Centramos el texto en (mx, my)
            painter.drawText(QRect(int(mx) - 15, int(my) - 12, 30, 24),
            Qt.AlignmentFlag.AlignCenter, letra)

    def _draw_needle(self, painter, cx, cy, r):
        """Dibuja la aguja como un poligono triangular orientado segun el rumbo."""
        # El rumbo va en sentido horario desde N. En coords visuales de Qt:
        ang = math.radians(self._bearing - 90)
        # Punta de la aguja
        tip = QPointF(cx + (r - 18) * math.cos(ang),
        cy + (r - 18) * math.sin(ang))
        # Dos puntos a los lados del centro (formando un rombo delgado)
        perp = ang + math.pi / 2
        side_len = 10
        left = QPointF(cx + side_len * math.cos(perp),
        cy + side_len * math.sin(perp))
        right = QPointF(cx - side_len * math.cos(perp),
        cy - side_len * math.sin(perp))
        # Cola corta opuesta a la punta
        tail = QPointF(cx - 20 * math.cos(ang), cy - 20 * math.sin(ang))

        needle = QPolygonF([tip, left, tail, right])
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(self._color_needle))
        painter.drawPolygon(needle)

    def _draw_pivot(self, painter, cx, cy):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor("#37474F")))
        painter.drawEllipse(cx - 6, cy - 6, 12, 12)

    def _draw_reading(self, painter, cx, cy, r):
        painter.setPen(QPen(QColor("#0D47A1")))
        painter.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        text = f"Rumbo: {self._bearing:03d}°"
        painter.drawText(QRect(cx - 80, cy + r + 24, 160, 22),  Qt.AlignmentFlag.AlignCenter, text)
import math

from PyQt5.QtWidgets import QGraphicsItem
from PyQt5.QtCore import QPointF, QLineF, QRectF, Qt
from PyQt5.QtGui import QPen, QPolygonF, QFont


class Edge(QGraphicsItem):
    """Графічний елемент ребра (зі стрілкою та вагою)."""

    def __init__(self, source, dest, weight: float, directed: bool = True):
        super().__init__()
        self.source = source
        self.dest = dest
        self.weight = weight
        self.directed = directed

        self.source.add_edge(self)
        self.dest.add_edge(self)

        self.setZValue(0)  # Ребра під вузлами

        self.arrow_size = 15
        self.node_radius = 20  # Радіус вузла, щоб стрілочка не ховалася під ним

        # Підсвітка шляху
        self._highlighted = False
        self._color = Qt.black

    # ---- Підсвітка ----

    @property
    def highlighted(self) -> bool:
        return self._highlighted

    def set_highlighted(self, highlighted: bool):
        """Встановлює підсвітку ребра (червоний — підсвічене, чорний — звичайне)."""
        self._highlighted = highlighted
        self._color = Qt.red if highlighted else Qt.black
        self.update()

    # ---- QGraphicsItem ----

    def adjust(self):
        """Оновлення геометрії ребра, якщо вузли посунулися."""
        self.prepareGeometryChange()

    def boundingRect(self) -> QRectF:
        if not self.source or not self.dest:
            return QRectF()
        return (QRectF(self.source.scenePos(), self.dest.scenePos())
                .normalized()
                .adjusted(-20, -20, 20, 20))

    def paint(self, painter, option, widget):
        if not self.source or not self.dest:
            return

        line = QLineF(self.source.scenePos(), self.dest.scenePos())
        if line.length() == 0.0:
            return

        pen_width = 4 if self._highlighted else 2
        painter.setPen(QPen(self._color, pen_width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.drawLine(line)

        # Малюємо стрілочку тільки для орієнтованих ребер
        if self.directed:
            angle = math.atan2(-line.dy(), line.dx())

            # Точка призначення з урахуванням радіуса вузла
            dest_point = QPointF(
                self.dest.scenePos().x() - self.node_radius * math.cos(angle),
                self.dest.scenePos().y() + self.node_radius * math.sin(angle),
            )

            # Координати кутів стрілочки
            arrow_p1 = dest_point + QPointF(
                math.sin(angle - math.pi / 3) * self.arrow_size,
                math.cos(angle - math.pi / 3) * self.arrow_size,
            )
            arrow_p2 = dest_point + QPointF(
                math.sin(angle - math.pi + math.pi / 3) * self.arrow_size,
                math.cos(angle - math.pi + math.pi / 3) * self.arrow_size,
            )

            arrow_head = QPolygonF([dest_point, arrow_p1, arrow_p2])
            painter.setBrush(self._color)
            painter.drawPolygon(arrow_head)

        # Малюємо вагу по центру лінії
        mid_point = line.center()
        painter.setFont(QFont("Arial", 12, QFont.Bold))
        weight_color = Qt.red if self._highlighted else Qt.blue
        painter.setPen(weight_color)
        painter.drawText(mid_point + QPointF(5, -5), str(self.weight))

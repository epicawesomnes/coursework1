import math

from PyQt5.QtWidgets import QGraphicsItem
from PyQt5.QtCore import QPointF, QLineF, QRectF, Qt
from PyQt5.QtGui import QPen, QPolygonF, QFont, QPainterPath

class Edge(QGraphicsItem):
    
    def __init__(self, source, dest, weight: float, directed: bool = True):
        super().__init__()
        self.source = source
        self.dest = dest
        self.weight = weight
        self.directed = directed

        self.source.add_edge(self)
        self.dest.add_edge(self)

        self.setZValue(0)                     

        self.arrow_size = 15
        self.node_radius = 20                                                   

        self._highlighted = False
        self._color = Qt.black

        self._src_pos = source.scenePos() if source else QPointF()
        self._dst_pos = dest.scenePos() if dest else QPointF()

    @property
    def highlighted(self) -> bool:
        return self._highlighted

    def set_highlighted(self, highlighted: bool):
        
        self._highlighted = highlighted
        self._color = Qt.red if highlighted else Qt.black
        self.update()

    def _has_reverse_edge(self) -> bool:
        
        for edge in self.dest.edges:
            if edge is not self and edge.source is self.dest and edge.dest is self.source:
                return True
        return False

    def _compute_curve_offset(self, line: QLineF) -> QPointF:
        
        curve_factor = 0.2                                                  
        offset_distance = line.length() * curve_factor

        dx = line.dx()
        dy = line.dy()
        length = line.length()
                                                                                          
        nx = -dy / length
        ny = dx / length

        return QPointF(nx * offset_distance, ny * offset_distance)

    def _get_bezier_point(self, p0: QPointF, p1: QPointF, p2: QPointF, t: float) -> QPointF:
        
        x = (1 - t) ** 2 * p0.x() + 2 * (1 - t) * t * p1.x() + t ** 2 * p2.x()
        y = (1 - t) ** 2 * p0.y() + 2 * (1 - t) * t * p1.y() + t ** 2 * p2.y()
        return QPointF(x, y)

    def _get_bezier_tangent(self, p0: QPointF, p1: QPointF, p2: QPointF, t: float) -> QPointF:
        
        tx = 2 * (1 - t) * (p1.x() - p0.x()) + 2 * t * (p2.x() - p1.x())
        ty = 2 * (1 - t) * (p1.y() - p0.y()) + 2 * t * (p2.y() - p1.y())
        return QPointF(tx, ty)

    def _compute_bounding_rect(self, src: QPointF, dst: QPointF) -> QRectF:
        
        line = QLineF(src, dst)
        if line.length() == 0.0:
            return QRectF()

        rect = QRectF(src, dst).normalized()

        if self._has_reverse_edge():
            offset = self._compute_curve_offset(line)
            control_point = line.center() + offset
            rect = rect.united(QRectF(control_point, control_point).normalized())

            mid_curve = self._get_bezier_point(src, control_point, dst, 0.5)
            text_offset = offset * 0.2
            text_pos = mid_curve + text_offset
            rect = rect.united(QRectF(text_pos, text_pos).normalized())

        extra = 50
        return rect.adjusted(-extra, -extra, extra, extra)

    def adjust(self):
        
        self.prepareGeometryChange()
                                           
        self._src_pos = self.source.scenePos()
        self._dst_pos = self.dest.scenePos()

    def boundingRect(self) -> QRectF:
        if not self.source or not self.dest:
            return QRectF()
        return self._compute_bounding_rect(self._src_pos, self._dst_pos)

    def paint(self, painter, option, widget):
        if not self.source or not self.dest:
            return

        src_pos = self._src_pos
        dst_pos = self._dst_pos
        line = QLineF(src_pos, dst_pos)
        if line.length() == 0.0:
            return

        pen_width = 4 if self._highlighted else 2
        painter.setPen(QPen(self._color, pen_width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))

        is_curved = self._has_reverse_edge()

        if is_curved:
                                         
            offset = self._compute_curve_offset(line)
            control_point = line.center() + offset

            path = QPainterPath()
            path.moveTo(src_pos)
            path.quadTo(control_point, dst_pos)
            painter.drawPath(path)

            if self.directed:
                t_arrow = 0.92
                tangent = self._get_bezier_tangent(src_pos, control_point, dst_pos, t_arrow)
                angle = math.atan2(-tangent.y(), tangent.x())

                dest_point = QPointF(
                    dst_pos.x() - self.node_radius * math.cos(angle),
                    dst_pos.y() + self.node_radius * math.sin(angle),
                )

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

            mid_curve = self._get_bezier_point(src_pos, control_point, dst_pos, 0.5)
            text_offset = self._compute_curve_offset(line) * 0.2
            text_pos = mid_curve + text_offset

        else:
                                         
            painter.drawLine(line)

            if self.directed:
                angle = math.atan2(-line.dy(), line.dx())

                dest_point = QPointF(
                    dst_pos.x() - self.node_radius * math.cos(angle),
                    dst_pos.y() + self.node_radius * math.sin(angle),
                )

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

            text_pos = line.center() + QPointF(5, -5)

        painter.setFont(QFont("Arial", 12, QFont.Bold))
        weight_color = Qt.red if self._highlighted else Qt.blue
        painter.setPen(weight_color)
        weight_text = str(int(self.weight)) if self.weight.is_integer() else str(self.weight)
        painter.drawText(text_pos, weight_text)

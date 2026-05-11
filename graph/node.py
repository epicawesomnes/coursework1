from PyQt5.QtWidgets import QGraphicsItem
from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QBrush, QColor, QPen, QFont

class Node(QGraphicsItem):
    
    def __init__(self, node_id: int):
        super().__init__()
        self.node_id = node_id
        self.edges: list = []
        self.radius = 20

        self.setFlag(QGraphicsItem.ItemIsMovable)
        self.setFlag(QGraphicsItem.ItemSendsGeometryChanges)
        self.setZValue(1)                     

    def add_edge(self, edge):
        
        self.edges.append(edge)

    def boundingRect(self) -> QRectF:
        return QRectF(-self.radius, -self.radius, self.radius * 2, self.radius * 2)

    def paint(self, painter, option, widget):
        painter.setBrush(QBrush(QColor("lightgreen")))
        painter.setPen(QPen(Qt.black, 2))
        painter.drawEllipse(-self.radius, -self.radius, self.radius * 2, self.radius * 2)

        painter.setPen(Qt.black)
        painter.setFont(QFont("Arial", 12, QFont.Bold))
                                     
        painter.drawText(-7, 5, str(self.node_id))

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemPositionHasChanged:
            for edge in self.edges:
                edge.adjust()
        return super().itemChange(change, value)

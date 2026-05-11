from abc import ABCMeta, abstractmethod

from PyQt5.QtWidgets import QWidget

from algorithms.base import Algorithm

class _ABCQWidgetMeta(ABCMeta, type(QWidget)):
    
    pass

class BaseMode(QWidget, metaclass=_ABCQWidgetMeta):
    
    def __init__(self, parent=None):
        super().__init__(parent)

    @abstractmethod
    def get_input_matrix(self) -> list[list[float]] | None:
        
        pass

    @abstractmethod
    def display_result(
        self,
        dist: list[list[float]],
        next_node: list[list[int | None]],
        algorithm: Algorithm,
    ):
        
        pass

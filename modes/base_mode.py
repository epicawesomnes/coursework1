from abc import ABCMeta, abstractmethod

from PyQt5.QtWidgets import QWidget

from algorithms.base import Algorithm


class _ABCQWidgetMeta(ABCMeta, type(QWidget)):
    """Об'єднаний метаклас для ABC та QWidget."""
    pass


class BaseMode(QWidget, metaclass=_ABCQWidgetMeta):
    """
    Абстрактний клас режиму роботи програми.

    Кожен режим відповідає за:
      - отримання вхідних даних (матриця суміжності);
      - відображення результату після виконання алгоритму.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

    @abstractmethod
    def get_input_matrix(self) -> list[list[float]] | None:
        """
        Повертає матрицю суміжності з поточного вводу.
        Повертає None у разі помилки або відсутності даних.
        """
        pass

    @abstractmethod
    def display_result(
        self,
        dist: list[list[float]],
        next_node: list[list[int | None]],
        algorithm: Algorithm,
    ):
        """
        Відображає результат обчислення алгоритму.

        Аргументи:
            dist:      матриця найкоротших відстаней.
            next_node: матриця наступних вузлів для відновлення шляху.
            algorithm: об'єкт алгоритму (для reconstruct_path).
        """
        pass

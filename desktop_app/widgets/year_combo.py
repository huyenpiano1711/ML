"""
year_combo.py - Year picker of Screen 2: a drop-down list of years (newest first) that the user scrolls
through, with the chosen year highlighted.

It keeps the API of the QSpinBox it replaced (value, setValue, setRange, minimum, maximum, valueChanged),
so VehicleController and the tests use it the same way. Promoted from QComboBox in AutoWiseMainWindow.ui.
"""
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QComboBox

VISIBLE_YEARS = 10


class YearComboBox(QComboBox):
    valueChanged = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.low, self.high = 1990, 2022
        self.setMaxVisibleItems(VISIBLE_YEARS)
        self.currentIndexChanged.connect(self.emitValue)
        self.fillYears()

    def fillYears(self, keep=None):
        """List high..low; keep the current year when it is still in range, else the nearest end."""
        self.blockSignals(True)
        self.clear()
        for year in range(self.high, self.low - 1, -1):
            self.addItem(str(year), year)
        self.blockSignals(False)
        self.setValue(self.high if keep is None else keep)

    def emitValue(self, index):
        if index >= 0:
            self.valueChanged.emit(self.value())

    # --- QSpinBox-like API ---------------------------------------------------------
    def value(self):
        return self.currentData() if self.currentIndex() >= 0 else self.high

    def setValue(self, year):
        year = min(max(int(year), self.low), self.high)       # out of range -> nearest end, like QSpinBox
        self.setCurrentIndex(self.findData(year))

    def minimum(self):
        return self.low

    def maximum(self):
        return self.high

    def setMinimum(self, low):
        self.setRange(low, max(low, self.high))

    def setMaximum(self, high):
        self.setRange(min(self.low, high), high)

    def setRange(self, low, high):
        if (low, high) == (self.low, self.high):
            return
        current = self.value() if self.count() else None
        self.low, self.high = int(low), int(high)
        self.fillYears(keep=current)

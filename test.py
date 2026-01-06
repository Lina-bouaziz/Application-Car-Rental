#!/usr/bin/env python3
from PyQt6.QtWidgets import QApplication, QLabel, QMainWindow
from PyQt6.QtSvg import QSvgWidget
import sys

app = QApplication(sys.argv)
window = QMainWindow()

# Try loading the SVG
try:
    svg = QSvgWidget("porsche-svgrepo-com.svg")
    svg.setFixedSize(100, 100)
    window.setCentralWidget(svg)
    window.show()
    print("✅ SVG loaded successfully!")
except Exception as e:
    print(f"❌ Error: {e}")
    label = QLabel("SVG Failed to load")
    window.setCentralWidget(label)
    window.show()

sys.exit(app.exec())

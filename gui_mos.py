#!/usr/bin/env python3
"""
MOS Phase-1 Cyber Interface
Cyberpunk-style GUI for the MOS Phase-1 Simulator.
Imports and calls the existing MOS core — zero core logic changes.

Requirements:
    pip install PyQt5
Run:
    python gui_mos.py
"""

import sys
import io
import contextlib
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QPushButton, QLabel, QCheckBox, QSplitter, QFrame, QSlider
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor, QTextCharFormat, QTextCursor

# ---------------------------------------------------------------------------
# Import MOS core — no modifications
# ---------------------------------------------------------------------------
sys.path.insert(0, '.')
import mos_phase1 as mos_core

# ---------------------------------------------------------------------------
# Sample job deck
# ---------------------------------------------------------------------------

SAMPLE_JOB = """\
# MOS Phase-1 Sample Job Deck
# Each instruction card must be exactly 4 characters.

$AMJ J001 20 10
GD10
PD10
H   
$DTA
HELLO FROM MOS CYBER INTERFACE!!!!!!!
$END

$AMJ J002 20 10
GD20
GD30
PD20
PD30
H   
$DTA
FIRST JOB  - CYBERPUNK MOS SIMULATOR!!
SECOND LINE - NEON LIGHTS AND DARK CODE
$END
"""

# ---------------------------------------------------------------------------
# Stylesheet
# ---------------------------------------------------------------------------

QSS = """
QMainWindow, QWidget#root {
    background-color: #0a0a0f;
}

QWidget {
    background-color: #0a0a0f;
    color: #e0e0e0;
    font-family: 'Segoe UI', Arial, sans-serif;
}

/* ── Header ── */
QLabel#header {
    color: #00f5ff;
    font-size: 22px;
    font-weight: bold;
    letter-spacing: 3px;
    padding: 14px 24px;
    border-bottom: 1px solid #00f5ff33;
    background-color: #0d0d18;
}

QLabel#subtitle {
    color: #7c3aed;
    font-size: 11px;
    letter-spacing: 2px;
    padding: 0px 24px 10px 24px;
    background-color: #0d0d18;
}

/* ── Panel labels ── */
QLabel#panel_label {
    color: #00f5ff;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 2px;
    padding: 6px 4px 4px 4px;
}

/* ── Input editor ── */
QTextEdit#input_editor {
    background-color: #0f1117;
    color: #c9d1d9;
    border: 1px solid #7c3aed55;
    border-radius: 6px;
    padding: 10px;
    selection-background-color: #7c3aed55;
}
QTextEdit#input_editor:focus {
    border: 1px solid #7c3aed;
}

/* ── Output console ── */
QTextEdit#output_console {
    background-color: #050508;
    color: #00f5ff;
    border: 1px solid #00f5ff33;
    border-radius: 6px;
    padding: 10px;
    selection-background-color: #00f5ff22;
}
QTextEdit#output_console:focus {
    border: 1px solid #00f5ff;
}

/* ── Buttons ── */
QPushButton {
    border-radius: 5px;
    padding: 9px 22px;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 1px;
    border: none;
}

QPushButton#btn_run {
    background-color: #00f5ff22;
    color: #00f5ff;
    border: 1px solid #00f5ff;
}
QPushButton#btn_run:hover {
    background-color: #00f5ff44;
}
QPushButton#btn_run:pressed {
    background-color: #00f5ff66;
}

QPushButton#btn_clear {
    background-color: #7c3aed22;
    color: #a78bfa;
    border: 1px solid #7c3aed;
}
QPushButton#btn_clear:hover {
    background-color: #7c3aed44;
}
QPushButton#btn_clear:pressed {
    background-color: #7c3aed66;
}

QPushButton#btn_sample {
    background-color: #1a1a2e;
    color: #94a3b8;
    border: 1px solid #334155;
}
QPushButton#btn_sample:hover {
    background-color: #1e293b;
    color: #e2e8f0;
    border: 1px solid #7c3aed;
}

/* ── Trace checkbox ── */
QCheckBox#trace_toggle {
    color: #94a3b8;
    font-size: 12px;
    spacing: 8px;
}
QCheckBox#trace_toggle:hover {
    color: #00f5ff;
}
QCheckBox#trace_toggle::indicator {
    width: 16px;
    height: 16px;
    border-radius: 3px;
    border: 1px solid #334155;
    background-color: #0f1117;
}
QCheckBox#trace_toggle::indicator:checked {
    background-color: #00f5ff33;
    border: 1px solid #00f5ff;
}

/* ── Status label ── */
QLabel#status_label {
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 2px;
    padding: 4px 12px;
    border-radius: 4px;
}
QLabel#status_ready {
    color: #94a3b8;
    background-color: #1e293b;
    border: 1px solid #334155;
}
QLabel#status_running {
    color: #fbbf24;
    background-color: #1c1400;
    border: 1px solid #fbbf24;
}
QLabel#status_done {
    color: #00f5ff;
    background-color: #001a1a;
    border: 1px solid #00f5ff;
}
QLabel#status_error {
    color: #f87171;
    background-color: #1a0000;
    border: 1px solid #f87171;
}

/* ── Divider ── */
QFrame#divider {
    color: #1e293b;
    background-color: #1e293b;
    max-height: 1px;
}

/* ── Splitter handle ── */
QSplitter::handle {
    background-color: #1e293b;
    width: 2px;
}

/* ── Zoom slider ── */
QSlider#zoom_slider::groove:horizontal {
    height: 4px;
    background: #1e293b;
    border-radius: 2px;
}
QSlider#zoom_slider::handle:horizontal {
    background: #00f5ff;
    border: none;
    width: 12px;
    height: 12px;
    margin: -4px 0;
    border-radius: 6px;
}
QSlider#zoom_slider::sub-page:horizontal {
    background: #00f5ff55;
    border-radius: 2px;
}
QLabel#zoom_label {
    color: #94a3b8;
    font-size: 11px;
    letter-spacing: 1px;
    min-width: 38px;
}
"""

# ---------------------------------------------------------------------------
# Typing animation helper
# ---------------------------------------------------------------------------

class TypingAnimator:
    """
    Appends output lines to a QTextEdit one at a time with a short delay,
    giving a terminal typing effect.
    """

    def __init__(self, console: QTextEdit, interval_ms: int = 18):
        self._console  = console
        self._queue    = []
        self._timer    = QTimer()
        self._timer.setInterval(interval_ms)
        self._timer.timeout.connect(self._tick)
        self._on_done  = None

    def start(self, lines: list, on_done=None):
        self._queue   = list(lines)
        self._on_done = on_done
        self._timer.start()

    def _tick(self):
        if not self._queue:
            self._timer.stop()
            if self._on_done:
                self._on_done()
            return

        line = self._queue.pop(0)
        self._append_line(line)

    def _append_line(self, line: str):
        console = self._console
        cursor  = console.textCursor()
        cursor.movePosition(QTextCursor.End)

        # Colour coding
        fmt = QTextCharFormat()
        stripped = line.strip()

        if stripped.startswith('-----'):
            fmt.setForeground(QColor('#7c3aed'))
        elif stripped.startswith('TRACE'):
            fmt.setForeground(QColor('#64748b'))
        elif stripped.startswith('[ERROR]'):
            fmt.setForeground(QColor('#f87171'))
        elif stripped.startswith('Status'):
            if 'Normal' in stripped:
                fmt.setForeground(QColor('#34d399'))
            else:
                fmt.setForeground(QColor('#f87171'))
        elif stripped.startswith('TTC') or stripped.startswith('LLC'):
            fmt.setForeground(QColor('#a78bfa'))
        elif stripped.startswith('[') and ']' in stripped:
            fmt.setForeground(QColor('#475569'))   # memory dump
        elif stripped.startswith('Memory'):
            fmt.setForeground(QColor('#7c3aed'))
        elif stripped.startswith('(no memory'):
            fmt.setForeground(QColor('#475569'))
        else:
            fmt.setForeground(QColor('#00f5ff'))   # default neon blue

        cursor.insertText(line + '\n', fmt)
        console.setTextCursor(cursor)
        console.ensureCursorVisible()


# ---------------------------------------------------------------------------
# Main window
# ---------------------------------------------------------------------------

class MOSCyberGUI(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("MOS Phase-1 Cyber Interface")
        self.setMinimumSize(1100, 700)
        self.resize(1280, 780)

        self._animator = None
        self._build_ui()
        self._apply_styles()

    # -----------------------------------------------------------------------
    # UI construction
    # -----------------------------------------------------------------------

    def _build_ui(self):
        root = QWidget()
        root.setObjectName('root')
        self.setCentralWidget(root)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ── Header ──────────────────────────────────────────────────────────
        header_widget = QWidget()
        header_widget.setStyleSheet("background-color: #0d0d18;")
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(0)

        title = QLabel("◈  MOS PHASE-1  CYBER INTERFACE  ◈")
        title.setObjectName('header')
        title.setAlignment(Qt.AlignCenter)

        subtitle = QLabel("MULTIPROGRAMMING OPERATING SYSTEM  ·  BATCH PROCESSOR  ·  PHASE 1")
        subtitle.setObjectName('subtitle')
        subtitle.setAlignment(Qt.AlignCenter)

        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        root_layout.addWidget(header_widget)

        # ── Main split area ─────────────────────────────────────────────────
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(16, 12, 16, 8)
        body_layout.setSpacing(12)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(2)

        # Left panel — input
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(4)

        lbl_in = QLabel("◤  JOB DECK INPUT")
        lbl_in.setObjectName('panel_label')

        self.input_editor = QTextEdit()
        self.input_editor.setObjectName('input_editor')
        self.input_editor.setPlaceholderText(
            "# Enter MOS job deck here\n"
            "#\n"
            "# Format:\n"
            "#   $AMJ <job_id> <time_limit> <line_limit>\n"
        )
"""
main_gui.py - Professional PyQt5 GUI for Student Management System
Run: python main_gui.py
Requires: pip install PyQt5
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from database import DatabaseManager
from student import Student

# ── Color Palette ─────────────────────────────────────────────────────────────
BG      = "#0d0d1a"
SIDEBAR = "#12121f"
CARD    = "#1a1a2e"
CARD2   = "#16213e"
ACCENT  = "#4361ee"
ACCHOV  = "#3451d1"
SUCCESS = "#06d6a0"
DANGER  = "#ef233c"
WARNING = "#ffd60a"
TEXT    = "#e2e8f0"
SUB     = "#94a3b8"
BORDER  = "#2a2a40"
HOVER   = "#1e1e35"
INPUTBG = "#1c1c2e"

QSS = f"""
* {{ font-family: 'Segoe UI', sans-serif; }}
QMainWindow, QDialog {{ background: {BG}; }}
QWidget {{ background: {BG}; color: {TEXT}; font-size: 13px; }}

#sidebar {{ background: {SIDEBAR}; border-right: 1px solid {BORDER}; }}
#logo    {{ font-size: 17px; font-weight: 700; color: {TEXT};
            padding: 22px 20px 8px 20px; background: {SIDEBAR}; }}
#logoSub {{ font-size: 11px; color: {SUB}; background: {SIDEBAR};
            padding: 0 20px 20px 20px; }}

QPushButton#nav {{
    background: transparent; color: {SUB};
    text-align: left; padding: 11px 18px;
    border: none; border-radius: 8px;
    font-size: 13px; margin: 1px 8px;
}}
QPushButton#nav:hover   {{ background: {HOVER};  color: {TEXT}; }}
QPushButton#nav:checked {{ background: {ACCENT}; color: #fff; font-weight: 600; }}

#statCard {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 14px; }}
#statVal  {{ font-size: 30px; font-weight: 700; color: #fff; background: transparent; }}
#statLbl  {{ font-size: 12px; color: {SUB}; background: transparent; }}

#pageTitle  {{ font-size: 22px; font-weight: 700; color: {TEXT}; background: transparent; }}
#sectionHdr {{ font-size: 15px; font-weight: 600; color: {TEXT}; background: transparent; }}

QTableWidget {{
    background: {CARD}; border: 1px solid {BORDER};
    border-radius: 10px; color: {TEXT};
    gridline-color: transparent; outline: 0;
    selection-background-color: {ACCENT};
}}
QTableWidget::item          {{ padding: 10px 14px; border: none; }}
QTableWidget::item:selected {{ background: {ACCENT}; color: #fff; }}
QTableWidget::item:hover    {{ background: {HOVER}; }}
QHeaderView                 {{ background: {CARD2}; }}
QHeaderView::section {{
    background: {CARD2}; color: {SUB};
    padding: 12px 14px; border: none;
    border-bottom: 1px solid {BORDER};
    font-size: 11px; font-weight: 600;
}}
QScrollBar:vertical             {{ background: {BG}; width: 5px; border-radius: 3px; }}
QScrollBar::handle:vertical     {{ background: {BORDER}; border-radius: 3px; }}
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical   {{ height: 0; }}

#search {{
    background: {INPUTBG}; border: 1px solid {BORDER};
    border-radius: 8px; padding: 9px 16px;
    color: {TEXT}; font-size: 13px; min-width: 250px;
}}
#search:focus {{ border-color: {ACCENT}; }}

QPushButton#primary {{
    background: {ACCENT}; color: #fff; border: none;
    border-radius: 8px; padding: 9px 20px;
    font-size: 13px; font-weight: 600;
}}
QPushButton#primary:hover {{ background: {ACCHOV}; }}

QPushButton#danger {{
    background: transparent; color: {DANGER};
    border: 1px solid {DANGER}; border-radius: 6px;
    padding: 5px 12px; font-size: 12px;
}}
QPushButton#danger:hover  {{ background: {DANGER}; color: #fff; }}

QPushButton#edit {{
    background: transparent; color: {ACCENT};
    border: 1px solid {ACCENT}; border-radius: 6px;
    padding: 5px 12px; font-size: 12px;
}}
QPushButton#edit:hover {{ background: {ACCENT}; color: #fff; }}

QLineEdit#inp, QSpinBox#inp, QDoubleSpinBox#inp {{
    background: {INPUTBG}; border: 1px solid {BORDER};
    border-radius: 8px; padding: 10px 14px;
    color: {TEXT}; font-size: 13px;
}}
QLineEdit#inp:focus, QSpinBox#inp:focus, QDoubleSpinBox#inp:focus {{
    border-color: {ACCENT};
}}
QSpinBox#inp::up-button, QSpinBox#inp::down-button,
QDoubleSpinBox#inp::up-button, QDoubleSpinBox#inp::down-button {{
    background: {CARD}; border: none; width: 18px; border-radius: 4px;
}}

QLabel#lbl      {{ color: {SUB}; font-size: 12px; font-weight: 600; background: transparent; }}
QLabel#errMsg   {{ color: {DANGER}; font-size: 12px; background: transparent; }}
QLabel#dlgTitle {{ font-size: 18px; font-weight: 700; color: {TEXT}; background: transparent; }}

QDialog         {{ background: {CARD}; }}
QDialog QWidget {{ background: {CARD}; }}
"""

# ── Helpers ───────────────────────────────────────────────────────────────────
def gpa_color(gpa):
    if gpa >= 3.5: return SUCCESS
    if gpa >= 2.5: return WARNING
    return DANGER

def letter(gpa):
    for cut, g in [(3.7,"A+"),(3.3,"A"),(3.0,"A-"),(2.7,"B+"),(2.3,"B"),
                   (2.0,"B-"),(1.7,"C+"),(1.3,"C"),(1.0,"C-")]:
        if gpa >= cut: return g
    return "F"

# ── Stat Card ─────────────────────────────────────────────────────────────────
class StatCard(QFrame):
    def __init__(self, icon, label, value, color):
        super().__init__()
        self.setObjectName("statCard")
        self.color = color
        self.setMinimumHeight(110)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 18, 20, 18)

        top = QHBoxLayout()
        ico = QLabel(icon)
        ico.setStyleSheet(f"font-size: 26px; background: transparent; color: {color};")
        top.addWidget(ico); top.addStretch()
        lay.addLayout(top)

        self.val_lbl = QLabel(str(value))
        self.val_lbl.setObjectName("statVal")
        self.val_lbl.setStyleSheet(
            f"font-size: 30px; font-weight: 700; color: {color}; background: transparent;")
        lay.addWidget(self.val_lbl)

        lbl = QLabel(label); lbl.setObjectName("statLbl")
        lay.addWidget(lbl)

    def update_value(self, v):
        self.val_lbl.setText(str(v))

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(self.color))
        p.setOpacity(0.10)
        p.drawRoundedRect(0, 0, self.width(), 4, 2, 2)

# ── Add / Edit Dialog ─────────────────────────────────────────────────────────
class StudentDialog(QDialog):
    def __init__(self, db, student=None, parent=None):
        super().__init__(parent)
        self.db = db
        self.student = student
        self.setWindowTitle("Add Student" if not student else "Edit Student")
        self.setMinimumWidth(440)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self._build()

    def _build(self):
        self.setStyleSheet(f"QDialog {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 14px; }}"
                           f"QWidget {{ background: {CARD}; }}")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24)
        lay.setSpacing(12)

        # Header
        hrow = QHBoxLayout()
        t = QLabel("Edit Student" if self.student else "Add New Student")
        t.setObjectName("dlgTitle"); hrow.addWidget(t); hrow.addStretch()
        cl = QPushButton("✕"); cl.setFixedSize(28, 28)
        cl.setStyleSheet(f"QPushButton {{ background:{HOVER}; border:none; border-radius:6px; color:{SUB}; font-size:14px; }}")
        cl.clicked.connect(self.reject); hrow.addWidget(cl)
        lay.addLayout(hrow)

        div = QFrame(); div.setFrameShape(QFrame.HLine)
        div.setStyleSheet(f"color:{BORDER};"); lay.addWidget(div)
        lay.addSpacing(4)

        def lbl(t):
            l = QLabel(t); l.setObjectName("lbl"); lay.addWidget(l)

        lbl("FULL NAME")
        self.name = QLineEdit(); self.name.setObjectName("inp")
        self.name.setPlaceholderText("e.g. Ali Hassan"); lay.addWidget(self.name)

        g = QGridLayout(); g.setSpacing(12)
        al = QLabel("AGE"); al.setObjectName("lbl")
        cl2 = QLabel("COURSE"); cl2.setObjectName("lbl")
        g.addWidget(al, 0, 0); g.addWidget(cl2, 0, 1)
        self.age = QSpinBox(); self.age.setObjectName("inp")
        self.age.setRange(5, 100); self.age.setValue(18)
        self.course = QLineEdit(); self.course.setObjectName("inp")
        self.course.setPlaceholderText("e.g. Computer Science")
        g.addWidget(self.age, 1, 0); g.addWidget(self.course, 1, 1)
        lay.addLayout(g)

        lbl("EMAIL")
        self.email = QLineEdit(); self.email.setObjectName("inp")
        self.email.setPlaceholderText("student@email.com"); lay.addWidget(self.email)

        lbl("GPA  (0.0 – 4.0)")
        self.gpa = QDoubleSpinBox(); self.gpa.setObjectName("inp")
        self.gpa.setRange(0.0, 4.0); self.gpa.setSingleStep(0.1)
        self.gpa.setDecimals(2); self.gpa.setValue(3.0); lay.addWidget(self.gpa)

        self.err = QLabel(""); self.err.setObjectName("errMsg")
        self.err.setWordWrap(True); lay.addWidget(self.err)
        lay.addSpacing(4)

        brow = QHBoxLayout(); brow.addStretch()
        can = QPushButton("Cancel"); can.setFixedHeight(38)
        can.setStyleSheet(f"QPushButton {{ background:{HOVER}; border:1px solid {BORDER}; border-radius:8px; color:{TEXT}; padding:0 20px; }}")
        can.clicked.connect(self.reject); brow.addWidget(can); brow.addSpacing(8)
        save = QPushButton("Update" if self.student else "Save Student")
        save.setObjectName("primary"); save.setFixedHeight(38)
        save.clicked.connect(self._save); brow.addWidget(save)
        lay.addLayout(brow)

        if self.student:
            self.name.setText(self.student.name)
            self.age.setValue(self.student.age)
            self.email.setText(self.student.email)
            self.course.setText(self.student.course)
            self.gpa.setValue(self.student.gpa)

    def _save(self):
        s = Student(
            name=self.name.text().strip(), age=self.age.value(),
            email=self.email.text().strip(), course=self.course.text().strip(),
            gpa=self.gpa.value()
        )
        errs = s.validate()
        if errs:
            self.err.setText("• " + "\n• ".join(errs)); return

        if self.student:
            ok, msg = self.db.update_student(
                self.student.student_id,
                name=s.name, age=s.age, email=s.email, course=s.course, gpa=s.gpa)
        else:
            ok, msg = self.db.add_student(s)

        if ok: self.accept()
        else:  self.err.setText(msg)

# ── Students Page ─────────────────────────────────────────────────────────────
class StudentsPage(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self._build()
        self.load()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24); lay.setSpacing(14)

        hrow = QHBoxLayout()
        t = QLabel("All Students"); t.setObjectName("pageTitle"); hrow.addWidget(t)
        hrow.addStretch()
        self.search = QLineEdit(); self.search.setObjectName("search")
        self.search.setPlaceholderText("  Search by name, email or course...")
        self.search.textChanged.connect(self.load); hrow.addWidget(self.search)
        hrow.addSpacing(8)
        add = QPushButton("  +  Add Student"); add.setObjectName("primary")
        add.setFixedHeight(38); add.clicked.connect(self._add); hrow.addWidget(add)
        lay.addLayout(hrow)

        self.count_lbl = QLabel("")
        self.count_lbl.setStyleSheet(f"color:{SUB}; font-size:12px; background:transparent;")
        lay.addWidget(self.count_lbl)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID","Name","Age","Email","Course","GPA","Actions"])
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(QHeaderView.Stretch)
        hh.setSectionResizeMode(0, QHeaderView.Fixed)
        hh.setSectionResizeMode(2, QHeaderView.Fixed)
        hh.setSectionResizeMode(6, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 55)
        self.table.setColumnWidth(2, 55)
        self.table.setColumnWidth(6, 175)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.setFocusPolicy(Qt.NoFocus)
        lay.addWidget(self.table)

    def load(self):
        q = self.search.text().strip()
        if q:
            seen, students = set(), []
            for field in ("name","email","course"):
                for s in self.db.search_students(q, field):
                    if s.student_id not in seen:
                        seen.add(s.student_id); students.append(s)
        else:
            students = self.db.get_all_students()

        self.count_lbl.setText(f"{len(students)} student{'s' if len(students)!=1 else ''}")
        self.table.setRowCount(0)

        for s in students:
            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setRowHeight(r, 48)

            def cell(txt, align=Qt.AlignVCenter|Qt.AlignLeft, color=TEXT):
                i = QTableWidgetItem(str(txt))
                i.setForeground(QColor(color))
                i.setTextAlignment(align)
                return i

            self.table.setItem(r, 0, cell(f"#{s.student_id}", Qt.AlignCenter, SUB))
            self.table.setItem(r, 1, cell(s.name))
            self.table.setItem(r, 2, cell(s.age, Qt.AlignCenter))
            self.table.setItem(r, 3, cell(s.email, color=SUB))
            self.table.setItem(r, 4, cell(s.course))
            gc = gpa_color(s.gpa)
            gi = QTableWidgetItem(f"  {s.gpa:.2f}  {letter(s.gpa)}")
            gi.setForeground(QColor(gc)); gi.setTextAlignment(Qt.AlignVCenter|Qt.AlignLeft)
            self.table.setItem(r, 5, gi)

            w = QWidget(); w.setStyleSheet("background:transparent;")
            brow = QHBoxLayout(w); brow.setContentsMargins(8,6,8,6); brow.setSpacing(6)
            ed = QPushButton("  Edit"); ed.setObjectName("edit"); ed.setFixedHeight(30)
            dl = QPushButton("  Delete"); dl.setObjectName("danger"); dl.setFixedHeight(30)
            sid = s.student_id
            ed.clicked.connect(lambda _, i=sid: self._edit(i))
            dl.clicked.connect(lambda _, i=sid: self._delete(i))
            brow.addWidget(ed); brow.addWidget(dl)
            self.table.setCellWidget(r, 6, w)

    def _get_main(self):
        p = self.parent()
        while p and not isinstance(p, MainWindow): p = p.parent()
        return p

    def _add(self):
        d = StudentDialog(self.db, parent=self)
        if d.exec_(): self.load(); self._get_main().refresh_stats()

    def _edit(self, sid):
        res = self.db.search_students(str(sid), "id")
        if not res: return
        d = StudentDialog(self.db, res[0], parent=self)
        if d.exec_(): self.load(); self._get_main().refresh_stats()

    def _delete(self, sid):
        res = self.db.search_students(str(sid), "id")
        if not res: return
        s = res[0]
        b = QMessageBox.question(self, "Confirm Delete",
            f"Delete <b>{s.name}</b>?<br><br><small>This cannot be undone.</small>",
            QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
        if b == QMessageBox.Yes:
            self.db.delete_student(sid); self.load()
            self._get_main().refresh_stats()

# ── Dashboard Page ─────────────────────────────────────────────────────────────
class DashboardPage(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self._build()
        self.refresh()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 24); lay.setSpacing(20)

        t = QLabel("Dashboard"); t.setObjectName("pageTitle"); lay.addWidget(t)

        grid = QGridLayout(); grid.setSpacing(14)
        self.c_total = StatCard("🎓", "Total Students",  "—", ACCENT)
        self.c_avg   = StatCard("📊", "Average GPA",     "—", SUCCESS)
        self.c_high  = StatCard("🏆", "Highest GPA",     "—", WARNING)
        self.c_low   = StatCard("📉", "Lowest GPA",      "—", DANGER)
        for i, c in enumerate([self.c_total, self.c_avg, self.c_high, self.c_low]):
            grid.addWidget(c, 0, i)
        lay.addLayout(grid)

        sec = QLabel("Students by Course"); sec.setObjectName("sectionHdr")
        lay.addWidget(sec)

        self.ct = QTableWidget(); self.ct.setColumnCount(3)
        self.ct.setHorizontalHeaderLabels(["Course","Students","Avg GPA"])
        self.ct.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.ct.verticalHeader().setVisible(False)
        self.ct.setEditTriggers(QTableWidget.NoEditTriggers)
        self.ct.setShowGrid(False); self.ct.setFocusPolicy(Qt.NoFocus)
        self.ct.setMaximumHeight(240)
        lay.addWidget(self.ct)
        lay.addStretch()

    def refresh(self):
        s = self.db.get_statistics()
        self.c_total.update_value(s["total"])
        self.c_avg  .update_value(f"{s['avg_gpa']:.2f}")
        self.c_high .update_value(f"{s['highest_gpa']:.2f}")
        self.c_low  .update_value(f"{s['lowest_gpa']:.2f}")
        self.ct.setRowCount(0)
        for row in s.get("by_course", []):
            r = self.ct.rowCount(); self.ct.insertRow(r)
            self.ct.setRowHeight(r, 44)
            self.ct.setItem(r, 0, QTableWidgetItem(row["course"]))
            cnt = QTableWidgetItem(str(row["count"]))
            cnt.setTextAlignment(Qt.AlignCenter); self.ct.setItem(r, 1, cnt)
            gi = QTableWidgetItem(f"{row['avg_gpa']:.2f}")
            gi.setForeground(QColor(gpa_color(row["avg_gpa"])))
            gi.setTextAlignment(Qt.AlignCenter); self.ct.setItem(r, 2, gi)

# ── Main Window ───────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.setWindowTitle("Student Management System")
        self.setMinimumSize(1100, 680)
        self.setStyleSheet(QSS)
        self._build()
        self.show_page(0)

    def _build(self):
        c = QWidget(); self.setCentralWidget(c)
        root = QHBoxLayout(c); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # Sidebar
        sb_frame = QFrame(); sb_frame.setObjectName("sidebar"); sb_frame.setFixedWidth(210)
        sb = QVBoxLayout(sb_frame); sb.setContentsMargins(0,0,0,0); sb.setSpacing(0)

        logo = QLabel("🎓  SMS"); logo.setObjectName("logo"); sb.addWidget(logo)
        sub  = QLabel("Student Management"); sub.setObjectName("logoSub"); sb.addWidget(sub)
        div  = QFrame(); div.setFrameShape(QFrame.HLine)
        div.setStyleSheet(f"color:{BORDER}; margin: 0 12px;"); sb.addWidget(div)
        sb.addSpacing(8)

        self.nav_btns = []
        for icon, label in [("⊞", "  Dashboard"), ("👥", "  All Students")]:
            btn = QPushButton(f" {icon}  {label}"); btn.setObjectName("nav")
            btn.setCheckable(True); btn.setFixedHeight(42)
            btn.clicked.connect(lambda _, i=len(self.nav_btns): self.show_page(i))
            self.nav_btns.append(btn); sb.addWidget(btn)

        sb.addStretch()
        ver = QLabel("SQLite  •  PyQt5")
        ver.setStyleSheet(f"color:{BORDER}; font-size:11px; padding:12px 20px; background:{SIDEBAR};")
        sb.addWidget(ver)
        root.addWidget(sb_frame)

        # Pages
        self.stack = QStackedWidget()
        self.dash  = DashboardPage(self.db)
        self.stud  = StudentsPage(self.db)
        self.stack.addWidget(self.dash)
        self.stack.addWidget(self.stud)
        root.addWidget(self.stack)

    def show_page(self, idx):
        for i, b in enumerate(self.nav_btns): b.setChecked(i == idx)
        self.stack.setCurrentIndex(idx)

    def refresh_stats(self):
        self.dash.refresh()

# ── Entry Point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())

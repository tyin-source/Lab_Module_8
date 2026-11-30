# Evidence screenshots of the Module 8 GUI, reconstructed by replaying saved runs.
#
# The live screenshots were not saved during S18-S20. This tool rebuilds the GUI view
# from the raw files: it opens the real GUI (python/module_08_angstrom_gui.py) off screen
# with a dummy serial link, feeds it the saved DATA records and the Arduino EVENT and
# CONFIG lines from the matching _meta.txt in time order through the GUI's own on_line(),
# sets the settings fields to the values in force (from the SET/START/CONFIG events),
# and grabs the window at chosen Arduino times.
#
# Every image carries a red banner: "REPLAY of <file>, records up to t = ... s,
# reconstructed <date>, not a live screenshot". The GUI writes its own copy of the
# replayed records into a temporary folder, never into data/module_08/.
#
# Usage (from the repository root):
#   python tools/gui_replay_screens.py docs/figures/module_08/evidence_replay

import os
import re
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "python"), str(REPO / "python" / "analysis")]

from PySide6 import QtCore, QtGui, QtWidgets  # noqa: E402
import pyqtgraph as pg  # noqa: E402

import module_08_angstrom_gui as gm  # noqa: E402

DATA = REPO / "data" / "module_08"
KV_TO_SPIN = {"Ta_C": "MEAN", "Tb_C": "AMP", "period_s": "PERIOD", "Kp": "KP", "Ki": "KI",
              "u_max": "UMAX", "r": "RATIO", "chi_H": "CHIH", "T_room_C": "TROOM", "u_a": "PWMOFF",
              "u_b": "PWMAMP", "manual_pwm": "MANUAL", "T1_limit_C": "T1LIMIT",
              "TEC_limit_C": "TECLIMIT"}
EVENT_RE = re.compile(r"^\s+\[\s*([-\d.]+) s \|\s*([\d:]+)\]\s*(.*)$")
STEP_RE = re.compile(r"^step (\d+): (CONFIG )?(.*)$")

# file, [(Arduino time s or "end", output name, caption)]
SHOTS = [
    ("angstrom_20261116-204536.csv", [("end", "s18_2_gui_check", "S18.2: six channels live, TEC off")]),
    ("angstrom_20261116-211726.csv", [
        (140.93, "s18_1_tec_limit_safety", "S18.1: TEC limit lowered to 23.67 C -> SAFETY"),
        (188.33, "s18_1_t1_limit_safety", "S18.1: T1 limit lowered to 24.37 C -> SAFETY"),
        (4808.0, "s18_3_raw_pwm_300_200_100", "S18.3: zero-centered PWM at 300, 200, 100 s"),
        (6911.0, "s18_4_positive_only", "S18.4: positive-only PWM at 100 s")]),
    ("angstrom_20261117-083725.csv", [
        (1610.0, "s18_6_feedforward", "S18.6: feedforward at 100 s"),
        (7429.0, "s18_7_p_and_pi", "S18.7: P (Kp 6), then PI (Kp 6, Ki 0.04) at 100, 200, 300 s")]),
    ("angstrom_20261117-114802.csv", [("end", "s18_7_tuning", "S18.7: PI tuning; selected Kp 30, Ki 0.3 at 200 and 300 s")]),
    ("angstrom_20261117-132324.csv", [
        (5113.0, "s18_9_pilot100", "S18.9: 100 s pilot (production p100)"),
        (8915.0, "s18_10_pilot200", "S18.10: 200 s pilot (production p200)")]),
    ("angstrom_20261117-161210.csv", [
        (3914.0, "stage5_p300", "Stage 5: production 300 s"),
        (7524.0, "stage5_p400", "Stage 5: production 400 s"),
        (12536.0, "stage5_p500", "Stage 5: production 500 s"),
        ("end", "stage5_cooldown", "Stage 5: TEC off after the schedule, room-drift record")]),
]


class DummyLink:
    """Stands in for the serial port: nothing is ever read, writes are discarded."""

    def __init__(self):
        self.sent = []

    def write_line(self, text):
        self.sent.append(text)

    def readline(self):
        time.sleep(0.05)
        return b""

    def close(self):
        pass


def load_events(meta_path):
    """[(time_s, kind, payload)] from _meta.txt: Arduino EVENT/CONFIG lines (as the
    Arduino sent them) and SCHEDULE lines written by the GUI (for its status label)."""
    out = []
    for line in meta_path.read_text().splitlines():
        m = EVENT_RE.match(line)
        if not m:
            continue
        t, text = float(m.group(1)), m.group(3)
        s = STEP_RE.match(text)
        if s:
            kind = "CONFIG" if s.group(2) else "EVENT"
            out.append((t, "line", f"{kind},{int(round(t * 1000))},{s.group(1)},{s.group(3)}"))
        elif text.startswith("SCHEDULE"):
            out.append((t, "schedule", text))
    return out


def apply_settings(gui, text):
    for k, v in re.findall(r"(\w+)=([-\w.]+)", text):
        if k in KV_TO_SPIN:
            try:
                gui.spins[KV_TO_SPIN[k]].setValue(float(v))
            except ValueError:
                pass
        elif k == "mode":
            gui.mode_combo.setCurrentText(v)
        elif k == "ff_add":
            gui.ffadd_check.setChecked(v not in ("0", "0.0"))
    m = re.search(r"\bSET (\w+) ([-\d.]+)", text)
    if m and m.group(1) in gui.spins:
        gui.spins[m.group(1)].setValue(float(m.group(2)))
    m = re.search(r"\bMODE (\w+)", text)
    if m:
        gui.mode_combo.setCurrentText(m.group(1))
    # what the Arduino holds is what was sent: no pending changes in the view
    gui.sent.update(gui.changed_settings())
    gui.update_pending()


def banner(pixmap, text):
    p = QtGui.QPainter(pixmap)
    w = pixmap.width()
    h = int(36 * pixmap.devicePixelRatio())
    p.fillRect(0, pixmap.height() - h, w, h, QtGui.QColor(190, 20, 20, 235))
    f = p.font()
    f.setPointSize(11)
    f.setBold(True)
    p.setFont(f)
    p.setPen(QtGui.QColor("white"))
    p.drawText(QtCore.QRect(10, pixmap.height() - h, w - 20, h),
               QtCore.Qt.AlignVCenter | QtCore.Qt.AlignLeft, text)
    p.end()


def replay(app, csv_name, shots, out_dir):
    csv_path = DATA / csv_name
    meta = csv_path.with_name(csv_path.stem + "_meta.txt")
    rows = csv_path.read_text().splitlines()[1:]
    records = [(int(r.split(",", 1)[0]) / 1000.0, "DATA," + r) for r in rows if r.strip()]
    events = load_events(meta)
    stream = sorted([(t, 0, "line", txt) for t, txt in records]
                    + [(t, 1, k, txt) for t, k, txt in events], key=lambda e: (e[0], e[1]))
    gui = gm.AngstromGUI(DummyLink())
    # show the replayed file's own name, not the GUI's temporary copy
    gui.update_file_label = lambda: gui.lbl_file.setText(
        f"File: {csv_name}  ({gui.files.rows} rows)  [replay]")
    gui.resize(1700, 1080)
    gui.show()
    targets = sorted([(float("inf") if t == "end" else t, name, cap) for t, name, cap in shots])
    k = 0
    saved = []
    last_t = 0.0
    for t, _, kind, text in stream:
        while k < len(targets) and t > targets[k][0]:
            saved.append(snap(app, gui, csv_name, last_t, targets[k], out_dir))
            k += 1
        if kind == "schedule":
            gui.lbl_schedule.setText(text.replace("SCHEDULE ", ""))
        else:
            gui.on_line(text)
            if text.startswith("DATA,"):
                gui.sent.update(gui.changed_settings())      # the GUI's own start-up sync
                gui.update_pending()
            if text.startswith(("EVENT,", "CONFIG,")):
                apply_settings(gui, text)
        last_t = t
    while k < len(targets):
        saved.append(snap(app, gui, csv_name, last_t, targets[k], out_dir))
        k += 1
    gui.close()
    return saved


def snap(app, gui, csv_name, t, target, out_dir):
    _, name, caption = target
    gui.update_plots()
    gui.show_all()
    for _ in range(5):
        app.processEvents()
        time.sleep(0.05)
    pix = gui.grab()
    banner(pix, f"REPLAY of data/module_08/{csv_name}, records up to Arduino t = {t:.1f} s  |  "
                f"{caption}  |  reconstructed {date.today().isoformat()} from the saved file, not a live screenshot")
    path = out_dir / f"{name}.png"
    pix.save(str(path))
    print(f"{path}: {caption} (t = {t:.0f} s)", flush=True)
    return path


def main():
    out_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "evidence_replay").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    gm.ECHO_TIMEOUT_S = 1e12            # no Arduino answers the replayed GUI's commands
    app = QtWidgets.QApplication(sys.argv)
    pg.setConfigOptions(background="w", foreground="k")
    with tempfile.TemporaryDirectory() as tmp:
        gm.DATA_DIR = Path(tmp)          # the GUI's own copy of the replay stays out of the repo
        for csv_name, shots in SHOTS:
            replay(app, csv_name, shots, out_dir)


if __name__ == "__main__":
    main()

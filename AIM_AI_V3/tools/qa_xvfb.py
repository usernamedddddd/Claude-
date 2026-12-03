"""End-to-end QA of AIM.AI V3 on a real X display: real mouse/keyboard events across
every page; every Python exception, Qt warning and dialog is recorded.

Usage (Linux):  xvfb-run -a -s "-screen 0 1920x1080x24" python tools/qa_xvfb.py OUT_DIR
On Windows run it without xvfb-run. Uses a throwaway data folder inside OUT_DIR and
needs opencv-python for the recording-review step. Prints "=== PROBLEMS === none" when clean.
"""
import json
import os
import sys
import time
import traceback
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1])
sys.path.insert(0, str(APP))
os.environ["AIMAI_HOME"] = str(OUT / "home")

from PySide6.QtCore import QPoint, Qt, qInstallMessageHandler  # noqa: E402
from PySide6.QtGui import QCursor  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QFileDialog, QInputDialog, QMessageBox  # noqa: E402

problems, dialogs, log = [], [], []


def excepthook(t, v, tb):
    text = "".join(traceback.format_exception(t, v, tb))
    problems.append("EXCEPTION: " + text[-1500:])
    print(text, file=sys.stderr, flush=True)  # an uncaught error at top level must not exit silently


sys.excepthook = excepthook


def qt_msg(mode, ctx, msg):
    if "propagateSizeHints" in msg or "XDG_RUNTIME_DIR" in msg:
        return
    problems.append(f"QT[{mode.name}]: {msg}")


qInstallMessageHandler(qt_msg)

# non-blocking stand-ins for modal dialogs
answers = {"question": QMessageBox.Yes, "text": ("pin", True), "open": "", "save": ""}
QMessageBox.warning = staticmethod(lambda *a, **k: dialogs.append(("warning", a[2] if len(a) > 2 else k)) or QMessageBox.Ok)
QMessageBox.critical = staticmethod(lambda *a, **k: dialogs.append(("critical", a[2] if len(a) > 2 else k)) or QMessageBox.Ok)
QMessageBox.question = staticmethod(lambda *a, **k: dialogs.append(("question", a[2] if len(a) > 2 else k)) or answers["question"])
QInputDialog.getText = staticmethod(lambda *a, **k: answers["text"])
QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (answers["open"], ""))
QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (answers["save"], ""))

from app.core.context import AppContext  # noqa: E402
from app.ui.main_window import NAV, MainWindow  # noqa: E402
from app.ui.theme import QSS  # noqa: E402

app = QApplication([])
app.setStyle("Fusion")
app.setStyleSheet(QSS)


def step(name):
    log.append(name)
    print("·", name, flush=True)


def wait(ms):
    QTest.qWait(ms)


def check(cond, msg):
    if not cond:
        problems.append("CHECK FAILED: " + msg)


def shot(w, name):
    wait(150)
    w.grab().save(str(OUT / f"{name}.png"))


ctx = AppContext.create()
win = MainWindow(ctx)
win.resize(1440, 900)
win.show()
win.activateWindow()
wait(300)

# ---------------------------------------------------------------- navigation
step("sidebar clicks + Ctrl shortcuts")
for key, _t, _c in NAV:
    QTest.mouseClick(win.buttons[key], Qt.LeftButton)
    wait(60)
    check(win.stack.currentWidget() is win.pages[key], f"sidebar click {key}")
for i in range(1, 10):
    QTest.keyClick(win, Qt.Key(Qt.Key_0 + i), Qt.ControlModifier)
    wait(40)
    check(win.stack.currentWidget() is win.pages[NAV[i - 1][0]], f"Ctrl+{i}")

# ---------------------------------------------------------------- aim lab
aim = win.pages["aim"]
arena = aim.arena


def play_click_exercise(key, misses=2, shots=8):
    win.navigate("aim")
    aim.select(key)
    aim.duration.setValue(15)
    QTest.mouseClick(aim.start_btn, Qt.LeftButton)
    wait(100)
    s = arena.session
    check(s is not None, f"{key}: session started")
    arena.countdown_ms = 0
    s.duration_ms = 4000
    wait(120)
    for i in range(shots):
        if not arena.session or not s.targets:
            break
        t = s.targets[0]
        pos = QPoint(int(t.x + (t.r * 3 if i < misses else 0)), int(t.y))
        QTest.mouseMove(arena, pos)
        QTest.mouseClick(arena, Qt.LeftButton, Qt.NoModifier, pos)
        wait(60)
    deadline = time.time() + 6
    while arena.session and time.time() < deadline:
        wait(50)
    check(arena.session is None, f"{key}: session ended by timer")
    return s


for key in ("flick", "microflick", "switching", "precision", "moving"):
    step(f"aim lab: {key} with real clicks")
    before = ctx.analytics.summary()["sessions"]
    s = play_click_exercise(key)
    check(ctx.analytics.summary()["sessions"] == before + 1, f"{key}: session saved")
    check("Score" in aim.res_lbl.text(), f"{key}: result panel")
shot(win, "aim_result")

step("aim lab: tracking with real mouse moves")
aim.select("tracking")
QTest.mouseClick(aim.start_btn, Qt.LeftButton)
wait(50)
s = arena.session
arena.countdown_ms = 0
s.duration_ms = 3000
end = time.time() + 5
while arena.session and time.time() < end:
    t = s.targets[0]
    QTest.mouseMove(arena, QPoint(int(t.x), int(t.y)))
    wait(16)
res = ctx.analytics.sessions(limit=1)[0]
check(res["exercise"] == "tracking" and (res["tracking_pct"] or 0) > 50,
      f"tracking saved with real moves: {res['tracking_pct']}")

step("aim lab: reaction test incl. early click")
aim.select("reaction")
QTest.mouseClick(aim.start_btn, Qt.LeftButton)
s = arena.session
QTest.mouseClick(arena, Qt.LeftButton, Qt.NoModifier, QPoint(50, 50))  # early
end = time.time() + 40
while arena.session and time.time() < end:
    if s.reaction_state == "go":
        wait(150)
        QTest.mouseClick(arena, Qt.LeftButton, Qt.NoModifier, QPoint(60, 60))
    wait(10)
res = ctx.analytics.sessions(limit=1)[0]
check(res["exercise"] == "reaction" and res["avg_reaction_ms"] and res["avg_reaction_ms"] >= 150,
      f"reaction saved: {res['avg_reaction_ms']}")

step("aim lab: Esc mid-session, stop button, double start")
aim.select("flick")
QTest.mouseClick(aim.start_btn, Qt.LeftButton)
QTest.mouseClick(aim.start_btn, Qt.LeftButton)  # second press while running
wait(50)
QTest.keyClick(arena, Qt.Key_Escape)
wait(50)
check(arena.session is None, "Esc stops session")
QTest.mouseClick(aim.stop_btn, Qt.LeftButton)  # stop with nothing running
check(arena.cursor().shape() != Qt.BlankCursor, "cursor restored after stop")

step("aim lab: full screen F11 / Space / Esc / Esc")
arena.setFocus()
QTest.keyClick(arena, Qt.Key_F11)
wait(300)
check(arena.isWindow() and arena.isFullScreen(), "F11 enters full screen")
shot(arena, "aim_fullscreen_idle")
QTest.keyClick(arena, Qt.Key_Space)
wait(200)
check(arena.session is not None, "Space starts in full screen")
s = arena.session
arena.countdown_ms = 0
wait(100)
if s and s.targets:
    t = s.targets[0]
    QTest.mouseClick(arena, Qt.LeftButton, Qt.NoModifier, QPoint(int(t.x), int(t.y)))
shot(arena, "aim_fullscreen_running")
QTest.keyClick(arena, Qt.Key_F11)  # ignored while running
wait(100)
check(arena.isFullScreen(), "F11 ignored while running")
QTest.keyClick(arena, Qt.Key_Escape)
wait(100)
check(arena.session is None and arena.isWindow(), "Esc stops but stays full screen")
QTest.keyClick(arena, Qt.Key_Escape)
wait(300)
check(not arena.isWindow() and arena.isVisible(), "second Esc returns arena to page")
check(aim.fs_btn.text().startswith("⛶"), "fullscreen button label reset after Esc exit")

step("aim lab: window resize mid-session")
QTest.mouseClick(aim.start_btn, Qt.LeftButton)
wait(100)
arena.countdown_ms = 0   # past the countdown: a resize now ends the run
wait(50)
win.resize(1200, 800)
wait(200)
check(arena.session is None, "resize ends session cleanly")
win.resize(1440, 900)
wait(100)

step("aim lab: custom scenario via dialog object")
from app.ui.pages.aim_lab import ScenarioDialog  # noqa: E402
dlg = ScenarioDialog(aim, aim._spec())
dlg.name.setText("QA Ünïcode scenario")
dlg.radius.setValue(0.05)
ctx.playbook.save_scenario(dlg.spec())
aim._fill()
aim.select("custom:QA Ünïcode scenario")
check(aim._spec().name == "QA Ünïcode scenario", "custom scenario selectable")
s = play_click_exercise("custom:QA Ünïcode scenario", misses=0, shots=3)
check(ctx.analytics.sessions(limit=1)[0]["exercise"] == "custom:QA Ünïcode scenario", "custom session saved")
win.navigate("command")
win.navigate("analytics")
aim.select("custom:QA Ünïcode scenario")
answers["question"] = QMessageBox.Yes
aim.delete_scenario()
check(not any(s.name == "QA Ünïcode scenario" for s in ctx.playbook.scenarios()), "custom deleted")

# ---------------------------------------------------------------- sens finder
step("sens finder: real cursor deltas in full screen")
win.navigate("sens")
sf = win.pages["aim"].finder
sf.rounds.setValue(4)
sf.trials.setValue(1)
sf.seconds.setValue(6)
sf.fullscreen.setChecked(True)
QTest.mouseClick(sf.start_btn, Qt.LeftButton)
wait(600)
ca = sf.arena
check(ca.isFullScreen() and ca.session is not None, "finder runs full screen")
ca.countdown_ms = 0
s = ca.session
yaw0 = s.view_yaw
centre = ca.mapToGlobal(ca.rect().center())
QCursor.setPos(centre + QPoint(100, 0))
QTest.mouseMove(ca, ca.mapFromGlobal(centre + QPoint(100, 0)))
wait(50)
moved = s.view_yaw - yaw0
expected = 100 * ca.devicePixelRatioF() * s.deg_per_count
check(abs(moved - expected) < 1e-6, f"camera turned {moved:.4f}° for 100 px, expected {expected:.4f}°")
check((QCursor.pos() - centre).manhattanLength() <= 1, f"cursor re-centred (now {QCursor.pos()}, centre {centre})")
# turn back by the same amount, then hit the target
QCursor.setPos(centre + QPoint(-100, 0))
QTest.mouseMove(ca, ca.mapFromGlobal(centre + QPoint(-100, 0)))
wait(30)
check(abs(s.view_yaw - yaw0) < 1e-6, "turning back restores yaw")
t = s.target
need = (t.yaw - s.view_yaw) / s.deg_per_count
s.look(need, -(t.pitch - s.view_pitch) / s.deg_per_count)
QTest.mouseClick(ca, Qt.LeftButton, Qt.NoModifier, ca.rect().center())
check(s.events and s.events[-1].hit, "click on centred target hits")
shot(ca, "sens_running")
# finish all trials quickly
rounds_done = 0
end = time.time() + 30
while not (sf.finder and sf.finder.done) and time.time() < end:
    if ca.session:
        ca.session.now_ms = ca.session.duration_ms
        ca.session.tick(ca.session.duration_ms + 1)
        ca._frame()
    if sf.awaiting_decision:
        shot(ca, "sens_round_screen") if rounds_done == 0 else None
        QTest.keyClick(ca, [Qt.Key_Space, Qt.Key_L, Qt.Key_H, Qt.Key_Space][rounds_done % 4])
        rounds_done += 1
    wait(20)
check(sf.finder and sf.finder.done, "finder completed")
check(sf.apply_btn.isEnabled(), "apply enabled")
shot(ca, "sens_result")
QTest.mouseClick(sf.apply_btn, Qt.LeftButton)  # button is on the page (arena is full screen)
QTest.keyClick(ca, Qt.Key_Escape)
wait(300)
check(not ca.isWindow(), "finder leaves full screen")
from PySide6.QtWidgets import QWidget  # noqa: E402
check(QWidget.mouseGrabber() is None, "mouse grab released after finder")

step("sens finder: abort with Esc mid-trial, then navigate away mid-trial")
check(win.pages["aim"].mode_tabs.currentIndex() == 0, "applying a result switches to the Train tab")
win.navigate("sens")  # reopen the finder tab
QTest.mouseClick(sf.start_btn, Qt.LeftButton)
wait(500)
QTest.keyClick(ca, Qt.Key_Escape)
wait(100)
check(sf.finder is None and ca.session is None, "Esc aborts")
QTest.keyClick(ca, Qt.Key_Escape)
wait(300)
check(not ca.isWindow(), "Esc leaves after abort")
sf.fullscreen.setChecked(False)
QTest.mouseClick(sf.start_btn, Qt.LeftButton)
wait(500)
win.navigate("command")
wait(100)
check(ca.session is None and QWidget.mouseGrabber() is None, "navigating away aborts and releases mouse")
win.navigate("sens")
check(sf.start_btn.isEnabled(), "finder can restart after abort")

# ---------------------------------------------------------------- analytics
step("analytics: every filter combination")
win.navigate("analytics")
an = win.pages["analytics"]
for ei in range(an.ex.count()):
    an.ex.setCurrentIndex(ei)
    for mi in range(an.metric_cb.count()):
        an.metric_cb.setCurrentIndex(mi)
    for di in range(an.days.count()):
        an.days.setCurrentIndex(di)
wait(50)
an.ex.setCurrentIndex(0)
an.days.setCurrentIndex(1)
step("analytics: compare two rows, delete one")
an.table.selectRow(0)
an.table.setSelectionMode(an.table.SelectionMode.MultiSelection)
an.table.selectRow(1)
check("→" in an.cmp_lbl.text(), "comparison text shown: " + an.cmp_lbl.text()[:60])
n = an.table.rowCount()
answers["question"] = QMessageBox.Yes
an.table.clearSelection()
an.table.selectRow(0)
an._delete()
check(an.table.rowCount() == n - 1, "row deleted")
shot(win, "analytics")

step("analytics: recording review with a generated clip and a bad file")
import cv2  # noqa: E402
import numpy as np  # noqa: E402
clip = OUT / "clip.avi"
vw = cv2.VideoWriter(str(clip), cv2.VideoWriter_fourcc(*"MJPG"), 20, (160, 90))
for i in range(120):
    f = np.zeros((90, 160, 3), np.uint8)
    f[30:60, (i * 3) % 130:(i * 3) % 130 + 30] = 255
    vw.write(f)
vw.release()
answers["open"] = str(clip)
an._analyse_video()
end = time.time() + 30  # qWait polling slows worker threads; real event loop is ~0.03 s
while not an.vid_btn.isEnabled() and time.time() < end:
    wait(50)
check("Busiest moments" in an.vid_lbl.text(), "video analysed: " + an.vid_lbl.text()[:80])
bad = OUT / "bad.mp4"
bad.write_text("not a video")
answers["open"] = str(bad)
an._analyse_video()
end = time.time() + 30  # qWait polling slows worker threads; real event loop is ~0.03 s
while not an.vid_btn.isEnabled() and time.time() < end:
    wait(50)
check("Could not analyse" in an.vid_lbl.text(), "bad video reported: " + an.vid_lbl.text()[:80])

# ---------------------------------------------------------------- coach
step("coach: quick buttons, empty, long, unicode, dead LLM, double send")
win.navigate("coach")
co = win.pages["coach"]
co.input.setText("")
co.send()
co.input.setText("x" * 5000)
co.send()
end = time.time() + 5
while not co.send_btn.isEnabled() and time.time() < end:
    wait(30)
co.input.setText("Tell me about KAY/O and Neon ✨ на Haven")
QTest.keyClick(co.input, Qt.Key_Return)
QTest.keyClick(co.input, Qt.Key_Return)  # second Enter with empty field
end = time.time() + 5
while not co.send_btn.isEnabled() and time.time() < end:
    wait(30)
ctx.config.data["ai"].update(llm_enabled=True, endpoint="http://127.0.0.1:9", timeout_s=2)
co.refresh()
co.input.setText("What are my weaknesses?")
co.send()
end = time.time() + 8
while not co.send_btn.isEnabled() and time.time() < end:
    wait(30)
txt = co.log.toPlainText()
check("not used" in txt and "urlopen" not in txt, "dead LLM falls back with readable message")
check("thinking" not in txt.split("You")[-1], "'…thinking' placeholder removed")
ctx.config.data["ai"].update(llm_enabled=False)
shot(win, "coach")

# ---------------------------------------------------------------- maps
step("maps: search, rotation filter, notes, rapid switching, annotations")
win.navigate("maps")
mp = win.pages["maps"]
mp.search.setText("zzzz")
check(mp.list.count() == 0, "no-result search empties list")
mp.search.setText("")
mp.comp_only.setChecked(True)
check(mp.list.count() == 7, f"rotation filter shows 7 (got {mp.list.count()})")
mp.comp_only.setChecked(False)
mp.select("haven")
mp.ov_note.setPlainText("Haven overview note")
mp.select("bind")   # switch before the debounce timer fires
mp.select("haven")
check(ctx.knowledge.note("map", "haven", "Overview") == "Haven overview note", "note saved on fast switch")
check(ctx.knowledge.note("map", "bind", "Overview") == "", "note did not leak to other map")
mp.tabs.setCurrentIndex(4)
wait(50)
answers["text"] = ("Smoke here 🚬", True)
c = mp.canvas
QTest.mouseClick(c, Qt.LeftButton, Qt.NoModifier, c.rect().center())
check(len(ctx.knowledge.annotations("haven")) == 1, "annotation added by click")
QTest.mouseClick(c, Qt.RightButton, Qt.NoModifier, c.rect().center())
check(len(ctx.knowledge.annotations("haven")) == 0, "annotation removed by right-click")
QTest.mouseClick(c, Qt.LeftButton, Qt.NoModifier, QPoint(2, 2))  # outside drawing area
answers["open"] = str(OUT / "missing.png")
mp._pick_image()
answers["open"] = str(bad)  # not an image
mp._pick_image()
check(mp.canvas.pix is None, "invalid image ignored")
step("maps: playbook tab + team adapter edge cases")
mp.tabs.setCurrentIndex(1)
for cb in mp.team:
    cb.setCurrentIndex(0)
mp._save_plan()
check(any("Pick your team" in str(d[1]) for d in dialogs), "save plan without team warns")
mp._open_team()
mp.team[0].setCurrentText("Jett")
mp.team[1].setCurrentText("Jett")
check("only be picked once" in mp.playbook.toPlainText(), "duplicate team reported")
mp.team[1].setCurrentText("Omen")
for mid in list(ctx.knowledge.maps):
    mp.select(mid)
    check(f"Your team on {ctx.knowledge.maps[mid]['name']}" in mp.playbook.toPlainText(), f"adapter on {mid}")
shot(win, "maps_playbook")

# ---------------------------------------------------------------- agents
step("agents: role filters, search, notes, glossary")
win.navigate("agents")
ag = win.pages["agents"]
for b in ag.role_group.buttons():
    QTest.mouseClick(b, Qt.LeftButton)
    wait(20)
ag.search.setText("nothingmatches")
check(ag.list.count() == 0, "agent search empty")
ag.search.setText("")
QTest.mouseClick(ag.role_group.buttons()[0], Qt.LeftButton)  # back to All roles
ag.search.setText("flash")
check(ag.list.count() > 3, f"tag search 'flash' finds agents ({ag.list.count()})")
ag.search.setText("")
ag.tabs.setCurrentIndex(3)
shot(win, "agents_glossary")

# ---------------------------------------------------------------- lineups
step("lineups: invalid save, create, edit, image, favourite, filters, delete")
win.navigate("lineups")
lp = win.pages["lineups"]
lp.new()
dialogs.clear()
lp.save()
check(any("title is required" in str(d[1]) for d in dialogs), "empty title rejected")
lp.e["title"].setText("QA lineup «B»")
lp.e["map"].setCurrentText("Bind")
lp.e["agent"].setCurrentText("Sova")
lp.e["site"].setText("B")
lp.e["notes"].setPlainText("multi\nline\nnotes")
lp.videos.setPlainText("https://example.com/a\n\n  \nhttps://example.com/b")
img = OUT / "img.png"
arena.grab().save(str(img))
answers["open"] = str(img)
lp._add_image()
answers["open"] = str(bad)
lp._add_image()
lp.save()
saved = ctx.lineups.search(text="QA lineup")[0]
check(saved["videos"] == ["https://example.com/a", "https://example.com/b"], f"blank video lines dropped: {saved['videos']}")
check(len(saved["images"]) == 1, "one valid image stored")
lp.images.setCurrentRow(0)
lp.toggle_fav()
lp.practised()
lp.f_fav.setChecked(True)
check(lp.table.rowCount() == 1, "favourite filter")
lp.clear_filters()
lp.f_site.setText("b")
check(lp.table.rowCount() == 1, "site filter case-insensitive")
lp.clear_filters()
lp.table.selectRow(0)
lp.e["agent"].setCurrentText("Omen")   # ability list must follow agent
check(lp.e["ability"].findText("Dark Cover") >= 0, "ability list follows agent")
check(lp.e["ability"].currentText() in ("", *[a["name"] for a in ctx.knowledge.abilities("Omen")]),
      "no stale ability after agent change: " + lp.e["ability"].currentText())
shot(win, "lineups")
answers["question"] = QMessageBox.No
lp.delete()
check(ctx.lineups.search(text="QA lineup"), "delete cancelled keeps lineup")
answers["question"] = QMessageBox.Yes

# ---------------------------------------------------------------- strategy
step("strategy: invalid, duplicates, steps, export/import")
win.navigate("strategy")
sp = win.pages["strategy"]
sp.new()
dialogs.clear()
sp.save()
check(any("name and map are required" in str(d[1]) for d in dialogs), "empty name rejected")
sp.name.setText("QA strat")
sp.slots[0][0].setCurrentText("Jett")
sp.slots[1][0].setCurrentText("Jett")
dialogs.clear()
sp.save()
check(any("only be picked once" in str(d[1]) for d in dialogs), "duplicate agents rejected")
sp.slots[1][0].setCurrentText("Omen")
for i in range(3):
    sp._add_step({"timing": f"0:{i}0", "agent": "Omen", "ability": "Dark Cover", "target": f"T{i}"})
sp.steps.setCurrentCell(0, 0)
sp._move(1)
sp._move(-5)
sp.steps.setCurrentCell(2, 0)
sp.steps.removeRow(sp.steps.currentRow())
sp.save()
s = ctx.strategies.list()[0]
check([x["target"] for x in s["steps"]] == ["T1", "T0"], f"step order after move/remove: {[x['target'] for x in s['steps']]}")
answers["save"] = str(OUT / "strat.md")
sp.export()
answers["save"] = str(OUT / "strat.json")
sp.export()
check((OUT / "strat.md").exists() and (OUT / "strat.json").exists(), "exports written")
answers["open"] = str(OUT / "strat.json")
sp.import_file()
answers["open"] = str(bad)
dialogs.clear()
sp.import_file()
check(any("Import failed" in str(d[1]) for d in dialogs), "bad import reported")
shot(win, "strategy")

# ---------------------------------------------------------------- playbook
step("playbook: every category, create, favourite lineup jump")
win.navigate("playbook")
pb = win.pages["playbook"]
for i in range(pb.cats.count()):
    pb.cats.setCurrentRow(i)
pb.cats.setCurrentRow(3)
pb.new()
pb.title_ed.setText("")
dialogs.clear()
pb.save()
check(any("title is required" in str(d[1]) for d in dialogs), "empty playbook title rejected")
pb.title_ed.setText("QA entry")
pb.save()
pb.toggle_fav()
pb.cats.setCurrentRow(1)  # favourite lineups
if pb.list.count():
    pb.list.setCurrentRow(0)
    check(win.stack.currentWidget() is win.pages["lineups"], "favourite lineup opens Lineup Lab")

# ---------------------------------------------------------------- missions
step("missions: 30 quiz answers")
win.navigate("missions")
mi = win.pages["missions"]
for i in range(30):
    mi.next_question("agent" if i % 2 else "map")
    mi.answer(mi.question["answer"] if i % 3 else mi.question["choices"][0])
mi.answer("x")  # answering twice / without a question
shot(win, "missions")

# ---------------------------------------------------------------- settings
step("settings: calc extremes, crosshair, AI validation, data")
win.navigate("settings")
st = win.pages["settings"]
st.dpi.setValue(st.dpi.minimum())
st.sens.setValue(st.sens.minimum())
st.dpi.setValue(st.dpi.maximum())
st.sens.setValue(st.sens.maximum())
check("cm/360" in st.calc.text(), "calc handles extremes")
for g in range(st.game.count()):
    st.game.setCurrentIndex(g)
st.ch_len.setValue(0)
st.ch_th.setValue(10)
st.ch_dot.setChecked(False)
st.ai_url.setText("http://example.com:11434")
dialogs.clear()
st._save_ai()
check(any("not on this computer" in str(d[1]) for d in dialogs), "remote endpoint refused")
st.ai_url.setText("not a url")
dialogs.clear()
st._save_ai()
check(dialogs, "invalid endpoint refused")
st.ai_url.setText("http://127.0.0.1:11434")
st._save_ai()
st._test_ai()
end = time.time() + 6
while "Contacting" in st.ai_status.text() and time.time() < end:
    wait(50)
check("Not reachable" in st.ai_status.text() and "Errno" not in st.ai_status.text(),
      "test connection reports missing server readably: " + st.ai_status.text())
st._backup()
answers["save"] = str(OUT / "export.json")
st._export()
answers["open"] = str(OUT / "export.json")
n_before = ctx.analytics.summary()["sessions"]
st._import(False)
check(ctx.analytics.summary()["sessions"] == 2 * n_before, "merge import doubles sessions")
st._import(True)
check(ctx.analytics.summary()["sessions"] == n_before, "replace import restores")
answers["open"] = str(bad)
dialogs.clear()
st._import(False)
check(any("Import failed" in str(d[1]) for d in dialogs), "bad import reported")
shot(win, "settings")

# ---------------------------------------------------------------- close mid-session + restart
step("close window during an aim session, restart, data persists")
win.navigate("aim")
aim.select("flick")
QTest.mouseClick(aim.start_btn, Qt.LeftButton)
wait(100)
sessions_before = ctx.analytics.summary()["sessions"]
win.close()
wait(200)
ctx2 = AppContext.create()
check(ctx2.analytics.summary()["sessions"] >= sessions_before, "sessions persist after restart")
check(ctx2.config.get("ui", "my_team")[:2] == ["Jett", "Omen"], "team remembered after restart")
check(ctx2.knowledge.note("map", "haven", "Overview") == "Haven overview note", "notes persist")
win2 = MainWindow(ctx2)
win2.show()
wait(200)
win2.close()

(OUT / "report.json").write_text(json.dumps({"steps": log, "problems": problems,
                                             "dialogs": [str(d) for d in dialogs]}, indent=1))
print("\n=== PROBLEMS ===")
print("\n".join(problems) or "none")

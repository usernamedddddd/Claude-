"""Drives every page offscreen: navigation, an aim session, CRUD through the UI."""
import pytest

pytest.importorskip("PySide6")
from PySide6.QtWidgets import QApplication  # noqa: E402


@pytest.fixture
def win(ctx):
    from app.ui.main_window import MainWindow
    from app.ui.theme import QSS
    app = QApplication.instance() or QApplication([])
    app.setStyleSheet(QSS)
    w = MainWindow(ctx)
    w.resize(1400, 900)
    w.show()
    yield w
    w.close()


def test_every_page_builds_and_refreshes(win):
    from app.ui.main_window import NAV
    for key, _t, _c in NAV:
        win.navigate(key)
        QApplication.processEvents()
        assert win.stack.currentWidget() is win.pages[key]


def test_aim_session_through_ui(win, ctx):
    win.navigate("aim")
    page = win.pages["aim"]
    page.select("flick")
    page.duration.setValue(15)
    page.start()
    arena = page.arena
    s = arena.session
    s.tick(500)
    for _ in range(12):
        t = s.targets[0]
        s.click(t.x, t.y)
    t = s.targets[0]
    s.click(t.x + t.r * 3, t.y)
    arena.stop(emit=True)
    QApplication.processEvents()
    rows = ctx.analytics.sessions()
    assert len(rows) == 1 and rows[0]["hits"] == 12 and rows[0]["shots"] == 13
    assert "Score" in page.res_lbl.text()
    win.navigate("analytics")
    win.navigate("command")
    assert win.pages["command"].table.rowCount() == 1


def test_lineup_strategy_playbook_via_ui(win, ctx):
    win.navigate("lineups", agent="Sova")
    lp = win.pages["lineups"]
    lp.new()
    lp.e["title"].setText("Recon B")
    lp.e["map"].setCurrentText("Bind")
    lp.e["agent"].setCurrentText("Sova")
    lp.e["ability"].setCurrentText("Recon Bolt")
    lp.save()
    assert ctx.lineups.search(agent="Sova")[0]["ability"] == "Recon Bolt"
    lp.e["notes"].setPlainText("edited")
    lp.save()
    assert ctx.lineups.search()[0]["notes"] == "edited"

    win.navigate("strategy")
    sp = win.pages["strategy"]
    sp.new()
    sp.name.setText("Default")
    for (a, p, _r), n in zip(sp.slots, ["Omen", "Sova", "Jett", "Killjoy", "Breach"]):
        a.setCurrentText(n)
        p.setText(n + " player")
    sp._add_step({"timing": "1:20", "agent": "Omen", "ability": "Dark Cover", "target": "Hookah"})
    sp._set_pins([{"x": 0.2, "y": 0.4, "label": "smoke", "kind": "smoke"}])
    sp.save()
    s = ctx.strategies.list()[0]
    assert s["steps"][0]["ability"] == "Dark Cover" and len(s["composition"]) == 5
    assert "Controller" in sp.balance.text()

    win.navigate("playbook")
    pb = win.pages["playbook"]
    pb.new()
    pb.title_ed.setText("Don't dry peek")
    pb.body.setPlainText("wait for util")
    pb.save()
    assert ctx.playbook.list()[0]["title"] == "Don't dry peek"


def test_notes_and_quiz_via_ui(win, ctx):
    win.navigate("maps", select="haven")
    mp = win.pages["maps"]
    assert mp.current == "haven"
    mp.sec_note.setPlainText("C long lurk")
    mp.section.setCurrentIndex(2)          # switching section saves the previous one
    assert ctx.knowledge.note("map", "haven", ctx.knowledge.maps_data["tactical_sections"][0]) == "C long lurk"
    mp.select("bind")                      # switching map must not copy the section text over
    assert ctx.knowledge.note("map", "bind", ctx.knowledge.maps_data["tactical_sections"][2]) == ""

    win.navigate("agents", role="Controller")
    ap = win.pages["agents"]
    assert ap.list.count() == 7
    win.navigate("missions")
    mi = win.pages["missions"]
    mi.next_question("agent")
    mi.answer(mi.question["answer"])
    assert ctx.progression.total_xp() >= 10


def test_coach_page_offline(win, ctx):
    win.navigate("coach")
    cp = win.pages["coach"]
    ans, src = ctx.coach.ask("What should I train today?")
    assert src == "offline"
    cp._append("assistant", ans)


def test_aim_lab_fullscreen_roundtrip(win):
    from PySide6.QtTest import QTest
    win.navigate("aim")
    page = win.pages["aim"]
    arena = page.arena
    page.toggle_fullscreen()
    QTest.qWait(50)
    assert arena.isWindow() and page.fs.active
    page._arena_key("start")                 # Space in full screen starts a run
    assert arena.session is not None
    page.toggle_fullscreen()                 # ignored while running
    assert page.fs.active
    arena.stop(emit=False)
    page._arena_key("exit_fullscreen")
    QTest.qWait(50)
    assert not arena.isWindow() and arena.parentWidget() is not None
    assert not page.fs.active


def _play_finder(page, ctx, fullscreen):
    from PySide6.QtTest import QTest

    from app.aim_engine.session import ShotEvent
    page.rounds.setValue(4)
    page.trials.setValue(1)
    page.fullscreen.setChecked(fullscreen)
    page.start()
    QTest.qWait(400)
    assert page.arena.isWindow() == fullscreen
    f = page.finder
    while not f.done:
        s = page.arena.session
        assert s is not None
        # pretend the player hits more at lower sensitivity
        for _ in range(5 if s.sensitivity < 0.4 else 2):
            s.events.append(ShotEvent(0, 0, 0, .5, .5, True, 300))
        s.now_ms = 10000
        s.finished = True
        page.arena._frame()                  # emits finished -> next trial or round screen
        if page.awaiting_decision:
            page.arena.key_action.emit("continue")
    assert f.estimate < 0.4 and page.apply_btn.isEnabled()
    assert page.table.rowCount() == 4
    page.apply()
    assert ctx.config.get("mouse", "sensitivity") == f.estimate
    assert ctx.config.get("sens_finder", "history")[-1]["sensitivity"] == f.estimate
    page.arena.key_action.emit("exit_fullscreen")
    QTest.qWait(50)
    assert not page.arena.isWindow()


def test_sens_finder_flow(win, ctx):
    win.navigate("sens")
    page = win.pages["sens"]
    page.base.setValue(0.4)
    _play_finder(page, ctx, fullscreen=False)
    page.base.setValue(0.4)
    _play_finder(page, ctx, fullscreen=True)


def test_sens_finder_abort(win):
    from PySide6.QtTest import QTest
    win.navigate("sens")
    page = win.pages["sens"]
    page.fullscreen.setChecked(True)
    page.start()
    QTest.qWait(400)
    page.arena.key_action.emit("abort")
    assert page.finder is None and page.start_btn.isEnabled()
    page.arena.key_action.emit("exit_fullscreen")
    QTest.qWait(50)
    assert not page.arena.isWindow()


def test_playbook_tab_and_comp_to_strategy(win, ctx):
    win.navigate("maps", select="bind")
    mp = win.pages["maps"]
    assert mp.comp_pick.count() >= 3
    assert "Viper" in mp.playbook.toPlainText() and "Attack" in mp.playbook.toPlainText()
    mp._open_comp()
    sp = win.pages["strategy"]
    assert win.stack.currentWidget() is sp
    assert sp.map.currentText() == "Bind"
    assert [a.currentText() for a, _p, _r in sp.slots] == mp.comp_pick.itemData(0)
    sp.save()
    assert ctx.strategies.list()[0]["map"] == "Bind"


def test_team_adapter_in_playbook(win, ctx):
    win.navigate("maps", select="bind")
    mp = win.pages["maps"]
    for cb, name in zip(mp.team, ["Jett", "Brimstone", "Sova", "Cypher", "Raze"]):
        cb.setCurrentText(name)
    text = mp.playbook.toPlainText()
    assert "Your team on Bind" in text and "Closest sourced comp" in text
    assert "Tips your team can run" in text and "Full community playbook" in text
    assert ctx.config.get("ui", "my_team")[:2] == ["Jett", "Brimstone"]  # remembered
    mp.select("haven")
    assert "Your team on Haven" in mp.playbook.toPlainText()  # follows map changes
    mp._save_plan()
    entry = ctx.playbook.list("agent_setup")[0]
    assert entry["map"] == "Haven" and "Closest sourced comp" in entry["body"]
    mp.team[1].setCurrentText("Jett")                        # duplicate is reported, not crashed
    assert "only be picked once" in mp.playbook.toPlainText()
    mp.team[1].setCurrentText("Omen")
    mp._open_team()
    sp = win.pages["strategy"]
    assert [a.currentText() for a, _p, _r in sp.slots][:2] == ["Jett", "Omen"]


def test_lineup_ability_does_not_go_stale_on_agent_change(win, ctx):
    win.navigate("lineups")
    lp = win.pages["lineups"]
    lp.new()
    lp.e["agent"].setCurrentText("Astra")
    lp.e["ability"].setCurrentText("Gravity Well")
    lp.e["agent"].setCurrentText("Sova")
    assert lp.e["ability"].currentText() != "Gravity Well"
    lp.e["title"].setText("t")
    lp.e["map"].setCurrentText("Bind")
    lp.save()
    assert ctx.lineups.search()[0]["ability"] in ("", *[a["name"] for a in ctx.knowledge.abilities("Sova")])
    # an ability that belongs to the new agent is kept
    lp.e["agent"].setCurrentText("Omen")
    lp.e["ability"].setCurrentText("Dark Cover")
    lp.e["agent"].setCurrentText("Omen")
    assert lp.e["ability"].currentText() == "Dark Cover"

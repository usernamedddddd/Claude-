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
    page.select("flick")                     # classic 2D drill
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
    page.test_sc.setCurrentIndex(page.test_sc.findData("w_wide"))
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
    win.navigate("sens")                    # old route now opens the Aim Lab's finder tab
    page = win.pages["aim"].finder
    assert win.pages["aim"].mode_tabs.currentWidget() is page
    page.base.setValue(0.4)
    _play_finder(page, ctx, fullscreen=False)
    page.base.setValue(0.4)
    _play_finder(page, ctx, fullscreen=True)


def test_sens_finder_abort(win):
    from PySide6.QtTest import QTest
    win.navigate("sens")                    # old route now opens the Aim Lab's finder tab
    page = win.pages["aim"].finder
    assert win.pages["aim"].mode_tabs.currentWidget() is page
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


def test_aim_lab_3d_session_pb_and_playlist(win, ctx):
    from PySide6.QtTest import QTest
    win.navigate("aim")
    page = win.pages["aim"]
    page.select("w_grid")
    assert page.arena3d.isVisible() and not page.arena.isVisible()
    assert "cm/360" in page.sens_lbl.text()

    def run(kills, gap):
        page.start()
        s = page.arena3d.session
        assert s is not None and s.scenario.key == "w_grid"
        page.arena3d.countdown_ms = 0
        for i in range(kills):
            s.tick(gap * (i + 1))
            t = s.targets[0]
            s.look((t.yaw - s.view_yaw) / s.deg_per_count, -(t.pitch - s.view_pitch) / s.deg_per_count)
            s.click()
        page.arena3d.stop(emit=True)
        QTest.qWait(20)

    run(4, 600)
    assert "first run" in page.res_lbl.text()
    run(8, 250)
    assert "NEW PERSONAL BEST" in page.res_lbl.text()
    rows = ctx.analytics.sessions(exercise="w_grid")
    assert len(rows) == 2 and '"fov"' in rows[0]["settings_json"]

    # playlist: all 3D scenarios queue up and auto-advance after the break
    page.playlist.setCurrentIndex(2)
    page.start()
    first = page.arena3d.session.scenario.key
    assert len(page.queue) == len(page._playlist_keys()) - 1
    page.arena3d.countdown_ms = 0
    s = page.arena3d.session
    s.tick(100)
    s.fire(True)
    s.click()
    page.arena3d.stop(emit=True)
    assert page._break.isActive() and "Next:" in page.arena3d.message
    page._arena_key("continue")             # Space skips the break
    assert page.arena3d.session.scenario.key != first
    page._arena_key("abort")                # Esc stops the run and the playlist
    assert not page.queue and page.arena3d.session is None
    page.playlist.setCurrentIndex(0)


def test_fullscreen_returns_widget_to_its_nested_slot(win):
    from PySide6.QtTest import QTest
    win.navigate("aim")
    page = win.pages["aim"]
    for key, arena, fs in (("w_grid", page.arena3d, page.fs3d), ("flick", page.arena, page.fs)):
        page.select(key)
        lay_before = arena.parentWidget().layout()
        from app.ui.widgets import _find_slot
        slot_before = _find_slot(lay_before, arena)
        page.toggle_fullscreen()
        QTest.qWait(30)
        assert fs.active and arena.isWindow()
        assert arena.width() >= arena.screen().geometry().width() - 1
        page.toggle_fullscreen()
        QTest.qWait(30)
        assert not arena.isWindow()
        assert _find_slot(arena.parentWidget().layout(), arena) == slot_before


def test_game_sense_drills_save_sessions(win, ctx, tmp_path):
    win.navigate("gamesense")
    gs = win.pages["gamesense"]
    # recon: answer every round perfectly
    gs._recon_start()
    for _ in range(5):
        gs._recon_hide()
        for e in list(gs.recon.enemies):
            gs._recon_click(e, False)
        if gs.recon_round < 5:
            gs._recon_next()
    assert ctx.analytics.sessions(exercise="gs_recon")[0]["accuracy"] == 100
    # smoke: place smokes on the benchmark spots -> at least benchmark coverage
    best, best_cov = gs.smoke.greedy_best()
    for s in best:
        gs._smoke_click(s, False)
    gs._smoke_check()
    row = ctx.analytics.sessions(exercise="gs_smoke")[0]
    assert row["accuracy"] >= best_cov - 0.01
    # prediction: click the true answer each round
    gs._pred_start()
    for _ in range(5):
        gs._pred_click(gs.mover.answer, False)
        gs._pred_reveal()
        if gs.pred_round < 5:
            gs._pred_next()
    assert ctx.analytics.sessions(exercise="gs_predict")[0]["hits"] == 5
    # utility quiz: ten correct answers
    gs._util_start()
    for _ in range(10):
        gs._util_answer(gs.util_qd["answer"])
        if gs.util_n < 10:
            gs._util_next()
    assert ctx.analytics.sessions(exercise="gs_utility")[0]["hits"] == 10
    # sound library + quiz (no audio device needed to score)
    wav = tmp_path / "c.wav"
    wav.write_bytes(b"RIFF....WAVE")
    gs.lib.add(str(wav), "Sova", "Recon Bolt")
    gs._snd_fill()
    assert gs.snd_table.rowCount() == 1
    gs.snd_qd = gs.lib.question(ctx.knowledge)
    gs._snd_answer(gs.snd_qd["answer"])
    assert gs.snd_stats == [1, 1]
    gs.shutdown()


def test_agents_counterplay_and_matchup_notes(win, ctx):
    win.navigate("agents")
    ap = win.pages["agents"]
    ap.show_agent("kayo")
    assert "Abilities that answer utility" in ap.counter.toPlainText()
    ap.vs.setCurrentText("Sova")
    assert "KAY/O vs Sova" in ap.matchup_view.toPlainText()
    ap.matchup_note.setPlainText("Suppress before his drone comes out")
    assert ctx.knowledge.note("matchup", "kayo>sova", "notes") == "Suppress before his drone comes out"
    ap.vs.setCurrentText("Jett")
    assert ap.matchup_note.toPlainText() == ""
    ap.vs.setCurrentText("Sova")
    assert ap.matchup_note.toPlainText().startswith("Suppress")


def test_finder_inside_aim_lab_uses_3d_scenarios_and_feeds_training(win, ctx):
    from app.aim_engine.world import WorldSession
    win.navigate("aim")
    aim = win.pages["aim"]
    assert "sens" not in win.pages and "sens" not in win.buttons
    aim.show_finder()
    f = aim.finder
    f.fullscreen.setChecked(False)
    f.rounds.setValue(4)
    f.trials.setValue(1)
    assert f.test_sc.currentData() == "rotate"
    assert [f.round_scenario(i).key for i in range(4)] == ["w_wide", "w_smooth", "w_micro", "w_wide"]
    f.start()
    f._next_trial()
    s = f.arena.session
    assert isinstance(s, WorldSession) and s.scenario.key == "w_wide"
    # switching to the Train tab aborts the finder and releases the mouse
    aim.mode_tabs.setCurrentIndex(0)
    assert f.finder is None and f.arena.session is None
    # a finished finder result becomes the training sensitivity and FOV
    aim.show_finder()
    f.base.setValue(0.5)
    f.fov.setValue(100)
    f.start()
    while not f.finder.done:
        f.finder.record(1.0)
        if f.finder.round_ready:
            f.finder.decide()
    f._finish()
    f.apply()
    assert aim.mode_tabs.currentIndex() == 0
    assert ctx.config.get("mouse", "sensitivity") == f.finder.estimate
    assert ctx.config.get("mouse", "fov") == 100
    assert str(f.finder.estimate) in aim.sens_lbl.text() and "FOV 100" in aim.sens_lbl.text()


def test_2d_run_survives_layout_change_during_countdown(win):
    win.navigate("aim")
    page = win.pages["aim"]
    page.select("w_grid")
    page.select("flick")        # swaps the 3D arena for the 2D one
    page.start()                # before the layout settles
    s = page.arena.session
    page.arena.resize(page.arena.width() - 40, page.arena.height() - 30)
    assert page.arena.session is s and s.width == page.arena.width()
    assert all(t.r <= t.x <= s.width - t.r for t in s.targets)
    page.arena.stop(emit=False)


def test_setup_wizard_saves_and_warms_up(win, ctx):
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication

    from app.ui.setup_wizard import SetupWizard, run_first_time
    dlg = SetupWizard(ctx.config, win)
    dlg.game.setCurrentText("cs2")
    assert dlg.fov.value() == 106.26
    dlg.dpi.setValue(1600)
    dlg.sens.setValue(1.2)
    assert "cm per 360" in dlg.calc.text()
    dlg.accept()
    m = ctx.config.get("mouse")
    assert (m["game_yaw"], m["dpi"], m["sensitivity"]) == ("cs2", 1600, 1.2)
    assert ctx.config.get("ui", "setup_done") is True

    def accept_dialog():
        for w in QApplication.topLevelWidgets():
            if isinstance(w, SetupWizard) and w.isVisible():
                w.accept()
    QTimer.singleShot(100, accept_dialog)
    run_first_time(win)                      # warm-up checked by default
    aim = win.pages["aim"]
    assert win.stack.currentWidget() is aim and aim.arena3d.session is not None
    assert aim.arena3d.session.scenario.key == "w_grid" and aim.arena3d.session.duration_ms == 30000
    aim.stop()


def _quick_3d_run(page, kills, gap):
    page.start()
    s = page.arena3d.session
    page.arena3d.countdown_ms = 0
    for i in range(kills):
        s.tick(gap * (i + 1))
        t = s.targets[0]
        s.look((t.yaw - s.view_yaw) / s.deg_per_count, -(t.pitch - s.view_pitch) / s.deg_per_count)
        s.click()
    page.arena3d.stop(emit=True)


def test_rank_and_breakdown_in_results(win, ctx):
    win.navigate("aim")
    page = win.pages["aim"]
    page.select("w_wide")
    _quick_3d_run(page, 4, 500)
    assert "Unranked" in page.res_lbl.text() and "Time to kill by flick size" in page.res_lbl.text()
    for _ in range(5):
        _quick_3d_run(page, 4, 500)
    _quick_3d_run(page, 10, 150)               # much faster: beats every earlier run
    assert "Master" in page.res_lbl.text() and "Rank: Master" in page.arena3d.message
    import json
    row = ctx.analytics.sessions(exercise="w_wide", limit=1)[0]
    assert "flick_ttk_by_distance" in json.loads(row["settings_json"])["details"]


def test_custom_3d_scenario_editor_and_files(win, ctx, tmp_path):
    from PySide6.QtWidgets import QFileDialog

    from app.ui.pages.aim_lab import Scenario3DDialog
    win.navigate("aim")
    page = win.pages["aim"]
    page.select("w_smooth")
    dlg = Scenario3DDialog(page, page._spec())
    dlg.name.setText("Slow Track")
    dlg.speed.setValue(12)
    dlg.radius.setValue(2.5)
    sc = dlg.scenario()
    ctx.playbook.save_scenario3d(sc)
    page._fill()
    page.select("c3d:Slow Track")
    assert page._is3d() and page.export_btn.isEnabled() and page.del_btn.isEnabled()
    page.start()
    assert page.arena3d.session.scenario.name == "Slow Track"
    page.stop()
    out = tmp_path / "slow.json"
    orig_save, orig_open = QFileDialog.getSaveFileName, QFileDialog.getOpenFileName
    try:
        QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (str(out), ""))
        page.export_scenario()
        ctx.playbook.delete_scenario("Slow Track")
        page._fill()
        QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (str(out), ""))
        page.import_scenario()
    finally:
        QFileDialog.getSaveFileName, QFileDialog.getOpenFileName = orig_save, orig_open
    assert [s.name for s in ctx.playbook.scenarios3d()] == ["Slow Track"]
    assert page._key() == "c3d:Slow Track"
    dlg.speed.setValue(0)
    dlg.s_min.setValue(4000)
    dlg.s_max.setValue(100)
    import pytest
    with pytest.raises(ValueError):
        dlg.scenario()


def test_finder_progress_survives_closing_and_resumes(win, ctx):
    win.navigate("sens")
    f = win.pages["aim"].finder
    f.fullscreen.setChecked(False)
    f.rounds.setValue(4)
    f.trials.setValue(1)
    f.seconds.setValue(8)
    f.start()
    f.finder.record(10)
    f._save_progress()
    f.finder.record(5)                        # round 1 complete
    f.finder.decide()
    f._save_progress()
    lo, hi = f.finder.lo, f.finder.hi
    f.abort()                                 # like closing mid-test
    assert f.resume_btn.isVisible() and "round 2 of 4" in f.resume_lbl.text()
    saved = ctx.config.get("sens_finder")["in_progress"]
    assert saved["settings"]["seconds"] == 8
    # a fresh window (app restart) offers to resume
    f.seconds.setValue(20)
    f.resume()
    assert f.finder is not None and (f.finder.lo, f.finder.hi) == (lo, hi)
    assert f.seconds.value() == 8 and len(f.finder.history) == 1 and f.table.rowCount() == 1
    f.abort()
    f.discard_saved()
    assert "in_progress" not in ctx.config.get("sens_finder") and not f.resume_btn.isVisible()
    # a corrupted save is discarded with a message, never a crash
    ctx.config.data["sens_finder"]["in_progress"] = {"finder": {"base": "x"}}
    errors = []
    f.error = errors.append                   # the real dialog is modal
    f.resume()
    assert "in_progress" not in ctx.config.get("sens_finder") and "discarded" in errors[0]

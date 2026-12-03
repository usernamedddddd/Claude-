"""Analytics: history charts, heatmaps, reports, comparisons and recording review."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QFileDialog, QGridLayout, QHeaderView, QPushButton,
                               QTableWidget, QTableWidgetItem)

from app.aim_engine.exercises import EXERCISES
from app.aim_engine.world import SCENARIOS, exercise_name
from app.core.tasks import run_async
from app.vision import recording

from ..theme import T
from ..widgets import EmptyHint, Card, Heatmap, Kpi, hbox, label, line_chart, page, plot_series
from .base import Page

METRICS = [("accuracy", "Accuracy %"), ("avg_reaction_ms", "Reaction ms"), ("score", "Score"),
           ("consistency", "Consistency"), ("overshoot_pct", "Overshoot %"),
           ("undershoot_pct", "Undershoot %"), ("tracking_pct", "Time on target %")]


def _fmt(v, unit=""):
    return "—" if v is None else f"{v:.1f}{unit}"


class AnalyticsPage(Page):
    title = "Analytics"
    subtitle = "Every number here is computed from your stored sessions."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        scroll, lay = page("Analytics", "Every number here is computed from your stored sessions.")
        self.root.addWidget(scroll)

        self.ex = QComboBox()
        self.ex.addItem("All exercises", "")
        for s in list(SCENARIOS.values()) + list(EXERCISES.values()):
            self.ex.addItem(s.name + (" (3D)" if s.key in SCENARIOS else ""), s.key)
        self.metric_cb = QComboBox()
        for k, n in METRICS:
            self.metric_cb.addItem(n, k)
        self.days = QComboBox()
        for d in (7, 30, 90, 365):
            self.days.addItem(f"Last {d} days", d)
        self.days.setCurrentIndex(1)
        for w in (self.ex, self.metric_cb, self.days):
            w.currentIndexChanged.connect(self.refresh)
        lay.addLayout(hbox(label("Exercise"), self.ex, label("Metric"), self.metric_cb, self.days, None))

        self.k = {n: Kpi(t) for n, t in (("acc", "Avg accuracy"), ("rt", "Avg reaction"),
                                         ("cons", "Consistency"), ("over", "Overshoot"),
                                         ("under", "Undershoot"), ("track", "Tracking"))}
        lay.addLayout(hbox(*self.k.values()))

        g = QGridLayout()
        g.setSpacing(16)
        lay.addLayout(g)
        c = Card("History")
        self.chart = line_chart()
        c.add(self.chart)
        g.addWidget(c, 0, 0, 1, 2)
        hc = Card("Click heatmap")
        self.heat = Heatmap()
        hc.add(self.heat)
        hc.add(label("Offsets in target radii. Centre = target centre.", "muted", wrap=True))
        g.addWidget(hc, 0, 2)

        rep = Card("Reports")
        self.report_lbl = label("", wrap=True)
        self.report_lbl.setTextFormat(Qt.RichText)
        rep.add(self.report_lbl)
        g.addWidget(rep, 1, 0)
        pr = Card("Personal records")
        self.pr_lbl = label("", wrap=True)
        pr.add(self.pr_lbl)
        g.addWidget(pr, 1, 1)
        recs = Card("Personalized recommendations")
        self.rec_lbl = label("", wrap=True)
        recs.add(self.rec_lbl)
        g.addWidget(recs, 1, 2)

        cmp = Card("Session comparison — select two rows")
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["ID", "When", "Exercise", "Diff", "Accuracy", "Reaction", "Score"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setMinimumHeight(240)
        self.table_empty = EmptyHint(self.table, "No sessions match these filters.")
        self.table.itemSelectionChanged.connect(self._compare)
        cmp.add(self.table)
        self.cmp_lbl = label("", "muted", wrap=True)
        cmp.add(self.cmp_lbl)
        del_btn = QPushButton("Delete selected session(s)")
        del_btn.setObjectName("danger")
        del_btn.clicked.connect(self._delete)
        cmp.add(hbox(None, del_btn))
        g.addWidget(cmp, 2, 0, 1, 3)

        vid = Card("Recording review (offline, optional)")
        vid.add(label("Pick a video file you recorded yourself. AIM.AI reads only that file to "
                      "find the busiest moments for your round review. Needs opencv-python.",
                      "muted", wrap=True))
        self.vid_btn = QPushButton("Analyse a recording…")
        self.vid_btn.clicked.connect(self._analyse_video)
        vid.add(hbox(self.vid_btn, None))
        self.vid_chart = line_chart(y_label="motion")
        self.vid_chart.setMinimumHeight(160)
        vid.add(self.vid_chart)
        self.vid_lbl = label("", wrap=True)
        vid.add(self.vid_lbl)
        g.addWidget(vid, 3, 0, 1, 3)
        lay.addStretch(1)

    def refresh(self):
        a = self.ctx.analytics
        ex, days, metric = self.ex.currentData(), self.days.currentData(), self.metric_cb.currentData()
        s = a.summary(days=days, exercise=ex or None)
        self.k["acc"].set(_fmt(s["avg_accuracy"], "%"), f"{s['sessions']} sessions")
        self.k["rt"].set(_fmt(s["avg_reaction_ms"], " ms"))
        self.k["cons"].set(_fmt(s["avg_consistency"]), "out of 100")
        self.k["over"].set(_fmt(s["avg_overshoot_pct"], "%"), "of shots")
        self.k["under"].set(_fmt(s["avg_undershoot_pct"], "%"), "of shots")
        self.k["track"].set(_fmt(s["avg_tracking_pct"], "%"), "time on target")
        series = a.daily_series(metric, exercise=ex or None, days=days)
        plot_series(self.chart, [d for d, _ in series], [v for _, v in series])
        self.chart.setTitle(dict(METRICS)[metric], color=T["text"])
        self.heat.set_data(a.heatmap(exercise=ex or None, days=days))

        parts = []
        for period in ("week", "month"):
            r = a.report(period)
            cur, ch = r["current"], r["change"]
            arrow = lambda v, inv=False: "" if v is None else (
                f" <span style='color:{T['good'] if (v >= 0) != inv else T['bad']}'>"
                f"({v:+.1f})</span>")
            parts.append(f"<b>{'Weekly' if period == 'week' else 'Monthly'}</b> "
                         f"({r['from']} → {r['to']})<br>"
                         f"Sessions: {cur['sessions']} · {cur['minutes']} min<br>"
                         f"Accuracy: {_fmt(cur['avg_accuracy'], '%')}{arrow(ch['avg_accuracy'])}<br>"
                         f"Reaction: {_fmt(cur['avg_reaction_ms'], ' ms')}{arrow(ch['avg_reaction_ms'], True)}<br>"
                         f"Consistency: {_fmt(cur['avg_consistency'])}{arrow(ch['avg_consistency'])}")
        self.report_lbl.setText("<br><br>".join(parts))

        prs = a.personal_records()
        self.pr_lbl.setText("\n".join(
            f"{exercise_name(k)}: best score {v['best_score']:.0f}, "
            f"best accuracy {v['best_accuracy']:.1f}%"
            + (f", fastest {v['best_reaction_ms']:.0f} ms" if v["best_reaction_ms"] else "")
            for k, v in prs.items()) or "No records yet.")
        self.rec_lbl.setText("\n\n".join("• " + r for r in self.ctx.coach.recommendations()))

        rows = a.sessions(exercise=ex or None, days=days, limit=200)
        self.table.setRowCount(len(rows))
        self.table_empty.sync(len(rows))
        for i, r in enumerate(rows):
            vals = [str(r["id"]), r["started_at"].replace("T", " ")[:16],
                    exercise_name(r["exercise"]),
                    str(r["difficulty"]), f"{r['accuracy']:.1f}%",
                    _fmt(r["avg_reaction_ms"], " ms"), f"{r['score']:.0f}"]
            for j, v in enumerate(vals):
                self.table.setItem(i, j, QTableWidgetItem(v))

    def _selected_ids(self) -> list[int]:
        return sorted({int(self.table.item(i.row(), 0).text()) for i in self.table.selectedIndexes()})

    def _compare(self):
        ids = self._selected_ids()
        if len(ids) != 2:
            self.cmp_lbl.setText("Select exactly two sessions to compare them.")
            return
        c = self.ctx.analytics.compare(*ids)
        self.cmp_lbl.setText(" · ".join(
            f"{k}: {_fmt(v['a'])} → {_fmt(v['b'])}" + (f" ({v['delta']:+.1f})" if v["delta"] is not None else "")
            for k, v in c.items()))

    def _delete(self):
        ids = self._selected_ids()
        if ids and self.confirm(f"Delete {len(ids)} session(s) and their shot data?"):
            for i in ids:
                self.ctx.analytics.delete_session(i)
            self.refresh()

    def _analyse_video(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choose a recording", "",
                                              "Video (*.mp4 *.mkv *.avi *.mov *.webm)")
        if not path:
            return
        self.vid_btn.setEnabled(False)
        self.vid_lbl.setText("Analysing… (runs in the background)")

        def done(r):
            self.vid_btn.setEnabled(True)
            plot_series(self.vid_chart, [f"{t:.0f}s" for t in r["times"]], r["activity"])
            self.vid_lbl.setText(f"Duration {r['duration_s']:.0f}s · busy {r['busy_fraction'] * 100:.0f}% "
                                 f"of the time.\nBusiest moments (s): "
                                 + ", ".join(f"{m:.1f}" for m in r["moments"]))

        def fail(e):
            self.vid_btn.setEnabled(True)
            self.vid_lbl.setText(f"Could not analyse: {e}")

        run_async(lambda: recording.analyse(path), done, fail)

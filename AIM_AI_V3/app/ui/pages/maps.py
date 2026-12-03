"""Map Intelligence: library, Competitive rotation, callouts, tactical notes, annotations."""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFileDialog, QHBoxLayout, QLineEdit,
                               QListWidget, QListWidgetItem, QPlainTextEdit, QPushButton,
                               QSplitter, QTabWidget, QTextBrowser, QVBoxLayout, QWidget)

import html
from urllib.parse import urlparse

from app.maps.knowledge import PLAYBOOK_SECTIONS
from app.strategies.adapter import adapt, to_markdown

from ..theme import ROLE_COLORS, T
from ..widgets import KIND_COLORS, AnnotationCanvas, Card, hbox, label
from .base import Page


def _article(role: str | None) -> str:
    role = role or "different role"
    return ("an " if role[0].lower() in "aeiou" else "a ") + html.escape(role)


class MapsPage(Page):
    title = "Map Intelligence"
    subtitle = "13 maps, the Competitive rotation, sourced community playbooks, your team adapter and notes."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        k = ctx.knowledge
        body = QWidget()
        body.setObjectName("root")
        h = QHBoxLayout(body)
        h.setContentsMargins(16, 16, 16, 16)
        self.root.addWidget(body)
        split = QSplitter()
        h.addWidget(split)

        left = Card("Maps")
        self.search = QLineEdit(placeholderText="Search maps, mechanics, callouts…")
        self.search.textChanged.connect(self._fill)
        self.comp_only = QCheckBox("Competitive rotation only")
        self.comp_only.toggled.connect(self._fill)
        self.list = QListWidget()
        self.list.currentItemChanged.connect(lambda c, _p: c and self.show_map(c.data(Qt.UserRole)))
        left.add(self.search)
        left.add(self.comp_only)
        left.add(self.list)
        left.add(label(k.maps_data["pool_note"], "muted", wrap=True))
        left.setMinimumWidth(220)
        split.addWidget(left)

        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(8, 0, 0, 0)
        self.name = label("", "h1")
        self.badge = label("", "badge")
        rl.addLayout(hbox(self.name, self.badge, None))
        self.tabs = QTabWidget()
        rl.addWidget(self.tabs, 1)
        split.addWidget(right)
        split.setStretchFactor(1, 3)

        # overview
        ov = QWidget()
        ol = QVBoxLayout(ov)
        self.overview = label("", wrap=True)
        self.overview.setTextFormat(Qt.RichText)
        ol.addWidget(self.overview)
        ol.addWidget(label("Your overview notes", "h2"))
        self.ov_note = QPlainTextEdit(placeholderText="Your notes for this map — saved automatically.")
        ol.addWidget(self.ov_note, 1)
        self.tabs.addTab(ov, "Overview")

        # community playbook (web-researched, every item sourced)
        pb = QWidget()
        pl = QVBoxLayout(pb)
        self.comp_pick = QComboBox()
        self.comp_pick.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.comp_pick.setMinimumContentsLength(24)
        to_strat = QPushButton("Open comp in Strategy Builder")
        to_strat.setObjectName("primary")
        to_strat.clicked.connect(self._open_comp)
        pl.addLayout(hbox(label("Comp"), self.comp_pick, None, to_strat))

        # my current team: adapts the playbook below to these agents
        names = [""] + sorted(a["name"] for a in ctx.knowledge.agents.values())
        saved = (ctx.config.get("ui", "my_team") or [])[:5]
        self.team = []
        team_row = hbox(label("My team"), spacing=6)
        for i in range(5):
            cb = QComboBox()
            cb.addItems(names)
            cb.setMinimumWidth(96)
            if i < len(saved):
                cb.setCurrentText(saved[i] or "")
            cb.currentTextChanged.connect(self._team_changed)
            self.team.append(cb)
            team_row.addWidget(cb)
        clear_team = QPushButton("Clear")
        clear_team.clicked.connect(lambda: [cb.setCurrentIndex(0) for cb in self.team])
        save_plan = QPushButton("Save plan")
        save_plan.setToolTip("Save this adapted plan to your Personal Playbook (Agent setups)")
        save_plan.clicked.connect(self._save_plan)
        team_strat = QPushButton("→ Strategy")
        team_strat.setToolTip("Open your team in the Strategy Builder")
        team_strat.clicked.connect(self._open_team)
        team_row.addStretch(1)
        pl.addLayout(team_row)
        pl.addLayout(hbox(None, clear_team, save_plan, team_strat))
        self.playbook = QTextBrowser()
        self.playbook.setOpenExternalLinks(True)
        pl.addWidget(self.playbook, 1)
        self.tabs.addTab(pb, "Playbook")

        # callouts
        co = QWidget()
        cl = QVBoxLayout(co)
        self.callouts = label("", wrap=True)
        self.callouts.setTextFormat(Qt.RichText)
        cl.addWidget(self.callouts)
        cl.addWidget(label("Your callouts / corrections", "h2"))
        self.call_note = QPlainTextEdit(placeholderText="Your own callouts or corrections — saved automatically.")
        cl.addWidget(self.call_note, 1)
        self.tabs.addTab(co, "Callouts")

        # tactical notes per section
        tac = QWidget()
        tl = QVBoxLayout(tac)
        tl.addWidget(label("No tactical guides are bundled: AIM.AI does not invent strategies. "
                           "Write your own per section; notes are stored in your personal database "
                           "and survive knowledge updates.", "muted", wrap=True))
        self.section = QComboBox()
        self.section.addItems(k.maps_data["tactical_sections"])
        self.section.currentTextChanged.connect(self._load_section)
        tl.addLayout(hbox(label("Section"), self.section, None))
        self.sec_note = QPlainTextEdit(placeholderText="Nothing written for this section yet. "
                                                       "Your notes are saved automatically.")
        tl.addWidget(self.sec_note, 1)
        self.tabs.addTab(tac, "Tactics && notes")

        # annotations
        an = QWidget()
        al = QVBoxLayout(an)
        self.kind = QComboBox()
        self.kind.addItems(list(KIND_COLORS))
        img_btn = QPushButton("Load minimap image…")
        img_btn.clicked.connect(self._pick_image)
        clr_btn = QPushButton("Clear image")
        clr_btn.clicked.connect(lambda: self._set_image(None))
        al.addLayout(hbox(label("Pin type"), self.kind, None, img_btn, clr_btn))
        self.canvas = AnnotationCanvas()
        self.kind.currentTextChanged.connect(lambda t: setattr(self.canvas, "kind", t))
        self.canvas.added.connect(self._add_pin)
        self.canvas.removed.connect(self._remove_pin)
        al.addWidget(self.canvas, 1)
        al.addWidget(label("Use a minimap image you have the right to use (e.g. your own "
                           "screenshot). The image path is stored in your settings only.",
                           "muted", wrap=True))
        self.tabs.addTab(an, "Annotations")

        self.current: str | None = None
        self._pins: list[dict] = []
        self._save_timer = QTimer(self, singleShot=True, interval=600)
        self._save_timer.timeout.connect(self._save_notes)
        for ed in (self.ov_note, self.call_note, self.sec_note):
            ed.textChanged.connect(self._save_timer.start)
        self._fill()

    def _fill(self):
        cur = self.current
        self.list.blockSignals(True)
        self.list.clear()
        for m in self.ctx.knowledge.map_list(self.search.text(), self.comp_only.isChecked()):
            it = QListWidgetItem(m["name"] + ("   ●" if m["competitive"] else ""))
            it.setData(Qt.UserRole, m["id"])
            it.setToolTip("In Competitive rotation" if m["competitive"] else "Not in rotation")
            self.list.addItem(it)
        self.list.blockSignals(False)
        self.select(cur or (self.list.item(0).data(Qt.UserRole) if self.list.count() else None))

    def select(self, map_id: str | None):
        if not map_id:
            return
        for i in range(self.list.count()):
            if self.list.item(i).data(Qt.UserRole) == map_id:
                self.list.setCurrentRow(i)
                return
        self.show_map(map_id)

    def show_map(self, map_id: str):
        self._save_notes()
        k = self.ctx.knowledge
        m = k.maps[map_id]
        self.current = map_id
        self.name.setText(m["name"])
        self.badge.setText("COMPETITIVE ROTATION" if m["competitive"] else "MAP LIBRARY")
        self.badge.setObjectName("badgeOk" if m["competitive"] else "badge")
        self.badge.style().unpolish(self.badge)
        self.badge.style().polish(self.badge)
        rel = f"<br><b>Released:</b> {m['released']}" if m.get("released") else ""
        setting = f"<br><b>Setting:</b> {m['setting']}" if m.get("setting") else ""
        self.overview.setText(
            f"<b>Spike sites:</b> {' / '.join(m['sites'])}<br><b>Mechanics:</b> {m['mechanics']}"
            f"{setting}{rel}<br><br><span style='color:#8b9099'>Knowledge snapshot "
            f"{k.maps_data['snapshot_date']} (patch {k.maps_data['patch']}). "
            f"{k.maps_data['attribution']}</span>")
        if m["callouts"]:
            by: dict[str, list[str]] = {}
            for c in m["callouts"]:
                by.setdefault(c["area"], []).append(c["name"])
            self.callouts.setText("<br>".join(f"<b>{a}:</b> {', '.join(v)}" for a, v in by.items())
                                  + "<br><br><span style='color:#8b9099'>Common community callouts; "
                                  "names can differ between teams and after map updates.</span>")
        else:
            self.callouts.setText("<span style='color:#8b9099'>No verified callout list is bundled "
                                  "for this map yet. Add your own below.</span>")
        self._render_playbook(m)
        for ed, sec in ((self.ov_note, "Overview"), (self.call_note, "Callouts")):
            ed.blockSignals(True)
            ed.setPlainText(k.note("map", map_id, sec))
            ed.blockSignals(False)
        self._loaded_section = None  # don't save the old map's section text into this map
        self._load_section(self.section.currentText())
        self.canvas.title = m["name"]
        self._set_image(self.ctx.config.get("map_images", map_id), save=False)
        self._load_pins()

    def _render_playbook(self, m: dict):
        pb = m.get("playbook") or {}
        k = self.ctx.knowledge
        self.comp_pick.clear()

        def src(url):
            host = urlparse(url).netloc.replace("www.", "")
            return f" <a style='color:{T['muted']}' href='{html.escape(url)}'>[{html.escape(host)}]</a>"

        def chip(name):
            a = k.agent_by_name(name)
            col = ROLE_COLORS.get(a["role"], T["text"]) if a else T["text"]
            return f"<span style='color:{col}'><b>{html.escape(name)}</b></span>"

        parts = ["<h3>Team compositions</h3>"]
        for comp in pb.get("comps", []):
            self.comp_pick.addItem(f"{' · '.join(comp['agents'])}  ({comp['label']})", comp["agents"])
            parts.append(f"<p>{' · '.join(chip(a) for a in comp['agents'])}<br>"
                         f"<span style='color:{T['muted']}'>{html.escape(comp['label'])}</span>{src(comp['source'])}</p>")
        if not pb.get("comps"):
            parts.append(f"<p style='color:{T['muted']}'>No sourced comps for this map.</p>")
        for key, title in PLAYBOOK_SECTIONS:
            items = pb.get(key) or []
            if items:
                parts.append(f"<h3>{title}</h3><ul>")
                parts += [f"<li>{html.escape(i['text'])}{src(i['source'])}</li>" for i in items]
                parts.append("</ul>")
        parts.append(f"<p style='color:{T['muted']}'>{html.escape(k.maps_data.get('playbook_note', ''))} "
                     "Your own plans belong in Tactics &amp; notes or the Strategy Builder.</p>")
        adapted = self._adapted_html(m, chip, src)
        self.playbook.setHtml(adapted + "".join(parts))

    def _team_agents(self) -> list[str]:
        return [cb.currentText() for cb in self.team if cb.currentText()]

    def _team_changed(self, *_):
        self.ctx.config.set("ui", "my_team", [cb.currentText() for cb in self.team])
        if self.current:
            self._render_playbook(self.ctx.knowledge.maps[self.current])

    def _adapted_html(self, m: dict, chip, src) -> str:
        team = self._team_agents()
        if not team:
            return (f"<p style='color:{T['muted']}'>Pick your current team above and this playbook "
                    "adapts to it: closest comp, swaps, and which tips your agents can run.</p>")
        try:
            r = adapt(team, m, self.ctx.knowledge.agents)
        except ValueError as exc:
            return f"<p style='color:{T['bad']}'>⚠ {html.escape(str(exc))}</p>"
        out = [f"<h2 style='color:{T['accent_hi']}'>Your team on {html.escape(m['name'])}</h2>",
               "<p>" + " · ".join(chip(a) for a in r["team"]) + "<br>"
               + " · ".join(f"{k}s {v}" for k, v in r["roles"].items()) + "</p>"]
        out += [f"<p style='color:{T['warn']}'>⚠ {html.escape(w)}</p>" for w in r["warnings"]]
        fit = ", ".join(f"{html.escape(a)} ({n}/{len(r['matches'])})" for a, n in r["fit"].items())
        out.append(f"<p><b>Map fit</b> — sourced comps that use each of your agents: {fit}</p>")
        if r["popular_missing"]:
            out.append("<p><b>Popular here, not on your team:</b> " + ", ".join(
                f"{chip(a)} ({n})" for a, n in r["popular_missing"][:4]) + "</p>")
        best = r["best"]
        if best:
            c = best["comp"]
            out.append(f"<h3>Closest sourced comp — {len(best['overlap'])}/5 shared</h3><p>"
                       + " · ".join(chip(a) for a in c["agents"])
                       + f"<br><span style='color:{T['muted']}'>{html.escape(c['label'])}</span>{src(c['source'])}</p>")
            if best["swaps"]:
                out.append("<ul>" + "".join(
                    f"<li>{'Swap <b>' + html.escape(s['replace']) + '</b> → ' if s['replace'] else 'Add '}"
                    f"{chip(s['with'])}"
                    f"{' (same role)' if s['same_role'] else ' (brings ' + _article(s['role']) + ')'}</li>"
                    for s in best["swaps"]) + "</ul>")
            else:
                out.append(f"<p style='color:{T['good']}'>Your team matches this comp exactly.</p>")
        for title, key, col in (("Tips your team can run", "tips_for_team", T["good"]),
                                ("General tips", "tips_general", T["text"]),
                                ("Needs agents you don't have", "tips_need_other_agents", T["muted"])):
            items = r[key]
            if items:
                out.append(f"<h3 style='color:{col}'>{title}</h3><ul>")
                out += [f"<li><span style='color:{T['muted']}'>[{i['section']}]</span> "
                        f"{html.escape(i['text'])}{src(i['source'])}</li>" for i in items]
                out.append("</ul>")
        out.append("<hr><h2>Full community playbook</h2>")
        return "".join(out)

    def _save_plan(self):
        if not self.current or not self._team_agents():
            return self.error("Pick your team first.")
        m = self.ctx.knowledge.maps[self.current]
        try:
            r = adapt(self._team_agents(), m, self.ctx.knowledge.agents)
        except ValueError as exc:
            return self.error(str(exc))
        self.ctx.playbook.create("agent_setup", f"{m['name']} plan: {', '.join(r['team'])}",
                                 to_markdown(r, m["name"]), map=m["name"], tags="team plan")
        self.notify("Team plan saved to your Personal Playbook (Agent setups)")

    def _open_team(self):
        team = self._team_agents()
        if self.current and team:
            self.go("strategy", prefill={"map": self.ctx.knowledge.maps[self.current]["name"],
                                         "agents": team, "label": "my current team"})

    def _open_comp(self):
        comp = self.comp_pick.currentData()
        if comp and self.current:
            self.go("strategy", prefill={"map": self.ctx.knowledge.maps[self.current]["name"],
                                         "agents": comp, "label": self.comp_pick.currentText()})

    def _load_section(self, sec: str):
        if not self.current:
            return
        if getattr(self, "_loaded_section", None):
            self._save_notes()  # persist the section we are leaving
        self.sec_note.blockSignals(True)
        self.sec_note.setPlainText(self.ctx.knowledge.note("map", self.current, sec))
        self.sec_note.blockSignals(False)
        self._loaded_section = sec

    def _save_notes(self):
        if not self.current:
            return
        k = self.ctx.knowledge
        k.set_note("map", self.current, "Overview", self.ov_note.toPlainText())
        k.set_note("map", self.current, "Callouts", self.call_note.toPlainText())
        sec = getattr(self, "_loaded_section", None)
        if sec:
            k.set_note("map", self.current, sec, self.sec_note.toPlainText())

    def _load_pins(self):
        self._pins = self.ctx.knowledge.annotations(self.current)
        self.canvas.set_pins(self._pins)

    def _add_pin(self, x, y, text, kind):
        self.ctx.knowledge.add_annotation(self.current, x, y, text, kind)
        self._load_pins()

    def _remove_pin(self, idx):
        self.ctx.knowledge.delete_annotation(self._pins[idx]["id"])
        self._load_pins()

    def _pick_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Minimap image", "", "Images (*.png *.jpg *.jpeg *.webp *.bmp)")
        if path:
            self._set_image(path)

    def _set_image(self, path, save=True):
        if save and self.current:
            imgs = dict(self.ctx.config.get("map_images") or {})
            if path:
                imgs[self.current] = path
            else:
                imgs.pop(self.current, None)
            self.ctx.config.data["map_images"] = imgs
            self.ctx.config.save()
        self.canvas.set_image(path)

    def hideEvent(self, ev):
        self._save_notes()
        super().hideEvent(ev)

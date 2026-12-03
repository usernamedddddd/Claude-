"""Agent encyclopedia: roster by role, abilities, user tactical notes, linked lineups."""
from __future__ import annotations

import html

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QButtonGroup, QComboBox, QHBoxLayout, QLineEdit, QListWidget,
                               QListWidgetItem, QPlainTextEdit, QPushButton, QSplitter,
                               QTabWidget, QTextBrowser, QVBoxLayout, QWidget)

from app.agents.counterplay import ANSWERS, answering_abilities, counterplay, matchup, matchup_ref
from app.maps.knowledge import AGENT_SECTIONS, ROLES

from ..theme import ROLE_COLORS, T
from ..widgets import Card, hbox, label
from .base import Page


FLAG_LABELS = {"affects_allies": "affects allies", "affects_enemies": "affects enemies",
               "deployable": "deployable", "recoverable": "recoverable",
               "requires_line_of_sight": "needs line of sight", "can_pass_through_walls": "passes through walls"}


def _flags(ab: dict) -> str:
    """Only flags the description states; 'unknown' ones are left out."""
    return " · ".join(t for f, t in FLAG_LABELS.items() if ab.get(f) is True)


class AgentsPage(Page):
    title = "Agents"
    subtitle = "30 agents: abilities, counterplay, matchups and your notes. Unverified values say UNKNOWN."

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

        left = Card(f"Agents · roster snapshot {k.agents_data['snapshot_date']}")
        self.search = QLineEdit(placeholderText="Search agents or abilities…")
        self.search.textChanged.connect(self._fill)
        left.add(self.search)
        self.role_group = QButtonGroup(self)
        self.role_group.setExclusive(True)
        roles = hbox(spacing=4)
        for r in ("All",) + ROLES:
            b = QPushButton(r if r == "All" else r[:4] + ".")
            b.setToolTip(r)
            b.setCheckable(True)
            b.setProperty("role", None if r == "All" else r)
            self.role_group.addButton(b)
            roles.addWidget(b)
            if r == "All":
                b.setChecked(True)
        self.role_group.buttonClicked.connect(lambda _b: self._fill())
        left.add(roles)
        self.list = QListWidget()
        self.list.currentItemChanged.connect(lambda c, _p: c and self.show_agent(c.data(Qt.UserRole)))
        left.add(self.list)
        left.setMinimumWidth(270)
        split.addWidget(left)

        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(8, 0, 0, 0)
        self.name = label("", "h1")
        self.role = label("", "badge")
        self.verif = label("", "badgeOk")
        rl.addLayout(hbox(self.name, self.role, self.verif, None))
        self.tabs = QTabWidget()
        rl.addWidget(self.tabs, 1)
        split.addWidget(right)
        split.setStretchFactor(1, 3)

        ab = QWidget()
        al = QVBoxLayout(ab)
        self.abilities = label("", wrap=True)
        self.abilities.setTextFormat(Qt.RichText)
        self.abilities.setOpenExternalLinks(True)
        self.abilities.setTextInteractionFlags(Qt.TextBrowserInteraction)
        al.addWidget(self.abilities)
        al.addStretch(1)
        self.tabs.addTab(ab, "Abilities")

        tac = QWidget()
        tl = QVBoxLayout(tac)
        tl.addWidget(label("Tactical sections are yours to write — AIM.AI does not invent "
                           "strategies. Notes survive knowledge updates.", "muted", wrap=True))
        self.section = QComboBox()
        self.section.addItems(AGENT_SECTIONS)
        self.section.currentTextChanged.connect(self._load_section)
        tl.addLayout(hbox(label("Section"), self.section, None))
        self.note = QPlainTextEdit(placeholderText="Nothing written for this section yet. Saved automatically.")
        tl.addWidget(self.note, 1)
        self.tabs.addTab(tac, "Tactics && notes")

        lu = QWidget()
        ll = QVBoxLayout(lu)
        self.lineups = QListWidget()
        ll.addWidget(self.lineups, 1)
        open_btn = QPushButton("Open Lineup Laboratory for this agent")
        open_btn.clicked.connect(lambda: self.go("lineups", agent=self.ctx.knowledge.agents[self.current]["name"]))
        ll.addLayout(hbox(None, open_btn))
        self.tabs.addTab(lu, "Lineups")

        gl = QWidget()
        gll = QVBoxLayout(gl)
        glossary = label("<br>".join(
            f"<b>{html.escape(e['name'])}</b> — {html.escape(e['description'])}"
            for e in ctx.knowledge.status_effects), wrap=True)
        glossary.setTextFormat(Qt.RichText)
        gll.addWidget(glossary)
        gll.addStretch(1)
        self.tabs.addTab(gl, "Status effects")

        cp = QWidget()
        cpl = QVBoxLayout(cp)
        self.counter = QTextBrowser()
        self.counter.setOpenExternalLinks(True)
        cpl.addWidget(self.counter)
        self.tabs.addTab(cp, "Counterplay")

        mu = QWidget()
        mul = QVBoxLayout(mu)
        self.vs = QComboBox()
        self.vs.addItems(sorted(a["name"] for a in ctx.knowledge.agents.values()))
        self.vs.currentTextChanged.connect(lambda _t: self._render_matchup())
        mul.addLayout(hbox(label("You play this agent vs"), self.vs, None))
        self.matchup_view = QTextBrowser()
        mul.addWidget(self.matchup_view, 2)
        mul.addWidget(label("Your matchup notes (saved per pair)", "h2"))
        self.matchup_note = QPlainTextEdit(placeholderText="What works in this matchup? Saved per pair.")
        self.matchup_note.textChanged.connect(self._save_matchup)
        mul.addWidget(self.matchup_note, 1)
        self.tabs.addTab(mu, "Matchups")

        self.current: str | None = None
        self._section: str | None = None
        self._timer = QTimer(self, singleShot=True, interval=600)
        self._timer.timeout.connect(self._save)
        self.note.textChanged.connect(self._timer.start)
        self._fill()

    def set_role(self, role: str | None):
        for b in self.role_group.buttons():
            if b.property("role") == role:
                b.setChecked(True)
        self._fill()

    def _fill(self):
        role = self.role_group.checkedButton().property("role") if self.role_group.checkedButton() else None
        self.list.blockSignals(True)
        self.list.clear()
        for a in self.ctx.knowledge.agent_list(self.search.text(), role):
            it = QListWidgetItem(f"{a['name']}")
            it.setData(Qt.UserRole, a["id"])
            it.setForeground(Qt.white)
            it.setToolTip(a["role"])
            self.list.addItem(it)
        self.list.blockSignals(False)
        if self.list.count():
            ids = [self.list.item(i).data(Qt.UserRole) for i in range(self.list.count())]
            self.list.setCurrentRow(ids.index(self.current) if self.current in ids else 0)

    def show_agent(self, agent_id: str):
        self._save()
        k = self.ctx.knowledge
        a = k.agents[agent_id]
        self.current = agent_id
        self.name.setText(a["name"])
        self.role.setText(a["role"].upper())
        self.role.setStyleSheet(f"color: {ROLE_COLORS[a['role']]};")
        v = a["verification"]
        self.verif.setText("NAMES CROSS-CHECKED" if v["status"] == "names_cross_checked" else "DISPUTED – VERIFY")
        self.verif.setObjectName("badgeOk" if v["status"] == "names_cross_checked" else "badgeWarn")
        self.verif.style().unpolish(self.verif)
        self.verif.style().polish(self.verif)
        rows = [f"<p style='color:{T['muted']}'>{' · '.join(html.escape(t) for t in a.get('tags', []))}</p>"]
        for ab in a["abilities"]:
            known = ab["cost"] not in (None, "unknown")
            cost = ("free" if ab["cost"] == 0 else f"{ab['cost']} credits") if known else "cost UNKNOWN"
            if ab["slot"] == "ultimate":
                cost = f"{ab['ult_points']} ult points" if ab.get("ult_points") not in (None, "unknown") \
                    else "ult points UNKNOWN"
            if ab["slot"] == "passive":
                cost = "no cost"
            elif ab.get("cost_source"):
                url = ab["cost_source"].split(" ")[0]
                cost += f" <a style='color:{T['muted']}' href='{html.escape(url)}'>[source]</a>"
            rows.append(
                f"<p><span style='background:{T['accent_dim']};color:{T['accent_hi']};padding:2px 6px;'>"
                f"&nbsp;{html.escape(ab['key'])}&nbsp;</span>&nbsp;&nbsp;<b style='font-size:15px'>"
                f"{html.escape(ab['name'])}</b> <span style='color:{T['muted']}'>· {ab['slot']} · {cost}</span>"
                f"<br>{html.escape(ab['description'])}"
                + (f"<br><span style='color:{T['info']}'>{' · '.join(html.escape(t) for t in ab['tactical_tags'])}</span>"
                   if ab["tactical_tags"] else "")
                + "".join(f"<br><span style='color:{T['muted']}'>{label_}</span>"
                          for label_ in [_flags(ab)] if label_)
                + (f"<br><span style='color:{T['warn']}'>⚠ {html.escape(ab['notes'])}</span>" if ab["notes"] else "")
                + "</p>")
        if a.get("patch_notes"):
            rows.append(f"<p style='color:{T['warn']}'>{html.escape(a['patch_notes'])}</p>")
        rows.append(f"<p style='color:{T['muted']}'>{html.escape(v['note'])}<br>Verified "
                    f"{a['last_verified_date']} · patch {a['patch_version_verified']} · "
                    f"<a style='color:{T['muted']}' href='{html.escape(a['source_url'])}'>official page</a>. "
                    f"{html.escape(k.agents_data['flag_rule'])} {html.escape(k.agents_data['attribution'])}</p>")
        self.abilities.setText("".join(rows))
        self._section = None
        self._load_section(self.section.currentText())
        self._render_counterplay(a)
        self._render_matchup()
        self.lineups.clear()
        for l in self.ctx.lineups.search(agent=a["name"]):
            self.lineups.addItem(f"{'★ ' if l['favorite'] else ''}{l['title']} · {l['map']} · {l['side']}")
        if not self.lineups.count():
            self.lineups.addItem("No lineups saved for this agent yet.")

    def _render_counterplay(self, a: dict):
        k = self.ctx.knowledge
        rows = [f"<p style='color:{T['muted']}'>Derived from this agent's ability tags and the status "
                "glossary: general ways to play around each effect, not exact game numbers.</p>"]
        for item in counterplay(a, k.agents):
            rows.append(f"<h3>{html.escape(item['key'])} · {html.escape(item['ability'])}</h3><ul>")
            rows += [f"<li><b>{html.escape(t)}</b>: {html.escape(tip)}</li>" for t, tip in item["tips"]]
            rows.append("</ul>")
        ans = answering_abilities(k.agents, exclude=a["id"])
        if ans:
            rows.append("<h3>Abilities that answer utility in general</h3>")
            for tag, lst in ans.items():
                rows.append(f"<p><b>{html.escape(ANSWERS[tag])}:</b> {html.escape(', '.join(lst))}</p>")
        self.counter.setHtml("".join(rows))

    def _render_matchup(self):
        if not self.current:
            return
        k = self.ctx.knowledge
        a, b = k.agents[self.current], k.agent_by_name(self.vs.currentText())
        if not b:
            return
        m = matchup(a, b)
        out = [f"<h2>{html.escape(a['name'])} vs {html.escape(b['name'])}</h2>",
               f"<p style='color:{T['muted']}'>Derived from ability tags; add what you learn below.</p>"]
        for title, key in ((f"{a['name']} can answer", "a_answers_b"), (f"{b['name']} can answer", "b_answers_a")):
            if m[key]:
                out.append(f"<h3>{html.escape(title)}</h3><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in m[key]) + "</ul>")
        if m["play_around_b"]:
            out.append(f"<h3>Playing around {html.escape(b['name'])}</h3><ul>" + "".join(
                f"<li><b>{html.escape(t)}</b>: {html.escape(tip)}</li>" for t, tip in m["play_around_b"]) + "</ul>")
        self.matchup_view.setHtml("".join(out))
        self.matchup_note.blockSignals(True)
        self.matchup_note.setPlainText(k.note("matchup", matchup_ref(a["id"], b["id"]), "notes"))
        self.matchup_note.blockSignals(False)

    def _save_matchup(self):
        b = self.ctx.knowledge.agent_by_name(self.vs.currentText())
        if self.current and b:
            self.ctx.knowledge.set_note("matchup", matchup_ref(self.current, b["id"]), "notes",
                                        self.matchup_note.toPlainText())

    def _load_section(self, sec: str):
        if not self.current:
            return
        if self._section:
            self._save()
        self.note.blockSignals(True)
        self.note.setPlainText(self.ctx.knowledge.note("agent", self.current, sec))
        self.note.blockSignals(False)
        self._section = sec

    def _save(self):
        if self.current and self._section:
            self.ctx.knowledge.set_note("agent", self.current, self._section, self.note.toPlainText())

    def hideEvent(self, ev):
        self._save()
        super().hideEvent(ev)

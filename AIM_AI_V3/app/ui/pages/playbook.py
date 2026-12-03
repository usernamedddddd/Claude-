"""Personal Playbook: notes, reviews, mistakes, lessons, routines and favourite lineups."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QFormLayout, QHBoxLayout, QLineEdit, QListWidget,
                               QListWidgetItem, QPlainTextEdit, QPushButton, QSplitter,
                               QWidget)

from app.playbook.repo import CATEGORIES

from ..widgets import EmptyHint, Card, hbox, label
from .base import Page

FAV_LINEUPS = "__fav_lineups__"


class PlaybookPage(Page):
    title = "Personal Playbook"
    subtitle = "Personal notes, reviews and plans — kept separate from the bundled game knowledge."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        body = QWidget()
        body.setObjectName("root")
        h = QHBoxLayout(body)
        h.setContentsMargins(16, 16, 16, 16)
        self.root.addWidget(body)
        split = QSplitter()
        h.addWidget(split)

        cats = Card("Playbook")
        self.cats = QListWidget()
        for key, name in [("", "All entries"), (FAV_LINEUPS, "★ Favourite lineups")] + list(CATEGORIES.items()):
            it = QListWidgetItem(name)
            it.setData(Qt.UserRole, key)
            self.cats.addItem(it)
        self.cats.setCurrentRow(0)
        self.cats.currentRowChanged.connect(lambda _r: self.refresh())
        cats.add(self.cats)
        cats.setMaximumWidth(240)
        split.addWidget(cats)

        mid = Card()
        self.q = QLineEdit(placeholderText="Search titles, text, tags…")
        self.q.textChanged.connect(self.refresh)
        mid.add(self.q)
        self.list = QListWidget()
        self.list_empty = EmptyHint(self.list, "")
        self.list.currentItemChanged.connect(lambda c, _p: c and self.load(c.data(Qt.UserRole)))
        mid.add(self.list)
        new = QPushButton("New entry")
        new.setObjectName("primary")
        new.clicked.connect(self.new)
        mid.add(hbox(new, None))
        split.addWidget(mid)

        ed = Card("Entry")
        f = QFormLayout()
        self.title_ed = QLineEdit()
        self.cat = QComboBox()
        for key, name in CATEGORIES.items():
            self.cat.addItem(name, key)
        self.map = QComboBox()
        self.map.addItems([""] + [m["name"] for m in ctx.knowledge.map_list()])
        self.agent = QComboBox()
        self.agent.addItems([""] + sorted(a["name"] for a in ctx.knowledge.agents.values()))
        self.tags = QLineEdit(placeholderText="comma, separated, tags")
        f.addRow("Title", self.title_ed)
        f.addRow("Category", self.cat)
        f.addRow("Map", self.map)
        f.addRow("Agent", self.agent)
        f.addRow("Tags", self.tags)
        ed.add(f)
        self.body = QPlainTextEdit(placeholderText="Write your note, review or plan here…")
        ed.add(self.body)
        self.status = label("New entry", "muted")
        save = QPushButton("Save")
        save.setObjectName("primary")
        save.clicked.connect(self.save)
        fav = QPushButton("★ Pin")
        fav.clicked.connect(self.toggle_fav)
        dele = QPushButton("Delete")
        dele.setObjectName("danger")
        dele.clicked.connect(self.delete)
        ed.add(hbox(self.status, None, dele, fav, save))
        split.addWidget(ed)
        split.setStretchFactor(2, 2)
        self.current: int | None = None
        self._entries: dict[int, dict] = {}

    def refresh(self):
        cat = self.cats.currentItem().data(Qt.UserRole) if self.cats.currentItem() else ""
        self.list.blockSignals(True)
        self.list.clear()
        if cat == FAV_LINEUPS:
            for l in self.ctx.lineups.search(text=self.q.text(), favorites_only=True):
                it = QListWidgetItem(f"★ {l['title']}\n{l['map']} · {l['agent']} · {l['side']}")
                it.setData(Qt.UserRole, -l["id"])  # negative = lineup id
                self.list.addItem(it)
        else:
            self._entries = {e["id"]: e for e in self.ctx.playbook.list(cat, self.q.text())}
            for e in self._entries.values():
                it = QListWidgetItem(f"{'★ ' if e['favorite'] else ''}{e['title']}\n"
                                     f"{CATEGORIES[e['category']]} · {e['updated_at'][:10]}")
                it.setData(Qt.UserRole, e["id"])
                self.list.addItem(it)
        self.list.blockSignals(False)
        self.list_empty.sync(self.list.count(), "No favourite lineups yet. Star one in the Lineup Lab."
                             if cat == FAV_LINEUPS else "Nothing here yet.\nPress New entry to write one.")

    def load(self, eid: int):
        if eid < 0:  # favourite lineup: open it in the Lineup Laboratory
            self.go("lineups", lineup=-eid)
            return
        e = self._entries.get(eid)
        if not e:
            return
        self.current = eid
        self.title_ed.setText(e["title"])
        self.cat.setCurrentIndex(self.cat.findData(e["category"]))
        self.map.setCurrentText(e["map"])
        self.agent.setCurrentText(e["agent"])
        self.tags.setText(e["tags"])
        self.body.setPlainText(e["body"])
        self.status.setText(f"Editing · updated {e['updated_at'].replace('T', ' ')}")

    def new(self):
        self.current = None
        self.list.clearSelection()
        cat = self.cats.currentItem().data(Qt.UserRole) if self.cats.currentItem() else ""
        if cat in CATEGORIES:
            self.cat.setCurrentIndex(self.cat.findData(cat))
        for w in (self.title_ed, self.tags, self.body):
            w.clear()
        self.map.setCurrentIndex(0)
        self.agent.setCurrentIndex(0)
        self.status.setText("New entry")
        self.title_ed.setFocus()

    def save(self):
        fields = dict(category=self.cat.currentData(), title=self.title_ed.text(),
                      body=self.body.toPlainText(), map=self.map.currentText(),
                      agent=self.agent.currentText(), tags=self.tags.text())
        try:
            if self.current:
                self.ctx.playbook.update(self.current, **fields)
            else:
                self.current = self.ctx.playbook.create(**fields)
        except ValueError as exc:
            return self.error(str(exc))
        self.notify("Playbook entry saved")
        cur = self.current
        self.refresh()
        self._select(cur)

    def _select(self, eid):
        for i in range(self.list.count()):
            if self.list.item(i).data(Qt.UserRole) == eid:
                self.list.setCurrentRow(i)

    def toggle_fav(self):
        if self.current and self.current in self._entries:
            self.ctx.playbook.update(self.current, favorite=int(not self._entries[self.current]["favorite"]))
            cur = self.current
            self.refresh()
            self._select(cur)

    def delete(self):
        if self.current and self.confirm("Delete this entry?"):
            self.ctx.playbook.delete(self.current)
            self.new()
            self.refresh()

"""Lineup Laboratory: search/filter, create, edit, delete, favourite, practise."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFileDialog, QFormLayout, QGridLayout,
                               QHeaderView, QLineEdit, QListWidget, QPlainTextEdit,
                               QPushButton, QScrollArea, QSpinBox, QSplitter, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from app.lineups.repo import ABILITY_TYPES, CATEGORIES, SIDES

from ..widgets import EmptyHint, Card, hbox, label
from .base import Page


def _combo(items, any_label="Any"):
    c = QComboBox()
    if any_label is not None:
        c.addItem(any_label, "")
    for it in items:
        c.addItem(it, it)
    return c


class LineupsPage(Page):
    title = "Lineup Laboratory"
    subtitle = "Your own lineup library. Nothing is preloaded — every lineup is written by you, with your source."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        k = ctx.knowledge
        maps = [m["name"] for m in k.map_list()]
        agents = [a["name"] for a in sorted(k.agents.values(), key=lambda a: a["name"])]
        body = QWidget()
        body.setObjectName("root")
        v = QVBoxLayout(body)
        v.setContentsMargins(20, 20, 20, 20)
        self.root.addWidget(body)

        f = Card()
        grid = QGridLayout()
        f.add(grid)
        self.q = QLineEdit(placeholderText="Search title, ability, notes, landing…")
        self.f_map, self.f_agent = _combo(maps), _combo(agents)
        self.f_side, self.f_site = _combo(SIDES), QLineEdit(placeholderText="Site (A/B/C)")
        self.f_type, self.f_cat = _combo(ABILITY_TYPES), _combo(CATEGORIES)
        self.f_diff = _combo([str(i) for i in range(1, 6)])
        self.f_fav = QCheckBox("Favourites only")
        for i, (t, w) in enumerate([("Search", self.q), ("Map", self.f_map), ("Agent", self.f_agent),
                                    ("Side", self.f_side), ("Site", self.f_site), ("Ability type", self.f_type),
                                    ("Category", self.f_cat), ("Difficulty", self.f_diff)]):
            grid.addWidget(label(t, "muted"), (i // 4) * 2, i % 4)
            grid.addWidget(w, (i // 4) * 2 + 1, i % 4)
            sig = getattr(w, "currentIndexChanged", None) or w.textChanged
            sig.connect(self.refresh)
        self.f_fav.toggled.connect(self.refresh)
        clear = QPushButton("Clear filters")
        clear.clicked.connect(self.clear_filters)
        f.add(hbox(self.f_fav, None, clear))
        v.addWidget(f)

        split = QSplitter()
        v.addWidget(split, 1)
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["★", "Title", "Map", "Agent", "Side", "Site", "Category"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setMinimumSectionSize(64)  # readable headers on small windows
        # Fixed, not ResizeToContents: that re-measures every row on each setItem (slow with many lineups).
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 28)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self._load_selected)
        self.table_empty = EmptyHint(self.table, "")
        split.addWidget(self.table)

        ed = QWidget()
        el = QVBoxLayout(ed)
        el.setContentsMargins(8, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        form_w = QWidget()
        form_w.setObjectName("root")
        form = QFormLayout(form_w)
        self.e = {
            "title": QLineEdit(), "map": _combo(maps, None), "agent": _combo(agents, None),
            "side": _combo(SIDES, None), "site": QLineEdit(), "ability": QComboBox(),
            "ability_type": _combo(ABILITY_TYPES, None), "category": _combo(CATEGORIES, None),
            "difficulty": QSpinBox(minimum=1, maximum=5, value=3),
            "standing": QPlainTextEdit(), "crosshair": QPlainTextEdit(), "throw": QPlainTextEdit(),
            "charge": QLineEdit(), "bounce": QLineEdit(), "landing": QPlainTextEdit(),
            "expected_result": QPlainTextEdit(), "notes": QPlainTextEdit(), "source": QLineEdit(),
        }
        self.e["ability"].setEditable(True)
        self.e["agent"].currentTextChanged.connect(self._fill_abilities)
        for key in ("standing", "crosshair", "throw", "landing", "expected_result", "notes"):
            self.e[key].setFixedHeight(64)
        names = {"title": "Title *", "map": "Map *", "agent": "Agent *", "ability_type": "Ability type",
                 "standing": "Standing location", "crosshair": "Crosshair reference",
                 "throw": "Throw instructions", "charge": "Charge", "bounce": "Bounces",
                 "landing": "Landing location", "expected_result": "Expected result",
                 "notes": "Personal notes", "source": "Source attribution"}
        for k_, w in self.e.items():
            form.addRow(names.get(k_, k_.replace("_", " ").capitalize()), w)
        self.images = QListWidget()
        self.images.setFixedHeight(70)
        self.images.currentTextChanged.connect(self._preview)
        add_img = QPushButton("Add image…")
        add_img.clicked.connect(self._add_image)
        rm_img = QPushButton("Remove image")
        rm_img.clicked.connect(lambda: self.images.takeItem(self.images.currentRow()))
        form.addRow("Images", self.images)
        form.addRow("", hbox(add_img, rm_img, None))
        self.preview = label()
        self.preview.setFixedHeight(140)
        self.preview.setAlignment(Qt.AlignCenter)
        form.addRow("", self.preview)
        self.videos = QPlainTextEdit(placeholderText="One video link or reference per line")
        self.videos.setFixedHeight(56)
        form.addRow("Video references", self.videos)
        scroll.setWidget(form_w)
        el.addWidget(scroll, 1)
        self.status = label("New lineup", "muted")
        new = QPushButton("New")
        new.clicked.connect(self.new)
        save = QPushButton("Save")
        save.setObjectName("primary")
        save.clicked.connect(self.save)
        fav = QPushButton("★ Favourite")
        fav.clicked.connect(self.toggle_fav)
        prac = QPushButton("Practised ✔")
        prac.clicked.connect(self.practised)
        dele = QPushButton("Delete")
        dele.setObjectName("danger")
        dele.clicked.connect(self.delete)
        el.addLayout(hbox(self.status, None, new, fav, prac, dele, save))
        split.addWidget(ed)
        split.setStretchFactor(0, 1)
        split.setStretchFactor(1, 1)
        self.current: int | None = None
        self._rows: list[dict] = []
        self._fill_abilities(self.e["agent"].currentText())

    # ---- filters ----------------------------------------------------------
    def clear_filters(self):
        for w in (self.f_map, self.f_agent, self.f_side, self.f_type, self.f_cat, self.f_diff):
            w.setCurrentIndex(0)
        self.q.clear()
        self.f_site.clear()
        self.f_fav.setChecked(False)

    def set_filter(self, agent: str | None = None, map: str | None = None):
        if agent:
            self.f_agent.setCurrentText(agent)
        if map:
            self.f_map.setCurrentText(map)

    def refresh(self):
        self._rows = self.ctx.lineups.search(
            text=self.q.text(), map=self.f_map.currentData(), agent=self.f_agent.currentData(),
            side=self.f_side.currentData(), site=self.f_site.text().strip(),
            ability_type=self.f_type.currentData(), category=self.f_cat.currentData(),
            difficulty=int(self.f_diff.currentData()) if self.f_diff.currentData() else None,
            favorites_only=self.f_fav.isChecked())
        self.table.blockSignals(True)
        self.table.setRowCount(len(self._rows))
        total = self.ctx.db.one("SELECT COUNT(*) AS c FROM lineups")["c"]
        self.table_empty.sync(len(self._rows), "No lineups match these filters." if total else
                              "No lineups yet — nothing is preloaded.\nFill in the editor on the right "
                              "and press Save to add your first one.")
        for i, r in enumerate(self._rows):
            for j, v in enumerate(["★" if r["favorite"] else "", r["title"], r["map"], r["agent"],
                                   r["side"], r["site"], r["category"]]):
                self.table.setItem(i, j, QTableWidgetItem(v))
        self.table.blockSignals(False)

    # ---- editor -----------------------------------------------------------
    def _fill_abilities(self, agent: str):
        cb = self.e["ability"]
        cur = cb.currentText()
        names = [ab["name"] for ab in self.ctx.knowledge.abilities(agent) if ab["slot"] != "passive"]
        cb.clear()
        cb.addItems(names)
        # keep the text only if it belongs to the new agent; never carry another agent's ability over
        cb.setCurrentText(cur) if cur in names else cb.setCurrentIndex(-1)

    def _load_selected(self):
        rows = {i.row() for i in self.table.selectedIndexes()}
        if rows:
            self.load(self._rows[rows.pop()]["id"])

    def load(self, lid: int):
        l = self.ctx.lineups.get(lid)
        if not l:
            return
        self.current = lid
        for k_, w in self.e.items():
            val = l.get(k_, "")
            if isinstance(w, QComboBox):
                w.setCurrentText(str(val))
            elif isinstance(w, QSpinBox):
                w.setValue(int(val))
            elif isinstance(w, QPlainTextEdit):
                w.setPlainText(val)
            else:
                w.setText(val)
        self.e["ability"].setCurrentText(l["ability"])
        self.images.clear()
        self.images.addItems(l["images"])
        self.videos.setPlainText("\n".join(l["videos"]))
        self.status.setText(f"Editing #{lid} · practised {l['practiced_count']}×"
                            + (" · ★ favourite" if l["favorite"] else ""))

    def new(self):
        self.current = None
        self.table.clearSelection()
        for w in self.e.values():
            if isinstance(w, (QLineEdit, QPlainTextEdit)):
                w.clear()
        self.e["difficulty"].setValue(3)
        self.images.clear()
        self.videos.clear()
        self.preview.clear()
        self.status.setText("New lineup")

    def _data(self) -> dict:
        d = {}
        for k_, w in self.e.items():
            if isinstance(w, QComboBox):
                d[k_] = w.currentText()
            elif isinstance(w, QSpinBox):
                d[k_] = w.value()
            elif isinstance(w, QPlainTextEdit):
                d[k_] = w.toPlainText()
            else:
                d[k_] = w.text()
        d["images"] = [self.images.item(i).text() for i in range(self.images.count())]
        d["videos"] = self.videos.toPlainText().splitlines()
        return d

    def save(self):
        try:
            if self.current:
                self.ctx.lineups.update(self.current, self._data())
            else:
                self.current = self.ctx.lineups.create(self._data())
                for m in self.ctx.progression.on_lineup():
                    self.notify(f"Mission complete: {m}")
        except ValueError as exc:
            return self.error(str(exc))
        self.notify("Lineup saved")
        lid = self.current
        self.refresh()
        self.load(lid)

    def delete(self):
        if self.current and self.confirm("Delete this lineup?"):
            self.ctx.lineups.delete(self.current)
            self.new()
            self.refresh()

    def toggle_fav(self):
        if self.current:
            l = self.ctx.lineups.get(self.current)
            self.ctx.lineups.set_favorite(self.current, not l["favorite"])
            lid = self.current
            self.refresh()
            self.load(lid)

    def practised(self):
        if self.current:
            self.ctx.lineups.mark_practiced(self.current)
            for m in self.ctx.progression.on_lineup():
                self.notify(f"Mission complete: {m}")
            self.load(self.current)

    def _add_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Lineup image", "", "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif)")
        if path:
            try:
                self.images.addItem(self.ctx.lineups.attach_image(path))
            except ValueError as exc:
                self.error(str(exc))

    def _preview(self, path: str):
        pix = QPixmap(path) if path else QPixmap()
        self.preview.setPixmap(pix.scaled(260, 140, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                               if not pix.isNull() else QPixmap())

"""Strategy Builder: compositions, player assignments, utility sequencing, annotations."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QFileDialog, QFormLayout, QGridLayout, QHeaderView,
                               QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem,
                               QPlainTextEdit, QPushButton, QSplitter, QTableWidget,
                               QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget)

from app.strategies.repo import KINDS, SIDES, composition_warnings, role_balance

from ..theme import ROLE_COLORS
from ..widgets import EmptyHint, KIND_COLORS, AnnotationCanvas, Card, hbox, label
from .base import Page

STEP_COLS = ["Timing", "Player", "Agent", "Ability", "Target / purpose"]


class StrategyPage(Page):
    title = "Strategy Builder"
    subtitle = "Compositions, roles, utility sequences and annotations. Export as Markdown or JSON."

    def __init__(self, ctx, window=None):
        super().__init__(ctx, window)
        k = ctx.knowledge
        self.agent_names = [""] + sorted(a["name"] for a in k.agents.values())
        body = QWidget()
        body.setObjectName("root")
        h = QHBoxLayout(body)
        h.setContentsMargins(16, 16, 16, 16)
        self.root.addWidget(body)
        split = QSplitter()
        h.addWidget(split)

        left = Card("Saved strategies")
        self.filter_map = QComboBox()
        self.filter_map.addItem("All maps", "")
        for m in k.map_list():
            self.filter_map.addItem(m["name"], m["name"])
        self.filter_map.currentIndexChanged.connect(self.refresh)
        left.add(self.filter_map)
        self.list = QListWidget()
        self.list_empty = EmptyHint(self.list, "No strategies yet.\nPress New strategy, or open a comp "
                                               "from a map playbook.")
        self.list.currentItemChanged.connect(lambda c, _p: c and self.load(c.data(Qt.UserRole)))
        left.add(self.list)
        new = QPushButton("New strategy")
        new.setObjectName("primary")
        new.clicked.connect(self.new)
        imp = QPushButton("Import…")
        imp.clicked.connect(self.import_file)
        left.add(hbox(new, imp))
        left.setMinimumWidth(240)
        split.addWidget(left)

        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(8, 0, 0, 0)
        top = QFormLayout()
        self.name = QLineEdit(placeholderText="e.g. B split with double flash")
        self.map = QComboBox()
        self.map.addItems([m["name"] for m in k.map_list()])
        self.side = QComboBox()
        self.side.addItems(SIDES)
        self.kind = QComboBox()
        self.kind.addItems(KINDS)
        top.addRow("Name", self.name)
        top.addRow("Map", hbox(self.map, label("Side"), self.side, label("Type"), self.kind))
        rl.addLayout(top)

        tabs = QTabWidget()
        rl.addWidget(tabs, 1)

        comp = QWidget()
        cl = QVBoxLayout(comp)
        grid = QGridLayout()
        self.slots = []
        for i in range(5):
            a = QComboBox()
            a.addItems(self.agent_names)
            a.setMinimumWidth(170)
            a.currentTextChanged.connect(self._update_balance)
            p = QLineEdit(placeholderText="Player")
            r = QLineEdit(placeholderText="Job (entry, anchor, lurk…)")
            grid.addWidget(label(f"Slot {i + 1}", "muted"), i, 0)
            grid.addWidget(a, i, 1)
            grid.addWidget(p, i, 2)
            grid.addWidget(r, i, 3)
            self.slots.append((a, p, r))
        cl.addLayout(grid)
        self.balance = label("", wrap=True)
        self.balance.setTextFormat(Qt.RichText)
        cl.addWidget(self.balance)
        cl.addStretch(1)
        tabs.addTab(comp, "Composition && roles")

        seq = QWidget()
        sl = QVBoxLayout(seq)
        self.steps = QTableWidget(0, len(STEP_COLS))
        self.steps.setHorizontalHeaderLabels(STEP_COLS)
        self.steps.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.steps.verticalHeader().setVisible(True)
        sl.addWidget(self.steps, 1)
        add = QPushButton("Add step")
        add.clicked.connect(lambda: self._add_step({}))
        rm = QPushButton("Remove step")
        rm.clicked.connect(lambda: self.steps.removeRow(self.steps.currentRow()))
        up = QPushButton("▲")
        up.clicked.connect(lambda: self._move(-1))
        dn = QPushButton("▼")
        dn.clicked.connect(lambda: self._move(1))
        sl.addLayout(hbox(add, rm, up, dn, None))
        tabs.addTab(seq, "Utility sequence")

        ann = QWidget()
        al = QVBoxLayout(ann)
        self.pin_kind = QComboBox()
        self.pin_kind.addItems(list(KIND_COLORS))
        clear = QPushButton("Clear pins")
        clear.clicked.connect(lambda: self._set_pins([]))
        al.addLayout(hbox(label("Pin type"), self.pin_kind, None, clear))
        self.canvas = AnnotationCanvas()
        self.pin_kind.currentTextChanged.connect(lambda t: setattr(self.canvas, "kind", t))
        self.canvas.added.connect(lambda x, y, t, kd: self._set_pins(self.pins + [{"x": x, "y": y, "label": t, "kind": kd}]))
        self.canvas.removed.connect(lambda i: self._set_pins(self.pins[:i] + self.pins[i + 1:]))
        self.map.currentTextChanged.connect(self._map_changed)
        al.addWidget(self.canvas, 1)
        tabs.addTab(ann, "Annotations")

        self.notes = QPlainTextEdit(placeholderText="Calls, timings, fallbacks…")
        tabs.addTab(self.notes, "Notes")

        self.status = label("New strategy", "muted")
        save = QPushButton("Save")
        save.setObjectName("primary")
        save.clicked.connect(self.save)
        exp = QPushButton("Export…")
        exp.clicked.connect(self.export)
        dele = QPushButton("Delete")
        dele.setObjectName("danger")
        dele.clicked.connect(self.delete)
        rl.addLayout(hbox(self.status, None, dele, exp, save))
        split.addWidget(right)
        split.setStretchFactor(1, 3)

        self.current: int | None = None
        self.pins: list[dict] = []
        self._map_changed(self.map.currentText())
        self._update_balance()

    # ---- helpers ----------------------------------------------------------
    def _composition(self) -> list[dict]:
        return [{"agent": a.currentText(), "player": p.text().strip(), "role_note": r.text().strip()}
                for a, p, r in self.slots]

    def _update_balance(self, *_):
        agents = self.ctx.knowledge.agents
        comp = self._composition()
        counts = role_balance(comp, agents)
        parts = [f"<span style='color:{ROLE_COLORS[r]}'>{r}s: <b>{n}</b></span>" for r, n in counts.items()]
        warn = composition_warnings(comp, agents)
        picked = [c["agent"] for c in comp if c["agent"]]
        if len(picked) != len(set(picked)):
            warn.insert(0, "The same agent is picked twice.")
        self.balance.setText(" &nbsp;·&nbsp; ".join(parts) + "".join(
            f"<br><span style='color:#f5a524'>⚠ {w}</span>" for w in warn))

    def _abilities_for(self, agent: str) -> list[str]:
        return [ab["name"] for ab in self.ctx.knowledge.abilities(agent)]

    def _add_step(self, st: dict):
        r = self.steps.rowCount()
        self.steps.insertRow(r)
        self.steps.setItem(r, 0, QTableWidgetItem(st.get("timing", "")))
        self.steps.setItem(r, 1, QTableWidgetItem(st.get("player", "")))
        agent = QComboBox()
        agent.addItems(self.agent_names)
        agent.setCurrentText(st.get("agent", ""))
        ability = QComboBox()
        ability.setEditable(True)
        agent.currentTextChanged.connect(lambda t, cb=ability: (cb.clear(), cb.addItems(self._abilities_for(t))))
        ability.addItems(self._abilities_for(agent.currentText()))
        ability.setCurrentText(st.get("ability", ""))
        self.steps.setCellWidget(r, 2, agent)
        self.steps.setCellWidget(r, 3, ability)
        self.steps.setItem(r, 4, QTableWidgetItem(st.get("target", "")))

    def _steps(self) -> list[dict]:
        out = []
        for r in range(self.steps.rowCount()):
            txt = lambda c: (self.steps.item(r, c).text() if self.steps.item(r, c) else "")
            out.append({"timing": txt(0), "player": txt(1),
                        "agent": self.steps.cellWidget(r, 2).currentText(),
                        "ability": self.steps.cellWidget(r, 3).currentText(), "target": txt(4)})
        return out

    def _move(self, d: int):
        r = self.steps.currentRow()
        steps = self._steps()
        if r < 0 or not 0 <= r + d < len(steps):
            return
        steps[r], steps[r + d] = steps[r + d], steps[r]
        self._load_steps(steps)
        self.steps.selectRow(r + d)

    def _load_steps(self, steps):
        self.steps.setRowCount(0)
        for st in steps:
            self._add_step(st)

    def _set_pins(self, pins):
        self.pins = pins
        self.canvas.set_pins(pins)

    def _map_changed(self, name: str):
        m = self.ctx.knowledge.map_by_name(name)
        if m:
            self.canvas.title = m["name"]
            self.canvas.set_image(self.ctx.config.get("map_images", m["id"]))

    # ---- CRUD -------------------------------------------------------------
    def refresh(self):
        self.list.blockSignals(True)
        self.list.clear()
        for s in self.ctx.strategies.list(map=self.filter_map.currentData()):
            it = QListWidgetItem(f"{s['name']}\n{s['map']} · {s['side']} · {s['kind']}")
            it.setData(Qt.UserRole, s["id"])
            self.list.addItem(it)
            if s["id"] == self.current:
                self.list.setCurrentItem(it)
        self.list.blockSignals(False)
        self.list_empty.sync(self.list.count())

    def new(self):
        self.current = None
        self.name.clear()
        for a, p, r in self.slots:
            a.setCurrentIndex(0)
            p.clear()
            r.clear()
        self.steps.setRowCount(0)
        self._set_pins([])
        self.notes.clear()
        self.status.setText("New strategy")
        self.list.clearSelection()

    def prefill(self, map_name: str, agents: list[str], label: str = ""):
        """Start a new strategy from a playbook comp (not saved until the user saves)."""
        self.new()
        self.map.setCurrentText(map_name)
        for (a, _p, _r), name in zip(self.slots, agents):
            a.setCurrentText(name)
        self.name.setText(f"{map_name} – {'/'.join(agents)}")
        self.notes.setPlainText(f"Comp from the community playbook: {label}")
        self.status.setText("New strategy from playbook comp — not saved yet")

    def load(self, sid: int):
        s = self.ctx.strategies.get(sid)
        if not s:
            return
        self.current = sid
        self.name.setText(s["name"])
        self.map.setCurrentText(s["map"])
        self.side.setCurrentText(s["side"])
        self.kind.setCurrentText(s["kind"])
        for i, (a, p, r) in enumerate(self.slots):
            slot = s["composition"][i] if i < len(s["composition"]) else {}
            a.setCurrentText(slot.get("agent", ""))
            p.setText(slot.get("player", ""))
            r.setText(slot.get("role_note", ""))
        self._load_steps(s["steps"])
        self._set_pins(s["annotations"])
        self.notes.setPlainText(s["notes"])
        self.status.setText(f"Editing #{sid} · updated {s['updated_at'].replace('T', ' ')}")

    def _data(self) -> dict:
        return {"name": self.name.text(), "map": self.map.currentText(), "side": self.side.currentText(),
                "kind": self.kind.currentText(), "composition": self._composition(),
                "steps": self._steps(), "annotations": self.pins, "notes": self.notes.toPlainText()}

    def save(self):
        try:
            if self.current:
                self.ctx.strategies.update(self.current, self._data())
            else:
                self.current = self.ctx.strategies.create(self._data())
                self.ctx.progression.on_strategy()
        except ValueError as exc:
            return self.error(str(exc))
        self.notify("Strategy saved")
        self.refresh()
        self.load(self.current)

    def delete(self):
        if self.current and self.confirm("Delete this strategy?"):
            self.ctx.strategies.delete(self.current)
            self.new()
            self.refresh()

    def export(self):
        if not self.current:
            return self.error("Save the strategy first.")
        path, _ = QFileDialog.getSaveFileName(self, "Export strategy", f"{self.name.text() or 'strategy'}.md",
                                              "Markdown (*.md);;AIM.AI strategy (*.json)")
        if path:
            self.ctx.strategies.export(self.current, Path(path))
            self.notify(f"Exported to {path}")

    def import_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import strategy", "", "AIM.AI strategy (*.json)")
        if path:
            try:
                self.current = self.ctx.strategies.import_file(Path(path))
            except (ValueError, KeyError, OSError) as exc:
                return self.error(f"Import failed: {exc}")
            self.refresh()
            self.load(self.current)

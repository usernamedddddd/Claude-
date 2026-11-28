"""A tiny text game showing how to wire cheatkit into a game.

Run it with ``cheatkit-demo`` (or ``python -m cheatkit.demo``) and type ``help``.
Lines starting with ``!`` are treated as key presses for cheat codes, e.g.
``!up up down down`` or ``!iddqd``.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from .codes import CheatCodeDetector
from .console import CheatConsole, CheatError


@dataclass
class Player:
    hp: int = 100
    max_hp: int = 100
    gold: int = 0
    level: int = 1
    x: float = 0.0
    y: float = 0.0
    inventory: Counter = field(default_factory=Counter)


class DemoGame:
    ITEMS = {"potion", "sword", "shield", "key", "bomb"}

    def __init__(self, cheats_enabled: bool = True) -> None:
        self.player = Player()
        self.console = CheatConsole(enabled=cheats_enabled)
        self.codes = CheatCodeDetector(timeout=10)
        self._setup_cheats()

    # The game itself respects the toggles:
    def take_damage(self, amount: int) -> str:
        if self.console.is_on("god"):
            return "You are invulnerable."
        self.player.hp = max(0, self.player.hp - amount)
        return f"Ouch! HP {self.player.hp}/{self.player.max_hp}"

    def _setup_cheats(self) -> None:
        c, p = self.console, self.player
        c.toggle("god", help="Invulnerability")
        c.toggle("noclip", help="Walk through walls")

        @c.command(help="Add an item", aliases=("gi",))
        def give(item: str, amount: int = 1) -> str:
            item = item.lower()
            if item not in self.ITEMS:
                raise CheatError(f"no such item {item!r}. items: {', '.join(sorted(self.ITEMS))}")
            p.inventory[item] += amount
            return f"Gave {amount} x {item}"

        @c.command(help="Set gold")
        def gold(amount: int) -> str:
            p.gold = amount
            return f"Gold = {amount}"

        @c.command(help="Restore full HP")
        def heal() -> str:
            p.hp = p.max_hp
            return f"HP {p.hp}/{p.max_hp}"

        @c.command(help="Set level")
        def setlevel(level: int) -> str:
            if level < 1:
                raise CheatError("level must be >= 1")
            p.level, p.max_hp = level, 100 + 10 * (level - 1)
            p.hp = p.max_hp
            return f"Level {level}"

        @c.command(help="Move to a position", aliases=("tp",))
        def teleport(x: float, y: float) -> str:
            p.x, p.y = x, y
            return f"Teleported to ({x}, {y})"

        @c.command(help="Deal damage to yourself (to test god mode)")
        def hurt(amount: int = 10) -> str:
            return self.take_damage(amount)

        @c.command(help="Show player state")
        def status() -> str:
            inv = ", ".join(f"{k} x{v}" for k, v in sorted(p.inventory.items())) or "empty"
            flags = " ".join(k for k, v in c.toggles.items() if v) or "none"
            return (
                f"Lv {p.level}  HP {p.hp}/{p.max_hp}  Gold {p.gold}  Pos ({p.x}, {p.y})\n"
                f"Inventory: {inv}\nCheats on: {flags}"
            )

        self.codes.add("iddqd", lambda: c.execute("god on"), name="iddqd")
        self.codes.add(
            ["up", "up", "down", "down", "left", "right", "left", "right"],
            lambda: c.run_script("gold 99999; give potion 10"),
            name="konami",
        )


def main() -> None:
    game = DemoGame()
    print("cheatkit demo. Type 'help' for commands, '!keys' for cheat codes, 'quit' to exit.")
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line in {"quit", "exit"}:
            break
        if line.startswith("!"):
            raw = line[1:].split()
            keys = raw if len(raw) > 1 else list(raw[0] if raw else "")
            for key in keys:
                for name in game.codes.feed(key):
                    print(f"*** Cheat code '{name}' activated! ***")
            continue
        result = game.console.execute(line)
        if result.message:
            print(result.message)


if __name__ == "__main__":
    main()

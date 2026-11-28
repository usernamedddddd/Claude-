import pytest

from cheatkit import CheatCodeDetector, CheatConsole
from cheatkit.demo import DemoGame


def test_typed_arguments_and_defaults():
    c = CheatConsole()
    got = {}

    @c.command(help="give")
    def give(item: str, amount: int = 1, fast: bool = False):
        got.update(item=item, amount=amount, fast=fast)

    assert c.execute("give potion 5 on").ok
    assert got == {"item": "potion", "amount": 5, "fast": True}
    assert c.execute("give sword").ok
    assert got["amount"] == 1


def test_errors_are_reported_not_raised():
    c = CheatConsole()

    @c.command()
    def gold(amount: int):
        return amount

    @c.command()
    def boom():
        raise RuntimeError("kaput")

    assert "expected int" in c.execute("gold lots").message
    assert "missing argument" in c.execute("gold").message
    assert "too many" in c.execute("gold 1 2").message
    assert "unknown command" in c.execute("gol").message
    assert "did you mean: gold" in c.execute("gol").message
    assert "kaput" in c.execute("boom").message


def test_toggles_aliases_and_disabled_console():
    c = CheatConsole()
    c.toggle("god")
    assert not c.is_on("god")
    c.execute("god")
    assert c.is_on("god")
    c.execute("god off")
    assert not c.is_on("god")

    c.register(lambda: "hi", name="hello", aliases=("hey",))
    assert c.execute("hey").message == "hi"

    c.execute("god on")
    c.enabled = False
    assert not c.is_on("god")
    assert not c.execute("hello").ok


def test_run_script_and_history():
    c = CheatConsole()
    c.toggle("god")
    c.toggle("noclip")
    results = c.run_script("god on; noclip on  # both\n\n# nothing here")
    assert [r.ok for r in results] == [True, True]
    assert c.history == ["god on", "noclip on"]


def test_duplicate_command_rejected():
    c = CheatConsole()
    c.register(lambda: None, name="x")
    with pytest.raises(ValueError):
        c.register(lambda: None, name="x")


def test_cheat_code_sequence_and_timeout():
    now = [0.0]
    d = CheatCodeDetector(timeout=1.0, clock=lambda: now[0])
    hits = []
    d.add(["up", "up", "down"], lambda: hits.append("ud"), name="ud")
    d.add("abc", lambda: hits.append("abc"))

    for k in ["left", "UP", "up", "down"]:
        now[0] += 0.5
        d.feed(k)
    assert hits == ["ud"]

    d.feed("a")
    now[0] += 5  # too slow: buffer resets
    d.feed("b")
    d.feed("c")
    assert hits == ["ud"]
    for k in "abc":
        d.feed(k)
    assert hits == ["ud", "abc"]


def test_demo_game_god_mode_and_codes():
    g = DemoGame()
    g.console.execute("hurt 30")
    assert g.player.hp == 70
    for k in "iddqd":
        g.codes.feed(k)
    g.console.execute("hurt 30")
    assert g.player.hp == 70
    for k in ["up", "up", "down", "down", "left", "right", "left", "right"]:
        g.codes.feed(k)
    assert g.player.gold == 99999 and g.player.inventory["potion"] == 10
    assert g.console.execute("tp 3 4.5").ok and (g.player.x, g.player.y) == (3, 4.5)
    assert not g.console.execute("give laser").ok

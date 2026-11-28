# cheatkit: developer cheats for your own game

A small, dependency-free Python toolkit for adding **debug cheats to a game you are
building**: god mode, item spawning, teleporting, stat editing and secret cheat codes.
Use it to test faster, or ship cheat codes as a fun feature.

> It is meant for your own games. It does not touch other programs' memory and does not
> bypass anti-cheat systems.

## Features

- **`CheatConsole`**: register functions as commands. Arguments are parsed from the
  command line using type hints (`int`, `float`, `bool` on/off, `str`, `*args`).
  It also has aliases, `help`, `history`, tab-completion candidates (`complete()`),
  "did you mean" suggestions, scripts (`run_script("god on; gold 500")`) and
  execute listeners for logging.
- **Toggles**: `console.toggle("god")`, then check `console.is_on("god")` in your game loop.
- **Safe by default**: an exception inside a cheat becomes an error message, so it
  can't crash the game. Set `enabled=False` in release builds to turn every cheat off.
- **`CheatCodeDetector`**: secret key sequences (`"iddqd"`, or a list such as
  `["up", "up", "down", "down"]`) with a timeout between key presses.

## Quick start

```bash
cd cheatkit
pip install -e '.[dev]'
cheatkit-demo          # interactive demo game
pytest
```

```python
from cheatkit import CheatConsole, CheatCodeDetector

console = CheatConsole(enabled=DEBUG_BUILD)
console.toggle("god", help="Invulnerability")

@console.command(help="Add an item", aliases=("gi",))
def give(item: str, amount: int = 1):
    player.inventory[item] += amount
    return f"Gave {amount} x {item}"

console.execute("give potion 5")      # -> CommandResult(ok=True, message="Gave 5 x potion")

codes = CheatCodeDetector()
codes.add("iddqd", lambda: console.execute("god on"))
# in your input handler:
codes.feed(key_name)
```

### Hooking it into a game engine

- **pygame**: open a text box on the backtick key and pass the line to
  `console.execute()` when Enter is pressed. Call `codes.feed(pygame.key.name(event.key))`
  on every `KEYDOWN`.
- **Any engine with Python scripting**: the console only needs strings in and
  `CommandResult` out, so it works with any UI.

## Demo session

```
> help
> give potion 3
> tp 10 20
> hurt 30          # HP drops
> !iddqd           # cheat code: god mode
> hurt 30          # "You are invulnerable."
> !up up down down left right left right
> status
```

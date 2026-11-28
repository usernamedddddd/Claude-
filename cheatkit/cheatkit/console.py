"""A command console for in-game developer cheats.

Register plain Python functions as commands; arguments are parsed from the
typed command line using the function's type annotations::

    console = CheatConsole()

    @console.command("give", help="Add an item to the inventory")
    def give(item: str, amount: int = 1) -> str:
        player.inventory[item] += amount
        return f"Gave {amount} x {item}"

    console.execute("give potion 5")

Toggles (``god``, ``noclip``...) are boolean flags the game reads every frame.
The whole console can be switched off for release builds with ``enabled=False``.
"""

from __future__ import annotations

import inspect
import shlex
from dataclasses import dataclass, field
import types
from typing import Any, Callable, Union, get_args, get_origin, get_type_hints

_TRUE = {"1", "true", "on", "yes", "y"}
_FALSE = {"0", "false", "off", "no", "n"}


class CheatError(Exception):
    """Raised for a bad command line: unknown command, wrong arguments..."""


@dataclass
class CommandResult:
    ok: bool
    message: str
    value: Any = None


@dataclass
class _Command:
    name: str
    func: Callable[..., Any]
    help: str
    aliases: tuple[str, ...] = ()
    hints: dict[str, Any] = field(default_factory=dict)

    @property
    def usage(self) -> str:
        parts = [self.name]
        for p in inspect.signature(self.func).parameters.values():
            if p.kind is p.VAR_POSITIONAL:
                parts.append(f"[{p.name}...]")
            elif p.default is p.empty:
                parts.append(f"<{p.name}>")
            elif p.default in (None, ""):
                parts.append(f"[{p.name}]")
            else:
                parts.append(f"[{p.name}={p.default}]")
        return " ".join(parts)


def _unwrap_optional(kind: Any) -> Any:
    """Turn ``X | None`` / ``Optional[X]`` into ``X``."""
    if get_origin(kind) in (Union, types.UnionType):
        args = [a for a in get_args(kind) if a is not type(None)]
        if len(args) == 1:
            return args[0]
    return kind


def _convert(raw: str, kind: Any, name: str) -> Any:
    kind = _unwrap_optional(kind)
    if kind is inspect.Parameter.empty or kind is str or kind is Any:
        return raw
    if kind is bool:
        low = raw.lower()
        if low in _TRUE:
            return True
        if low in _FALSE:
            return False
        raise CheatError(f"{name}: expected on/off, got {raw!r}")
    try:
        return kind(raw)
    except (TypeError, ValueError):
        type_name = getattr(kind, "__name__", str(kind))
        raise CheatError(f"{name}: expected {type_name}, got {raw!r}") from None


class CheatConsole:
    def __init__(self, enabled: bool = True, history_size: int = 100) -> None:
        self.enabled = enabled
        self.history: list[str] = []
        self._history_size = history_size
        self._commands: dict[str, _Command] = {}
        self._aliases: dict[str, str] = {}
        self.toggles: dict[str, bool] = {}
        self._listeners: list[Callable[[str, CommandResult], None]] = []
        self._register_builtins()

    # ----------------------------------------------------------- registration
    def command(
        self, name: str | None = None, *, help: str = "", aliases: tuple[str, ...] = ()
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator that registers ``func`` as a console command."""

        def deco(func: Callable[..., Any]) -> Callable[..., Any]:
            self.register(func, name=name, help=help, aliases=aliases)
            return func

        return deco

    def register(
        self,
        func: Callable[..., Any],
        *,
        name: str | None = None,
        help: str = "",
        aliases: tuple[str, ...] = (),
    ) -> None:
        cmd_name = (name or func.__name__).lower()
        if cmd_name in self._commands or cmd_name in self._aliases:
            raise ValueError(f"command {cmd_name!r} already registered")
        try:
            hints = get_type_hints(func)
        except Exception:
            hints = {}
        doc = help or (inspect.getdoc(func) or "").split("\n")[0]
        self._commands[cmd_name] = _Command(cmd_name, func, doc, tuple(aliases), hints)
        for alias in aliases:
            self._aliases[alias.lower()] = cmd_name

    def toggle(self, name: str, default: bool = False, help: str = "") -> None:
        """Register a boolean cheat flag, switchable with ``<name> [on|off]``."""
        key = name.lower()
        self.toggles[key] = default

        def _flip(state: bool | None = None) -> str:
            self.toggles[key] = (not self.toggles[key]) if state is None else state
            return f"{key} {'ON' if self.toggles[key] else 'OFF'}"

        self.register(_flip, name=key, help=help or f"Toggle {key}")

    def is_on(self, name: str) -> bool:
        return self.enabled and self.toggles.get(name.lower(), False)

    def on_execute(self, listener: Callable[[str, CommandResult], None]) -> None:
        """Call ``listener(line, result)`` after every command, e.g. for logging."""
        self._listeners.append(listener)

    # -------------------------------------------------------------- execution
    def execute(self, line: str) -> CommandResult:
        line = line.strip()
        if not line:
            return CommandResult(True, "")
        if not self.enabled:
            return CommandResult(False, "Cheats are disabled")
        self.history.append(line)
        del self.history[: -self._history_size]
        try:
            result = self._run(line)
        except CheatError as exc:
            result = CommandResult(False, str(exc))
        except Exception as exc:  # a cheat crashing must not crash the game
            result = CommandResult(False, f"error: {type(exc).__name__}: {exc}")
        for listener in self._listeners:
            listener(line, result)
        return result

    def run_script(self, text: str) -> list[CommandResult]:
        """Run several commands, one per line or separated by ';'. '#' starts a comment."""
        results = []
        for raw in text.splitlines():
            raw = raw.split("#", 1)[0]
            for part in raw.split(";"):
                if part.strip():
                    results.append(self.execute(part))
        return results

    def _run(self, line: str) -> CommandResult:
        try:
            tokens = shlex.split(line)
        except ValueError as exc:
            raise CheatError(f"parse error: {exc}") from None
        name, args = tokens[0].lower(), tokens[1:]
        cmd = self._commands.get(self._aliases.get(name, name))
        if cmd is None:
            suggestions = self.complete(name)
            hint = f" (did you mean: {', '.join(suggestions)}?)" if suggestions else ""
            raise CheatError(f"unknown command {name!r}{hint}")
        call_args = self._bind(cmd, args)
        value = cmd.func(*call_args)
        message = "" if value is None else str(value)
        return CommandResult(True, message or "ok", value)

    def _bind(self, cmd: _Command, args: list[str]) -> list[Any]:
        params = list(inspect.signature(cmd.func).parameters.values())
        out: list[Any] = []
        i = 0
        for p in params:
            kind = cmd.hints.get(p.name, p.annotation)
            if p.kind is p.VAR_POSITIONAL:
                out.extend(_convert(a, kind, p.name) for a in args[i:])
                i = len(args)
                break
            if i < len(args):
                out.append(_convert(args[i], kind, p.name))
                i += 1
            elif p.default is p.empty:
                raise CheatError(f"missing argument <{p.name}>. usage: {cmd.usage}")
            else:
                out.append(p.default)
        if i < len(args):
            raise CheatError(f"too many arguments. usage: {cmd.usage}")
        return out

    # ---------------------------------------------------------------- helpers
    def complete(self, prefix: str) -> list[str]:
        prefix = prefix.lower()
        names = set(self._commands) | set(self._aliases)
        return sorted(n for n in names if n.startswith(prefix))

    @property
    def commands(self) -> list[str]:
        return sorted(self._commands)

    def _register_builtins(self) -> None:
        def help_cmd(name: str = "") -> str:
            if name:
                cmd = self._commands.get(self._aliases.get(name.lower(), name.lower()))
                if cmd is None:
                    raise CheatError(f"unknown command {name!r}")
                alias = f"  (aliases: {', '.join(cmd.aliases)})" if cmd.aliases else ""
                return f"{cmd.usage}\n  {cmd.help}{alias}"
            width = max(len(c.usage) for c in self._commands.values())
            return "\n".join(
                f"{c.usage.ljust(width)}  {c.help}"
                for _, c in sorted(self._commands.items())
            )

        def history_cmd() -> str:
            return "\n".join(f"{i + 1:>3}  {h}" for i, h in enumerate(self.history))

        self.register(help_cmd, name="help", help="List commands or show one", aliases=("?",))
        self.register(history_cmd, name="history", help="Show previous commands")

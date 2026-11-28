"""cheatkit: add a developer cheat console and cheat codes to your own game."""

from .codes import CheatCodeDetector
from .console import CheatConsole, CheatError, CommandResult

__all__ = ["CheatConsole", "CheatError", "CommandResult", "CheatCodeDetector"]
__version__ = "0.1.0"

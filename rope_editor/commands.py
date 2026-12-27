"""Command pattern and Undo/Redo history manager."""

from abc import ABC, abstractmethod
from rope_editor.rope import Rope


# VIVA CONCEPT: ABC (Abstract Base Class) defines a blueprint that subclasses must follow.
# VIVA CONCEPT: Command Pattern — each edit is wrapped as an object with execute() and undo().
class Command(ABC):
    """Abstract base class for all editor commands."""

    @abstractmethod
    def execute(self, rope: Rope) -> Rope:
        """Apply this command to the rope and return the new rope."""

    @abstractmethod
    def undo(self, rope: Rope) -> Rope:
        """Reverse this command on the rope and return the previous rope."""


class InsertCommand(Command):
    """Command to insert text at a given position."""

    def __init__(self, pos: int, text: str) -> None:
        """Store insertion position and text."""
        self.pos = pos
        self.text = text

    def execute(self, rope: Rope) -> Rope:
        """Insert text at self.pos."""
        return rope.insert(self.pos, self.text)

    def undo(self, rope: Rope) -> Rope:
        """Remove the inserted text."""
        return rope.delete(self.pos, self.pos + len(self.text))


class DeleteCommand(Command):
    """Command to delete a range [start, end) from the rope."""

    def __init__(self, start: int, end: int) -> None:
        """Store deletion range; deleted_text is saved on execute()."""
        self.start = start
        self.end = end
        self.deleted_text: str = ""

    def execute(self, rope: Rope) -> Rope:
        """Save the deleted text so we can restore it on undo, then delete."""
        self.deleted_text = rope.substring(self.start, self.end)
        return rope.delete(self.start, self.end)

    def undo(self, rope: Rope) -> Rope:
        """Re-insert the saved deleted text at self.start."""
        return rope.insert(self.start, self.deleted_text)


class ReplaceCommand(Command):
    """Command to replace a range [start, end) with new_text."""

    def __init__(self, start: int, end: int, new_text: str) -> None:
        """Store replacement range and new text."""
        self.start = start
        self.end = end
        self.new_text = new_text
        self.old_text: str = ""

    def execute(self, rope: Rope) -> Rope:
        """Save old text, delete [start, end), and insert new_text."""
        self.old_text = rope.substring(self.start, self.end)
        return rope.delete(self.start, self.end).insert(self.start, self.new_text)

    def undo(self, rope: Rope) -> Rope:
        """Delete new_text and restore old_text."""
        return rope.delete(self.start, self.start + len(self.new_text)).insert(
            self.start, self.old_text
        )


class History:
    """Manages undo and redo stacks for executed commands."""

    # VIVA CONCEPT: Stacks (LIFO - Last In, First Out) using Python lists (append/pop).
    def __init__(self) -> None:
        """Initialize empty undo and redo stacks."""
        self.undo_stack: list[Command] = []
        self.redo_stack: list[Command] = []

    def execute(self, cmd: Command, rope: Rope) -> Rope:
        """Execute a command, push it to undo_stack, and clear redo_stack."""
        new_rope = cmd.execute(rope)
        self.undo_stack.append(cmd)
        self.redo_stack.clear()  # A new edit invalidates the redo history.
        return new_rope

    def can_undo(self) -> bool:
        """Return True if there is at least one command to undo."""
        return len(self.undo_stack) > 0

    def can_redo(self) -> bool:
        """Return True if there is at least one command to redo."""
        return len(self.redo_stack) > 0

    def undo(self, rope: Rope) -> Rope:
        """Undo the most recent command and move it to redo_stack."""
        if not self.undo_stack:
            return rope
        cmd = self.undo_stack.pop()
        new_rope = cmd.undo(rope)
        self.redo_stack.append(cmd)
        return new_rope

    def redo(self, rope: Rope) -> Rope:
        """Redo the most recently undone command and move it back to undo_stack."""
        if not self.redo_stack:
            return rope
        cmd = self.redo_stack.pop()
        new_rope = cmd.execute(rope)
        self.undo_stack.append(cmd)
        return new_rope


class CompositeCommand(Command):
    """Groups multiple commands so they execute and undo as a single step."""

    def __init__(self, commands: list[Command]) -> None:
        """Store a list of commands to run in order."""
        self.commands = commands

    def execute(self, rope: Rope) -> Rope:
        """Execute all child commands in forward order."""
        for cmd in self.commands:
            rope = cmd.execute(rope)
        return rope

    def undo(self, rope: Rope) -> Rope:
        """Undo all child commands in reverse order."""
        for cmd in reversed(self.commands):
            rope = cmd.undo(rope)
        return rope

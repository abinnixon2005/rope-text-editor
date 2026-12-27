"""Editor class tying Rope and History together with Find and Replace."""

from typing import Optional
from rope_editor.rope import Rope, Node
from rope_editor.commands import (
    Command,
    CompositeCommand,
    DeleteCommand,
    History,
    InsertCommand,
    ReplaceCommand,
)


class Editor:
    """High-level text editor backed by a Rope and Command History."""

    def __init__(self, text: str = "") -> None:
        """Initialize the editor with optional starting text."""
        self.rope = Rope(text)
        self.history = History()

    def get_text(self) -> str:
        """Return the current full text."""
        return str(self.rope)

    def insert(self, pos: int, text: str) -> None:
        """Insert text at pos and record in undo history."""
        self.rope = self.history.execute(InsertCommand(pos, text), self.rope)

    def delete(self, start: int, length: int) -> None:
        """Delete length characters starting at start."""
        self.rope = self.history.execute(DeleteCommand(start, start + length), self.rope)

    def undo(self) -> bool:
        """Undo the last edit. Return True if something was undone."""
        if not self.history.can_undo():
            return False
        self.rope = self.history.undo(self.rope)
        return True

    def redo(self) -> bool:
        """Redo the last undone edit. Return True if something was redone."""
        if not self.history.can_redo():
            return False
        self.rope = self.history.redo(self.rope)
        return True

    def _iter_chunks(self, node: Optional[Node]):
        """Yield leaf text chunks in left-to-right order."""
        if node is None:
            return
        if node.is_leaf():
            if node.text:
                yield node.text
        else:
            yield from self._iter_chunks(node.left)
            yield from self._iter_chunks(node.right)

    def find(self, pattern: str) -> list[int]:
        """Return all start indices of pattern, searching chunk by chunk."""
        if not pattern:
            return []
        matches: list[int] = []
        overlap_len = len(pattern) - 1
        overlap = ""
        global_offset = 0  # Start index of `overlap` in the full text.

        for chunk in self._iter_chunks(self.rope.root):
            buf = overlap + chunk
            search_from = 0
            while True:
                idx = buf.find(pattern, search_from)
                if idx == -1:
                    break
                match_pos = global_offset + idx
                if not matches or match_pos > matches[-1]:
                    matches.append(match_pos)
                search_from = idx + 1

            # Keep up to len(pattern) - 1 trailing chars for cross-chunk matches.
            if overlap_len > 0:
                new_overlap = buf[-overlap_len:] if len(buf) >= overlap_len else buf
                global_offset += len(buf) - len(new_overlap)
                overlap = new_overlap
            else:
                global_offset += len(buf)
        return matches

    def find_next(self, pattern: str, start: int = 0) -> int:
        """Return the first match index >= start, or -1 if not found."""
        for pos in self.find(pattern):
            if pos >= start:
                return pos
        return -1

    def replace_all(self, pattern: str, replacement: str) -> int:
        """Replace all occurrences of pattern with replacement as one undoable step."""
        matches = self.find(pattern)
        if not matches:
            return 0
        # Build ReplaceCommands from right to left so earlier indices stay valid.
        cmds: list[Command] = [
            ReplaceCommand(pos, pos + len(pattern), replacement)
            for pos in reversed(matches)
        ]
        self.rope = self.history.execute(CompositeCommand(cmds), self.rope)
        return len(matches)

    def load_file(self, path: str) -> None:
        """Load text from a file into a fresh Rope and clear history."""
        with open(path, "r", encoding="utf-8") as f:
            self.rope = Rope(f.read())
        self.history = History()

    def save_file(self, path: str) -> None:
        """Save the current text to a file."""
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.get_text())

"""Fuzz test comparing Rope Editor against a plain Python str model."""

import random
import string
import unittest
from rope_editor.editor import Editor

SEED = 42
NUM_STEPS = 5000


class TestFuzzEditor(unittest.TestCase):
    """Apply 5,000 random edits/undo/redo and compare against a plain str."""

    def test_fuzz_5000_operations(self) -> None:
        """Verify Editor matches a reference str model after every random step."""
        rng = random.Random(SEED)
        editor = Editor("")
        model = ""
        undo_history: list[str] = []
        redo_history: list[str] = []

        for step in range(NUM_STEPS):
            op = rng.choice(["insert", "delete", "undo", "redo"])
            try:
                if op == "insert" or len(model) == 0:
                    pos = rng.randint(0, len(model))
                    chunk_len = rng.randint(1, 20)
                    text = "".join(rng.choices(string.ascii_letters + " ", k=chunk_len))
                    undo_history.append(model)
                    redo_history.clear()
                    model = model[:pos] + text + model[pos:]
                    editor.insert(pos, text)
                elif op == "delete":
                    start = rng.randint(0, len(model) - 1)
                    length = rng.randint(1, min(20, len(model) - start))
                    undo_history.append(model)
                    redo_history.clear()
                    model = model[:start] + model[start + length :]
                    editor.delete(start, length)
                elif op == "undo":
                    if undo_history:
                        redo_history.append(model)
                        model = undo_history.pop()
                        self.assertTrue(editor.undo())
                    else:
                        self.assertFalse(editor.undo())
                elif op == "redo":
                    if redo_history:
                        undo_history.append(model)
                        model = redo_history.pop()
                        self.assertTrue(editor.redo())
                    else:
                        self.assertFalse(editor.redo())

                self.assertEqual(editor.get_text(), model)
            except AssertionError as exc:
                self.fail(f"Fuzz mismatch at step {step} (seed={SEED}, op={op}): {exc}")


if __name__ == "__main__":
    unittest.main()

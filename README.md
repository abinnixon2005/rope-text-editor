# Rope-Based Text Editor with Undo/Redo

A Python micro-project implementing a **Rope** data structure for text editing, paired with **Undo/Redo** (Command Pattern), **Find & Replace**, a **CLI**, **Unit + Fuzz Tests**, and a **10 MB Benchmark**. Built using only the Python standard library.

## The Problem
Plain Python strings (`str`) are immutable. Every insert or delete (`s[:i] + text + s[i:]`) copies the entire string in memory — $O(n)$ per edit. On large files, this becomes expensive.

## What is a Rope?
A **Rope** is a binary tree where:
- **Leaf nodes** hold small string chunks (up to 512 characters).
- **Internal nodes** hold `weight` (length of the left subtree) and total `length`.

```text
        [weight=6, len=12]
         /              \
   "Hello " (6)      "World!" (6)
```

## Features
- `Rope` (`rope.py`): `index`, `__getitem__` (int & slice), `concat`, `split`, `insert`, `delete`, `substring`, and automatic `rebalance()`.
- `History` (`commands.py`): `Command` ABC, `InsertCommand`, `DeleteCommand`, `ReplaceCommand`, `CompositeCommand`, and two-stack Undo/Redo.
- `Editor` (`editor.py`): Ties `Rope` and `History` together, plus chunk-by-chunk `find()` (with cross-chunk overlap buffer) and `replace_all()`.
- `CLI` (`cli.py`): Interactive editor with `:i`, `:d`, `:u`, `:r`, `:f`, `:s`, `:p`, `:l`, `:w`, `:q`.

## How to Run
Run from the project root (`d:\CODEX9`):
```powershell
# Start the interactive CLI
python -m rope_editor.cli

# Run unit tests + 5,000-step fuzz test
python -m unittest discover -s rope_editor/tests -v

# Run 10 MB benchmark
python -m rope_editor.benchmark
```

## Sample CLI Session
```text
> :i 0 Hello World
Inserted at 0.
> :p
Hello World
> :s World Python
Replaced 1 occurrence(s).
> :p
Hello Python
> :u
Undone.
> :p
Hello World
> :q
```

## Benchmark Results (~10 MB Text)
| Operation | `str` (s) | `Rope` (s) |
| :--- | ---: | ---: |
| Build (~10 MB) | 0.0000 | 0.0391 |
| 1,000 Random Inserts | 6.1577 | 6.7611 |
| 1,000 Random Deletes | 5.5916 | 6.1531 |
| 1,000 Random Reads | 0.0002 | 0.0173 |

*Note:* Python's `str` is implemented in C, so `memcpy` and $O(1)$ indexing are very fast at 10 MB, whereas our pure-Python `Rope` pays tree-traversal and full-tree rebalance overhead.

## Limitations
- `rebalance()` rebuilds the whole tree instead of using local AVL/Red-Black rotations.
- Pure Python has higher per-node overhead than C-based `str` for medium-sized files.

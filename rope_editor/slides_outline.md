# Rope-Based Text Editor — 8-Slide Presentation Outline

## Slide 1: Title
- **Rope-Based Text Editor with Undo/Redo**
- MCA Micro-Project (Python Standard Library Only)
- Concepts: Binary Trees, Recursion, Command Pattern, Stacks

## Slide 2: The Problem
- Python strings (`str`) are immutable.
- Every `insert` or `delete` copies the entire string: $O(n)$ time and memory.
- Frequent edits on large files become slow.

## Slide 3: The Rope Idea
- A **Rope** is a binary tree of small string chunks (max 512 chars per leaf).
- Internal nodes store `weight` (left subtree length) and `length`.
```text
        [weight=6, len=12]
         /              \
   "Hello " (6)      "World!" (6)
```

## Slide 4: Operations & Complexity
- `index(i)`: $O(\log n)$ by comparing `i` with `weight`.
- `concat(other)`: $O(1)$ by creating a new parent node.
- `split(i)`: $O(\log n)$ along one root-to-leaf path.
- `insert` & `delete`: built from `split` + `concat`, with auto-rebalance when skewed.

## Slide 5: Undo/Redo with Command Pattern
- `Command` (ABC) defines `execute(rope)` and `undo(rope)`.
- `InsertCommand`, `DeleteCommand`, `ReplaceCommand`, `CompositeCommand`.
- `History` uses two stacks (`undo_stack`, `redo_stack`); new edits clear `redo_stack`.

## Slide 6: Testing
- **Unit Tests (`unittest`)**: empty rope, start/middle/end edits, slicing, `IndexError`.
- **Fuzz Test**: 5,000 random `insert`/`delete`/`undo`/`redo` operations.
- Compares `Editor` against a plain `str` model after every step (fixed seed `42`).

## Slide 7: Benchmark Results (~10 MB)
- `str` vs `Rope`: Build (`0.0000s` vs `0.0391s`), 1,000 Inserts (`6.16s` vs `6.76s`), 1,000 Deletes (`5.59s` vs `6.15s`), 1,000 Reads (`0.0002s` vs `0.0173s`).
- Why `str` is fast here: C-level `memcpy` and $O(1)$ indexing beat pure-Python tree traversal + full-tree rebalance at 10 MB.

## Slide 8: Conclusion
- Successfully built a working Rope text editor with Undo/Redo, Find/Replace, and CLI.
- Demonstrated tree recursion, `ABC`, Command Pattern, and stack-based history.
- Future work: AVL/Red-Black rotations for $O(\log n)$ rebalancing.

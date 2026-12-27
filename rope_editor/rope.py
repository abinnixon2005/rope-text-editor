"""Rope data structure for efficient text editing.

A Rope is a binary tree where:
- Leaf nodes store small string chunks (up to MAX_CHUNK_SIZE characters).
- Internal nodes store:
  - `weight`: total length of text in the LEFT subtree.
  - `length`: total length of text in the ENTIRE subtree (left + right).

Worked example of weight, concat, and split:
Suppose we have two leaves: L1 = "Hello " (len 6) and L2 = "World!" (len 6).
1. `concat`:
   We create an internal root node with left=L1, right=L2:
       [weight=6, len=12]
        /              \
   "Hello " (6)     "World!" (6)
   To find index 7 ('o' in "World!"):
   7 >= weight (6), so go RIGHT with new index 7 - 6 = 1 -> "World!"[1] = 'o'.
2. `split(4)`:
   4 < weight (6), so we split L1 at 4 into "Hell" and "o ".
   Left rope gets "Hell". Right rope gets concat("o ", "World!") -> "o World!".
"""

from __future__ import annotations
import math
from typing import Optional, Tuple, Union

MAX_CHUNK_SIZE = 512
MIN_CHUNK_SIZE = 128


class Node:
    """A node in the Rope binary tree (either a leaf or an internal node)."""

    def __init__(
        self,
        text: Optional[str] = None,
        left: Optional[Node] = None,
        right: Optional[Node] = None,
    ) -> None:
        """Initialize a leaf node (with text) or internal node (with left/right)."""
        self.text = text
        self.left = left
        self.right = right
        if self.is_leaf():
            self.weight = len(text) if text is not None else 0
            self.length = self.weight
        else:
            self.weight = left.length if left is not None else 0
            right_len = right.length if right is not None else 0
            self.length = self.weight + right_len

    def is_leaf(self) -> bool:
        """Return True if this node is a leaf (holds text, no children)."""
        return self.left is None and self.right is None


def _build_from_text(text: str) -> Optional[Node]:
    """Build a balanced subtree from a plain string by splitting into chunks."""
    if not text:
        return None
    if len(text) <= MAX_CHUNK_SIZE:
        return Node(text=text)
    mid = (len(text) // 2 // MAX_CHUNK_SIZE) * MAX_CHUNK_SIZE or MAX_CHUNK_SIZE
    if mid >= len(text):
        mid = len(text) // 2
    return Node(left=_build_from_text(text[:mid]), right=_build_from_text(text[mid:]))


class Rope:
    """Rope data structure for fast insert, delete, and substring operations."""

    def __init__(self, text: str = "", _root: Optional[Node] = None) -> None:
        """Create a Rope from a string or an existing root Node."""
        if _root is not None:
            self.root: Optional[Node] = _root
        else:
            self.root = _build_from_text(text)

    # VIVA CONCEPT: __len__ lets Python's built-in len(rope) work on our class.
    def __len__(self) -> int:
        """Return the total number of characters in the rope."""
        return self.root.length if self.root is not None else 0

    def __str__(self) -> str:
        """Return the full text as a plain Python string."""
        chunks: list[str] = []
        self._collect_chunks(self.root, chunks)
        return "".join(chunks)

    # VIVA CONCEPT: Recursion on trees — visit left subtree, then right subtree.
    def _collect_chunks(self, node: Optional[Node], chunks: list[str]) -> None:
        """Collect all leaf strings in left-to-right order."""
        if node is None:
            return
        if node.is_leaf():
            if node.text:
                chunks.append(node.text)
        else:
            self._collect_chunks(node.left, chunks)
            self._collect_chunks(node.right, chunks)

    def index(self, i: int) -> str:
        """Return the character at index i in O(log n) time."""
        n = len(self)
        if i < 0:
            i += n
        if i < 0 or i >= n:
            raise IndexError("Rope index out of range")
        return self._index_node(self.root, i)

    def _index_node(self, node: Optional[Node], i: int) -> str:
        """Recursively find character at index i inside a subtree."""
        assert node is not None
        if node.is_leaf():
            assert node.text is not None
            return node.text[i]
        if i < node.weight:
            return self._index_node(node.left, i)
        return self._index_node(node.right, i - node.weight)

    # VIVA CONCEPT: __getitem__ enables rope[i] and rope[start:stop:step].
    def __getitem__(self, key: Union[int, slice]) -> str:
        """Support indexing (rope[i]) and slicing (rope[start:end])."""
        if isinstance(key, int):
            return self.index(key)
        if isinstance(key, slice):
            start, stop, step = key.indices(len(self))
            if step == 1:
                return self.substring(start, stop)
            return self.substring(start, stop)[::step]
        raise TypeError("Rope indices must be integers or slices")

    def concat(self, other: Rope) -> Rope:
        """Return a new Rope joining self followed by other."""
        if self.root is None:
            return Rope(_root=other.root)
        if other.root is None:
            return Rope(_root=self.root)
        # Merge small adjacent leaves so chunks don't stay tiny.
        if (
            self.root.is_leaf()
            and other.root.is_leaf()
            and self.root.length + other.root.length <= MAX_CHUNK_SIZE
        ):
            merged = (self.root.text or "") + (other.root.text or "")
            return Rope(_root=Node(text=merged))
        return Rope(_root=Node(left=self.root, right=other.root))

    def split(self, i: int) -> Tuple[Rope, Rope]:
        """Split the rope at index i into (left_rope, right_rope)."""
        n = len(self)
        if i <= 0:
            return Rope(), Rope(_root=self.root)
        if i >= n:
            return Rope(_root=self.root), Rope()
        left_node, right_node = self._split_node(self.root, i)
        return Rope(_root=left_node), Rope(_root=right_node)

    def _split_node(
        self, node: Optional[Node], i: int
    ) -> Tuple[Optional[Node], Optional[Node]]:
        """Recursively split a subtree at index i."""
        if node is None:
            return None, None
        if node.is_leaf():
            text = node.text or ""
            left_n = Node(text=text[:i]) if i > 0 else None
            right_n = Node(text=text[i:]) if i < len(text) else None
            return left_n, right_n
        if i < node.weight:
            l_left, l_right = self._split_node(node.left, i)
            new_right = self._join_nodes(l_right, node.right)
            return l_left, new_right
        if i > node.weight:
            r_left, r_right = self._split_node(node.right, i - node.weight)
            new_left = self._join_nodes(node.left, r_left)
            return new_left, r_right
        return node.left, node.right

    @staticmethod
    def _join_nodes(left: Optional[Node], right: Optional[Node]) -> Optional[Node]:
        """Join two optional nodes, merging small leaves if possible."""
        if left is None:
            return right
        if right is None:
            return left
        if left.is_leaf() and right.is_leaf() and left.length + right.length <= MAX_CHUNK_SIZE:
            return Node(text=(left.text or "") + (right.text or ""))
        return Node(left=left, right=right)

    def insert(self, i: int, text: str) -> Rope:
        """Return a new Rope with text inserted at index i."""
        if i < 0 or i > len(self):
            raise IndexError("Insert position out of range")
        if not text:
            return self
        left, right = self.split(i)
        return left.concat(Rope(text)).concat(right)._maybe_rebalance()

    def delete(self, start: int, end: int) -> Rope:
        """Return a new Rope with characters in [start, end) removed."""
        n = len(self)
        if start < 0 or end > n or start > end:
            raise IndexError("Delete range out of range")
        if start == end:
            return self
        left, _ = self.split(start)
        _, right = self.split(end)
        return left.concat(right)._maybe_rebalance()

    def substring(self, start: int, end: int) -> str:
        """Return the substring in [start, end) as a plain string."""
        if start >= end:
            return ""
        _, rest = self.split(start)
        mid, _ = rest.split(end - start)
        return str(mid)

    def depth(self) -> int:
        """Return the height (max depth) of the rope tree."""
        return self._depth_node(self.root)

    def _depth_node(self, node: Optional[Node]) -> int:
        """Recursively compute the height of a subtree."""
        if node is None:
            return 0
        if node.is_leaf():
            return 1
        return 1 + max(self._depth_node(node.left), self._depth_node(node.right))

    def _leaf_count(self, node: Optional[Node]) -> int:
        """Count the number of leaf nodes in the subtree."""
        if node is None:
            return 0
        if node.is_leaf():
            return 1
        return self._leaf_count(node.left) + self._leaf_count(node.right)

    def is_balanced(self) -> bool:
        """Return True if depth <= 2 * log2(leaf_count) (not skewed)."""
        leaves = self._leaf_count(self.root)
        if leaves <= 2:
            return True
        return self.depth() <= 2 * math.log2(leaves)

    def rebalance(self) -> Rope:
        """Collect all leaf chunks in order and rebuild a balanced tree."""
        chunks: list[str] = []
        self._collect_chunks(self.root, chunks)
        if not chunks:
            return Rope()
        return Rope(_root=self._build_balanced_leaves([Node(text=c) for c in chunks]))

    def _build_balanced_leaves(self, nodes: list[Node]) -> Node:
        """Recursively build a balanced binary tree from a list of leaf nodes."""
        if len(nodes) == 1:
            return nodes[0]
        mid = len(nodes) // 2
        return Node(
            left=self._build_balanced_leaves(nodes[:mid]),
            right=self._build_balanced_leaves(nodes[mid:]),
        )

    def _maybe_rebalance(self) -> Rope:
        """Rebalance automatically if the tree has become skewed."""
        return self if self.is_balanced() else self.rebalance()

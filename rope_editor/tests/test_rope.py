"""Unit tests for Rope data structure and edge cases."""

import unittest
from rope_editor.rope import Rope


class TestRope(unittest.TestCase):
    """Test cases for Rope core operations and edge cases."""

    def test_empty_rope(self) -> None:
        """Empty rope has length 0 and empty string representation."""
        r = Rope()
        self.assertEqual(len(r), 0)
        self.assertEqual(str(r), "")
        self.assertEqual(r.substring(0, 0), "")
        with self.assertRaises(IndexError):
            _ = r[0]

    def test_insert_start_middle_end(self) -> None:
        """Insert at start, middle, and end of a rope."""
        r = Rope("World")
        r = r.insert(0, "Hello ")
        self.assertEqual(str(r), "Hello World")
        r = r.insert(len(r), "!")
        self.assertEqual(str(r), "Hello World!")
        r = r.insert(6, "Python ")
        self.assertEqual(str(r), "Hello Python World!")

    def test_delete_edge_cases(self) -> None:
        """Delete from start, middle, end, and empty range."""
        r = Rope("abcdef")
        self.assertEqual(str(r.delete(0, 0)), "abcdef")
        self.assertEqual(str(r.delete(0, 2)), "cdef")
        self.assertEqual(str(r.delete(4, 6)), "abcd")
        self.assertEqual(str(r.delete(0, 6)), "")

    def test_index_and_slice(self) -> None:
        """Test positive/negative indexing and slicing."""
        r = Rope("Python")
        self.assertEqual(r[0], "P")
        self.assertEqual(r[-1], "n")
        self.assertEqual(r[1:4], "yth")
        self.assertEqual(r[:2], "Py")
        self.assertEqual(r[4:], "on")

    def test_concat_and_split(self) -> None:
        """Test concat and split at boundaries."""
        r1 = Rope("Hello ")
        r2 = Rope("World")
        joined = r1.concat(r2)
        self.assertEqual(str(joined), "Hello World")
        left, right = joined.split(6)
        self.assertEqual(str(left), "Hello ")
        self.assertEqual(str(right), "World")
        l0, r0 = joined.split(0)
        self.assertEqual(str(l0), "")
        self.assertEqual(str(r0), "Hello World")

    def test_out_of_range_errors(self) -> None:
        """Out-of-range index, insert, and delete raise IndexError."""
        r = Rope("abc")
        with self.assertRaises(IndexError):
            r.index(3)
        with self.assertRaises(IndexError):
            r.insert(4, "x")
        with self.assertRaises(IndexError):
            r.delete(1, 5)


if __name__ == "__main__":
    unittest.main()

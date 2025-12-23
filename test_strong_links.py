import unittest
from typing import List
import numpy as np


class TestStrongLinks(unittest.TestCase):
    """Unit tests for 'strong_links' logic.

    This script:
      1) builds a (digit,row,col) boolean candidates cube from a board,
      2) runs your strong_links logic (copied as-is, but parameterized by candidates),
      3) compares to a reference definition of Sudoku strong links (computed only from unsolved candidates).

    If your implementation is correct, all tests should pass.
    If it fails, the assertion message tells you which node (d,r,c) mismatched.
    """

    @staticmethod
    def rc_to_square(r: int, c: int) -> int:
        return (r // 3) * 3 + (c // 3)

    @staticmethod
    def square_to_rc(s: int):
        return (s // 3) * 3, (s % 3) * 3

    @staticmethod
    def build_candidates_from_board(board: List[List[str]]) -> np.ndarray:
        """Build (9,9,9) bool candidates from a board of strings with '.' for empty."""
        aboard = np.array(board, dtype=str)

        def square_mask(num: str) -> np.ndarray:
            masks = []
            for r in range(0, 9, 3):
                row_parts = []
                for c in range(0, 9, 3):
                    block_ok = ~(aboard[r:r+3, c:c+3] == num).any()
                    row_parts.append(np.broadcast_to(block_ok, (3, 3)))
                masks.append(np.hstack(row_parts))
            return np.vstack(masks)

        places = []
        for num in '123456789':
            ok = (aboard == '.') & ~(aboard == num).any(axis=0) & ~(aboard == num).any(axis=1, keepdims=True) & square_mask(num)
            places.append(ok)
        candidates = np.stack(places, axis=0)  # (digit,row,col)

        # For solved cells, keep only the fixed digit as a single candidate.
        for r in range(9):
            for c in range(9):
                v = aboard[r, c]
                if v != '.':
                    d = int(v) - 1
                    candidates[:, r, c] = False
                    candidates[d, r, c] = True
        return candidates

    @staticmethod
    def strong_links_user(candidates: np.ndarray, digit: int, row: int, column: int) -> set[tuple[int, int, int]]:
        """Your strong_links, parameterized by candidates."""
        unsolved = candidates & (candidates.sum(axis=0) > 1)[None, :, :]
        rows = candidates.sum(axis=2) == 2  # d x r
        cols = candidates.sum(axis=1) == 2  # d x c

        square_stack = []
        for r in range(0, 9, 3):
            for c in range(0, 9, 3):
                square_stack.append(unsolved[:, r:r+3, c:c+3])
        square_stack = np.stack(square_stack)              # s x d x 3 x 3
        squares = square_stack.sum(axis=(2, 3)).T == 2     # d x s

        cells = candidates.sum(axis=0) == 2                # r x c

        links = np.zeros_like(unsolved, dtype=bool)
        s = TestStrongLinks.rc_to_square(row, column)
        rb, cb = TestStrongLinks.square_to_rc(s)

        links[digit, row, :] |= rows[digit, row]
        links[digit, :, column] |= cols[digit, column]
        links[digit, rb:rb+3, cb:cb+3] |= squares[digit, s]
        links[:, row, column] |= cells[row, column]

        links[digit, row, column] = False
        links &= unsolved
        return set(map(tuple, np.argwhere(links)))

    @staticmethod
    def strong_links_ref(candidates: np.ndarray, digit: int, row: int, col: int) -> set[tuple[int, int, int]]:
        """Reference strong links for a (digit,row,col) node.

        Definitions:
          - For a given digit d and house H (row/col/box), if d appears as a candidate in exactly 2 *unsolved* cells in H,
            those two (d, r, c) nodes are strongly linked.
          - For a given cell (r,c), if it is bivalue (exactly 2 candidates), the two digit-nodes in that cell are strongly linked.
        """
        out: set[tuple[int, int, int]] = set()

        cell_counts = candidates.sum(axis=0)
        if not (cell_counts[row, col] > 1 and candidates[digit, row, col]):
            return out

        # Row strong link (unsolved-only)
        row_mask = candidates[digit, row, :] & (cell_counts[row, :] > 1)
        row_cols = np.flatnonzero(row_mask)
        if row_cols.size == 2:
            for c2 in row_cols:
                if c2 != col:
                    out.add((digit, row, int(c2)))

        # Col strong link (unsolved-only)
        col_mask = candidates[digit, :, col] & (cell_counts[:, col] > 1)
        col_rows = np.flatnonzero(col_mask)
        if col_rows.size == 2:
            for r2 in col_rows:
                if r2 != row:
                    out.add((digit, int(r2), col))

        # Box strong link (unsolved-only)
        s = TestStrongLinks.rc_to_square(row, col)
        rb, cb = TestStrongLinks.square_to_rc(s)
        box_mask = candidates[digit, rb:rb+3, cb:cb+3] & (cell_counts[rb:rb+3, cb:cb+3] > 1)
        box_coords = np.argwhere(box_mask)
        if box_coords.shape[0] == 2:
            for dr, dc in box_coords:
                r2, c2 = rb + int(dr), cb + int(dc)
                if (r2, c2) != (row, col):
                    out.add((digit, r2, c2))

        # Cell bivalue strong link
        cell_digits = np.flatnonzero(candidates[:, row, col])
        if cell_digits.size == 2:
            for d2 in cell_digits:
                if d2 != digit:
                    out.add((int(d2), row, col))

        return out

    def test_row_strong_link_includes_bivalue_link(self):
        candidates = np.zeros((9, 9, 9), dtype=bool)

        # Two unsolved cells in row 0 for digit 0 at columns 1 and 7
        candidates[0, 0, 1] = True
        candidates[0, 0, 7] = True
        # Make both cells unsolved by adding a second candidate in each
        candidates[1, 0, 1] = True
        candidates[2, 0, 7] = True

        got = self.strong_links_user(candidates, 0, 0, 1)
        exp = {(0, 0, 7), (1, 0, 1)}  # row strong link + bivalue-cell link
        self.assertEqual(got, exp)

    def test_matches_reference_on_real_board(self):
        board = [
            ["5","3",".",".","7",".",".",".","."],
            ["6",".",".","1","9","5",".",".","."],
            [".","9","8",".",".",".",".","6","."],
            ["8",".",".",".","6",".",".",".","3"],
            ["4",".",".","8",".","3",".",".","1"],
            ["7",".",".",".","2",".",".",".","6"],
            [".","6",".",".",".","7","2","8","4"],
            [".",".",".","4","1","9",".","3","5"],
            [".",".",".",".","8",".",".","7","9"],
        ]
        candidates = self.build_candidates_from_board(board)
        unsolved = candidates & (candidates.sum(axis=0) > 1)[None, :, :]
        nodes = np.argwhere(unsolved)
        self.assertGreater(nodes.shape[0], 0)

        for d, r, c in nodes:
            d, r, c = int(d), int(r), int(c)
            got = self.strong_links_user(candidates, d, r, c)
            exp = self.strong_links_ref(candidates, d, r, c)
            self.assertEqual(got, exp, msg=f"Mismatch at (d={d}, r={r}, c={c})")


if __name__ == "__main__":
    unittest.main(verbosity=2)

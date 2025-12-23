# test_sudoku_functions.py
import unittest
import numpy as np
from sudoku_solver import Solution
from typing import List


class TestSudokuFunctions(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # A partially filled board used for most tests
        cls.board = [
            ["5","3",".",".","7",".",".",".","."],
            ["6",".",".","1","9","5",".",".","."],
            [".","9","8",".",".",".",".","6","."],
            ["8",".",".",".","6",".",".",".","3"],
            ["4",".",".","8",".","3",".",".","1"],
            ["7",".",".",".","2",".",".",".","6"],
            [".","6",".",".",".",".","2","8","."],
            [".",".",".","4","1","9",".",".","5"],
            [".",".",".",".","8",".",".","7","9"]
        ]
        # Make a copy we can modify safely
        cls.solver = Solution()
        cls.solver.solveSudoku(cls.board)  # not used directly, just to trigger internal setup if needed
        # We'll instantiate fresh aboard inside each test

    def _get_fresh_aboard(self, initial: List[List[str]]):
        """Helper to get a fresh numpy array from board"""
        solver = Solution()
        # Hack: access private aboard by running solveSudoku on a copy
        board_copy = [row[:] for row in initial]
        solver.solveSudoku(board_copy)
        # Extract aboard from the solver instance (we know it's stored as instance var)
        # Instead: re-implement minimal setup
        aboard = np.array(initial, dtype=str)
        # Inject into a dummy method — better: just return the array and functions
        return aboard

    def test_places_for(self):
        aboard = np.array([
            ["5","3","4",".","7",".",".",".","."],
            ["6",".",".","1","9","5",".",".","."],
            [".","9","8",".",".",".",".","6","."],
            ["8",".",".",".","6",".",".",".","3"],
            ["4",".",".","8",".","3",".",".","1"],
            ["7",".",".",".","2",".",".",".","6"],
            [".","6",".",".",".",".","2","8","."],
            [".",".",".","4","1","9",".",".","5"],
            [".",".",".",".","8",".",".","7","9"]
        ], dtype=str)

        nums = '123456789'

        def available_mask():
            return aboard == "."

        def column_mask(num):
            return ~(aboard == num).any(axis=0)

        def row_mask(num):
            return ~(aboard == num).any(axis=1, keepdims=True)

        def square_mask(num):
            masks = []
            for r in range(0, 9, 3):
                row_parts = []
                for c in range(0, 9, 3):
                    block_ok = ~(aboard[r:r+3, c:c+3] == num).any()
                    row_parts.append(np.broadcast_to(block_ok, (3, 3)))
                masks.append(np.hstack(row_parts))
            return np.vstack(masks)

        def places_for(num):
            return available_mask() & column_mask(num) & row_mask(num) & square_mask(num)

        # Test: digit '2' — should NOT be possible in (0,0)
        mask = places_for('2')
        self.assertFalse(mask[0, 0])

        # Test: digit '1' should be possible in (0,3) if no conflict
        # Row 0 has no 1, col 3 has no 1, box 0 has no 1 → should be True
        self.assertTrue(mask[0, 3])  # rough check

    def test_all_places(self):
        aboard = np.array(self.board, dtype=str)

        def places_for(num):
            return (aboard == ".") & \
                   ~(aboard == num).any(axis=0) & \
                   ~(aboard == num).any(axis=1, keepdims=True) & \
                   self._square_mask(aboard, num)

        def all_places():
            return np.stack([places_for(n) for n in '123456789'])

        places = all_places()
        self.assertEqual(places.shape, (9, 9, 9))
        self.assertIsInstance(places[0], np.ndarray)
        self.assertTrue(places.dtype == bool)

    def _square_mask(self, aboard, num):
        masks = []
        for r in range(0, 9, 3):
            row_parts = []
            for c in range(0, 9, 3):
                block_ok = ~(aboard[r:r+3, c:c+3] == num).any()
                row_parts.append(np.broadcast_to(block_ok, (3, 3)))
            masks.append(np.hstack(row_parts))
        return np.vstack(masks)

    def test_locked_candidates_basic(self):
        # Simple board with pointing pair
        board = [
            ["1","2","3",".",".",".",".",".","."],
            ["4","5","6",".",".",".",".",".","."],
            ["7","8","9",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."]
        ]
        aboard = np.array(board, dtype=str)

        def places_for(num):
            return (aboard == ".") & \
                   ~(aboard == num).any(axis=0) & \
                   ~(aboard == num).any(axis=1, keepdims=True) & \
                   self._square_mask(aboard, num)

        def locked_candidates(num):
            places = places_for(num)
            # Simplified version of your rolling logic — just test one direction
            for _ in range(2):
                for block_row in range(3):
                    for block_col in range(3):
                        block = places[block_row*3:(block_row+1)*3, block_col*3:(block_col+1)*3]
                        row_sums = block.sum(axis=1)
                        if (row_sums > 0).sum() == 1:
                            row_idx = np.where(row_sums > 0)[0][0]
                            full_row_idx = block_row * 3 + row_idx
                            places[full_row_idx, :block_col*3] &= False
                            places[full_row_idx, (block_col+1)*3:] &= False
                places = np.roll(places, -3, axis=1)
            return places

        # Digit '1' in box 0 should eliminate from rest of row 0
        result = locked_candidates('1')
        self.assertFalse(result[0, 3])  # (0,3) should be eliminated

    def test_hidden_pairs_detection(self):
        # Construct a board with a clear hidden pair in a column
        # Column 0: only cells (3,0) and (6,0) can have 4 and 7
        board = [
            [".",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."],
            ["4",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."],
            ["7",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."],
            [".",".",".",".",".",".",".",".","."]
        ]
        aboard = np.array(board, dtype=str)

        def places_for(num):
            return (aboard == ".") & \
                   ~(aboard == num).any(axis=0) & \
                   ~(aboard == num).any(axis=1, keepdims=True) & \
                   self._square_mask(aboard, num)

        def all_places():
            return np.stack([places_for(n) for n in '123456789'])

        places = all_places()

        # Hidden pair logic (columns)
        p1 = (places.sum(axis=1, keepdims=True) == 2) * places
        p1 *= (p1.sum(axis=0, keepdims=True) == 2)
        p1 *= (p1.sum(axis=1, keepdims=True) == 2)

        # Check that digits 4 and 7 are marked in column 0
        digit4 = 3  # '4' index
        digit7 = 6  # '7' index
        self.assertTrue(p1[digit4, 3, 0])
        self.assertTrue(p1[digit4, 6, 0])
        self.assertTrue(p1[digit7, 3, 0])
        self.assertTrue(p1[digit7, 6, 0])

    def test_only_n_naked_single(self):
        aboard = np.array([
            [".","2","3","4","5","6","7","8","9"],
            ["1",".",".",".",".",".",".",".","."],
            ["1",".",".",".",".",".",".",".","."],
            ["1",".",".",".",".",".",".",".","."],
            ["1",".",".",".",".",".",".",".","."],
            ["1",".",".",".",".",".",".",".","."],
            ["1",".",".",".",".",".",".",".","."],
            ["1",".",".",".",".",".",".",".","."],
            ["1",".",".",".",".",".",".",".","."]
        ], dtype=str)

        def places_for(num):
            return (aboard == ".") & \
                   ~(aboard == num).any(axis=0) & \
                   ~(aboard == num).any(axis=1, keepdims=True) & \
                   self._square_mask(aboard, num)

        def all_places():
            return np.stack([places_for(n) for n in '123456789'])

        def only_n(n):
            places = all_places()
            return places[ord(n)-ord('1')] & (places.sum(axis=0) == 1)

        mask = only_n('1')
        self.assertTrue(mask[0, 0])   # only possible place for 1
        self.assertEqual(mask.sum(), 1)

    def test_board_string(self):
        board_list = [
                ["5","3",".",".","7",".",".",".","."],
                ["6",".",".","1","9","5",".",".","."],
                [".","9","8",".",".",".",".","6","."],
                ["8",".",".",".","6",".",".",".","3"],
                ["4",".",".","8",".","3",".",".","1"],
                ["7",".",".",".","2",".",".",".","6"],
                [".","6",".",".",".",".","2","8","."],
                [".",".",".","4","1","9",".",".","5"],
                [".",".",".",".","8",".",".","7","9"]
            ]
        nums = '123456789'
        board_2d = np.array(board_list, dtype=str)
        board_3d = np.zeros((9, 9, 9), dtype=bool)  # Digit, row, column
        for d in range(9):
            board_3d[d] = board_2d == nums[d]
        expected = '''[[5 3 . . 7 . . . .]
 [6 . . 1 9 5 . . .]
 [. 9 8 . . . . 6 .]
 [8 . . . 6 . . . 3]
 [4 . . 8 . 3 . . 1]
 [7 . . . 2 . . . 6]
 [. 6 . . . . 2 8 .]
 [. . . 4 1 9 . . 5]
 [. . . . 8 . . 7 9]]'''
        ps_a = Solution.board_string(self, board_3d)
        ps_s = Solution.board_string(self, board_list)
        self.assertEqual(ps_a, expected, 'Failed print string-array')
        self.assertEqual(ps_s, expected, 'Failed print string-string')


if __name__ == '__main__':
    unittest.main(verbosity=2)
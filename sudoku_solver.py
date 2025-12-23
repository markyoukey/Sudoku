from typing import List
import numpy as np


class Solution:
    def board_string(self, board: np.ndarray | List[List[str]]) -> None:
        nums = '123456789'
        if isinstance(board, list):
            pboard = np.array(board, dtype=str)
            board_3d = np.zeros((9, 9, 9), dtype=bool)  # Digit, row, column
            for d in range(9):
                board_3d[d] = pboard == nums[d]
        elif board.dtype == '<U1':
            board_3d = np.zeros((9, 9, 9), dtype=bool)  # Digit, row, column
            for d in range(9):
                board_3d[d] = board == nums[d]
        else:
            board_3d = board.copy()
        args = np.argwhere(board_3d)
        options = board_3d.sum(axis=0)
        empty_board = np.zeros((9, 9), dtype=str)
        empty_board[:, :] = '.'
        for n, r, c in args:
            if options[r,c] == 1:
                empty_board[r][c] = nums[n]
        return empty_board.__str__().replace("'", "")

    def solveSudoku(self, board: List[List[str]]) -> None:
        """
        Do not return anything, modify board in-place instead.
        """
        nums = '123456789'
        candidates = np.ones((9, 9, 9), dtype=bool)
        for r in range(9):
            for c in range(9):
                if board[r][c] != '.':
                    d = nums.index(board[r][c])
                    candidates[:, r, c] = False
                    candidates[d, r, c] = True

        def print_progress():
            # print(self.board_string(candidates))
            row_divider = '┃———│———│———┃———│———│———┃———│———│———┃'
            big_row_divider = '┃━━━│━━━│━━━┃━━━│━━━│━━━┃━━━│━━━│━━━┃'
            print(big_row_divider)
            for r in range(9):
                top = '┃'
                middle = '┃'
                bottom = '┃'
                for c in range(9):
                    if candidates[:, r, c].sum() > 1:
                        for d in range(9):
                            if d // 3 == 0:
                                top += str(d + 1) if candidates[d, r, c] else "."
                            if d // 3 == 1:
                                middle += str(d + 1) if candidates[d, r, c] else "."
                            if d // 3 == 2:
                                bottom += str(d + 1) if candidates[d, r, c] else "."
                    else:
                        top += "   "
                        bottom += "   "
                        if candidates[:, r, c].sum() == 0:
                            middle += " - "
                        else:
                            d = np.argwhere(candidates[:, r, c])[0][0]
                            middle += " " + str(d + 1) + " "
                    if c % 3 == 2:
                        top += '┃'
                        middle += '┃'
                        bottom += '┃'
                    else:
                        top += '│'
                        middle += '│'
                        bottom += '│'
                print(top)
                print(middle)
                print(bottom)
                if r % 3 == 2:
                    print(big_row_divider)
                else:
                    print(row_divider)
            print()

        def print_pairs(pairs):
            #printing stuff
            pset = set()
            for p in pairs:
                ps = tuple(sorted([tuple((p[0] + 1).tolist()), tuple((p[1] + 1).tolist())]))
                if ps[0][0] != ps[1][0]:
                    if (ps[0][1] == ps[1][1]) and (ps[0][2] == ps[1][2]):
                        ps = f'{ps[0][0]}-{ps[1][0]} in ({ps[0][1]}, {ps[0][2]})'
                    elif (ps[0][1]//3 == ps[1][1]//3) and (ps[0][2]//3 == ps[1][2]//3):
                        ps = f'{ps[0][0]}-{ps[1][0]} in sq ({ps[0][1]}, {ps[0][2]})-({ps[1][1]}, {ps[1][2]})'
                    elif (ps[0][1] == ps[1][1]):
                        ps = f'{ps[0][0]}-{ps[1][0]} in row ({ps[0][1]}, {ps[0][2]}-{ps[1][2]})'
                    elif (ps[0][2] == ps[1][2]):
                        ps = f'{ps[0][0]}-{ps[1][0]} in cols ({ps[0][1]}-{ps[1][1]}, {ps[1][2]})'
                    else:
                        ps = f'disp: {ps[0][0]}-{ps[1][0]}: ({ps[0][1]}, {ps[0][2]}) - ({ps[1][1]}, {ps[1][2]})'
                else:
                    ps = f'# {ps[0][0]} between ({ps[0][1]}, {ps[0][2]}) - ({ps[1][1]}, {ps[1][2]})'
                pset.add(str(ps))
            ps = []
            for p in sorted(pset):
                ps.append(p)
            l = len(ps)
            ps.append('')
            ps.append('')
            ps.append('')
            ps.append('')
            ps.append('')
            for i in range(0, l, 5):
                print(f'{ps[i]}    {ps[i + 1]}    {ps[i + 2]}    {ps[i + 3]}    {ps[i + 4]}')
            #problem:  Strong link between 6,1,7-6,3,3  or zero index: [5, 0, 6] [5, 2, 2]

        def stats(): print(f'Candidates: {candidates.sum()} Solved: {(candidates.sum(axis=0)==1).sum()}/81\n{self.board_string(candidates)}\n')

        def clean_solved():
            while True:
                single_cell = (candidates.sum(axis=0) == 1)  # (9,9)
                single_row = (candidates.sum(axis=1) == 1)  # (9,9)
                single_col = (candidates.sum(axis=2) == 1)  # (9,9)
                block_row_sums = np.add.reduceat(candidates, np.arange(0, 9, 3), axis=2)  # (9, 9, 3)
                block_sums = np.add.reduceat(block_row_sums, np.arange(0, 9, 3), axis=1)  # (9, 3, 3)
                single_block_per_digit = (block_sums == 1)  # (9,3,3)
                block_row_map = np.arange(9) // 3
                block_col_map = np.arange(9) // 3
                single_block_grid = single_block_per_digit[:, block_row_map[:, None], block_col_map] & candidates  # (9,9,9)
                solved = (
                        (candidates & single_cell[None, :, :]) |
                        (candidates & single_row[:, None, :]) |
                        (candidates & single_col[:, :, None]) |
                        (candidates & single_block_grid)
                )
                block_row_sums = np.add.reduceat(solved, np.arange(0, 9, 3), axis=2)  # (9, 9, 3)
                block_sums = np.add.reduceat(block_row_sums, np.arange(0, 9, 3), axis=1)  # (9, 3, 3)
                single_block_per_digit = (block_sums == 1)  # (9,3,3)
                single_block_grid = single_block_per_digit[:, block_row_map[:, None], block_col_map]
                kill = (
                        (~solved) & solved.any(axis=0)[None, :, :] |
                        (~solved) & solved.any(axis=1)[:, None, :] |
                        (~solved) & solved.any(axis=2)[:, :, None] |
                        (~solved) & single_block_grid
                )
                if not (kill & candidates).any(): break
                candidates[:,:,:] = candidates & ~kill

        def get_all_strong_links():
            """Return an array of all strong links in the grid.
            n of pairs, 2 (sides of pair), 3 (coords)
            Each side of pair is indexed, so the pair is in the list twice."""
            # if this one is false, the other one must be true

            # idea:  get a list of all candidates, and for each candidate, get a list of all strong links.
            # definition:  candidate -- a number in a cell that is not solved.
            #              strong link -- if this candidate is False, its strong link must be true
            #                             This happens when there are only 2 of the digit in a house
            #                             or when there are only 2 numbers in a cell

            # First: cells with 2 numbers.
            sp_inter_cells = np.argwhere(candidates & (candidates.sum(axis=0)==2)[None, :, :])
            ind_sort = np.lexsort((sp_inter_cells[:,0], sp_inter_cells[:,2], sp_inter_cells[:,1]))
            sp_inter_cells = sp_inter_cells[ind_sort].reshape((-1, 2, 3)) # n of pairs, 2 (sides of pair), 3 (coords)
            # strong pairs are [d1, r, c] <=> [d2, r, c]

            # Second: houses with only 2 of a number.
            sp_rows = np.argwhere(candidates & (candidates.sum(axis=2) == 2)[:, :, None])
            ind_sort = np.lexsort((sp_rows[:,2], sp_rows[:,1], sp_rows[:,0]))
            sp_rows = sp_rows[ind_sort].reshape((-1, 2, 3))

            sp_cols = np.argwhere(candidates & (candidates.sum(axis=1) == 2)[:, None, :])
            ind_sort = np.lexsort((sp_cols[:, 1], sp_cols[:, 2], sp_cols[:, 0]))
            sp_cols = sp_cols[ind_sort].reshape((-1, 2, 3))

            # d, block_row, row_in_block, block_col, col_in_block --> block_row, block_col, d, 3, 3 --> square, d, 3, 3
            square_stack = candidates.reshape((9, 3,3,3,3)).transpose((1,3,0, 2, 4)).reshape((9, 9, 3, 3)) # s x d x sr x sc  -- this is a copy of candidates..
            # back = square_houses.reshape(3,3,9,3,3).transpose((2,0,3,1,4)).reshape(9, 9, 9).copy()

            sp_squares = np.argwhere(square_stack & (square_stack.sum(axis=(2,3))==2)[:,:,None,None])
            square_to_row = (sp_squares[:,0] // 3) * 3 + sp_squares[:,2]
            square_to_col = (sp_squares[:,0] % 3) * 3 + sp_squares[:,3]
            sp_squares[:,2] = square_to_row
            sp_squares[:,3] = square_to_col
            sp_squares = sp_squares[:,1:].reshape((-1, 2, 3))

            sp = np.concatenate((sp_inter_cells, sp_rows, sp_cols, sp_squares), axis=0)
            sp = np.unique(np.concatenate((sp, sp[:,[1,0]])), axis=0)

            return sp

        def get_all_weak_links(starters):
            """Return an array of all weak links in the grid that involve the given starters.
            n of pairs, 2 (sides of pair), 3 (coords)
            Each side of pair is indexed, so the pair is in the list twice."""
            # if this one is false, the other one must be true

            # idea:  get a list of all candidates, and for each candidate, get a list of all strong links.
            # definition:  candidate -- a number in a cell that is not solved.
            #              weak link -- if this candidate is True, its strong link must be true
            #                             This happens when there are > 2 of the digit in a house or when there are
            #                             or when there are > 2 numbers in a cell
            d = starters[:, 0]
            r = starters[:, 1]
            c = starters[:, 2]
            s = (r // 3) * 3 + (c // 3)

            same_cell = (r[:, None] == r[None, :]) & (c[:, None] == c[None, :])
            same_digit = (d[:, None] == d[None, :])
            same_house = (r[:, None] == r[None, :]) | (c[:, None] == c[None, :]) | (s[:, None] == s[None, :])

            weak_grid = ((~same_digit) & same_cell) | (same_digit & same_house)

            # Remove self-links.
            np.fill_diagonal(weak_grid, False)
            return weak_grid

        def overlapping_houses(pairs):
            k = pairs.shape[0]
            if not k:
                return np.zeros((9,9), dtype=bool)
            killl = np.zeros((k,9,9), dtype=bool)
            killr = np.zeros((k,9,9), dtype=bool)
            sql = np.zeros((k,9,3,3), dtype=bool)
            sqr = np.zeros((k,9,3,3), dtype=bool)
            ks = np.arange(k)
            ds = (pairs[None,:,0,0] == np.arange(9)[:,None])
            # dr = pairs[:,1,0]
            rl = pairs[:,0,1]
            rr = pairs[:,1,1]
            cl = pairs[:,0,2]
            cr = pairs[:,1,2]
            sl = (rl // 3) * 3 + (cl // 3)
            sr = (rr // 3) * 3 + (cr // 3)


            killl[ks,rl,:] = True
            killl[ks,:,cl] = True
            sql[ks,sl,:,:] = True
            killl |= sql.reshape(k,3,3,3,3).transpose((0,1,3,2,4)).reshape(k,9, 9)
            killl[ks,rl,cl] = False

            killr[ks,rr,:] = True
            killr[ks,:,cr] = True
            sqr[ks,sr,:,:] = True
            killr |= sqr.reshape(k,3,3,3,3).transpose((0,1,3,2,4)).reshape(k,9, 9)
            killr[ks,rr,cr] = False
            kill = (ds[:,:,None,None] & (killl & killr)[None,:,:]).any(axis=1)
            return kill

        def chains():
            # Develop AIC chains
            strong_link_pairs = get_all_strong_links()
            starters, indices = np.unique(strong_link_pairs[:, 0], axis=0, return_inverse=True)
            _, right_indices = np.unique(strong_link_pairs[:, 1], axis=0, return_inverse=True)
            n = starters.shape[0]
            strong_grid = np.zeros((n, n), dtype=bool)
            strong_grid[indices, right_indices] = True
            weak_grid = get_all_weak_links(starters)

            while True:
                new_additions = ((strong_grid[:,:,None] & weak_grid[None,:,:]).any(axis=1)[:,:,None] & strong_grid[None,:,:]).any(axis=1)
                if (new_additions == strong_grid).all(): break
                strong_grid |= new_additions
                strong_grid |= strong_grid.T

            # Now execute using endpoints
            lefts, rights = np.where(np.triu(strong_grid))
            lefts = starters[lefts]
            rights = starters[rights]

            endpoints = np.stack((lefts, rights), axis=1)
            dl = lefts[:,0]
            dr = rights[:,0]
            rl = lefts[:,1]
            rr = rights[:,1]
            cl = lefts[:,2]
            cr = rights[:,2]
            sl = (rl // 3) * 3 + (cl // 3)
            sr = (rr // 3) * 3 + (cr // 3)

            # options:
            # 1) same digit, different cell: eliminate digit from overlaps of houses
            # 2) different digit, same house: eliminate each other's digits from each cell
            # 3) different digit, same cell: eliminate all other digits from that cell

            same_digit = dl == dr
            diff_digit = ~same_digit
            diff_cell = (rl != rr) | (cl != cr)
            same_house = ((sl == sr) | (rl == rr) | (cl == cr)) & diff_cell
            same_cell = ~diff_cell

            # option 1: eliminate digit from overlaps of houses
            same_dig_diff_cell = endpoints[(same_digit & diff_cell)]
            houses_to_eliminate = overlapping_houses(same_dig_diff_cell)
            candidates[houses_to_eliminate] = False

            # option 2: eliminate each other's digits from each cell
            diff_digit_same_house = endpoints[(diff_digit & same_house)]
            ddshl = diff_digit_same_house[:,0]
            ddshr = diff_digit_same_house[:,1]
            candidates[ddshl[:,0], ddshr[:,1], ddshr[:,2]] = False
            candidates[ddshr[:,0], ddshl[:,1], ddshl[:,2]] = False

            # option 3: eliminate all other digits from that cell
            dd_same_cell = endpoints[(diff_digit & same_cell)]
            k = dd_same_cell.shape[0]
            ks = np.arange(k)
            d_vector = np.zeros((9,k), dtype=bool)
            d1 = dd_same_cell[:,0,0]
            d2 = dd_same_cell[:,1,0]
            d_vector[d1,ks] = True
            d_vector[d2,ks] = True
            r = dd_same_cell[:,0,1]
            c = dd_same_cell[:,1,2]
            candidates[:, r, c] &= d_vector


        unsolvable = False
        choices_left = candidates.sum()
        while not unsolvable:
            clean_solved()
            unsolved = (candidates.sum(axis=0)==1).sum() < 81
            if not unsolved: break
            chains()
            unsolved = (candidates.sum(axis=0) == 1).sum() < 81
            if not unsolved: break
            new_choices = candidates.sum()
            unsolvable = new_choices == choices_left
            choices_left = new_choices

        if unsolvable:
            bad_logic_failure = (candidates.sum(axis=0)==0).sum()>0
            if bad_logic_failure:
                raise Exception("Unsolvable because logic is bad--some cells are empty")
            raise Exception("Unsolvable with current logic")

        args = np.argwhere(candidates)
        for n, r, c in args:
            board[r][c] = nums[n]

if __name__ == "__main__":
    board_1 = [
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
    board_2 = [
        [".",".","9","7","4","8",".",".","."],
        ["7",".",".",".",".",".",".",".","."],
        [".","2",".","1",".","9",".",".","."],
        [".",".","7",".",".",".","2","4","."],
        [".","6","4",".","1",".","5","9","."],
        [".","9","8",".",".",".","3",".","."],
        [".",".",".","8",".","3",".","2","."],
        [".",".",".",".",".",".",".",".","6"],
        [".",".",".","2","7","5","9",".","."]
    ]
    expected_1 = [
        ["5","3","4","6","7","8","9","1","2"],
        ["6","7","2","1","9","5","3","4","8"],
        ["1","9","8","3","4","2","5","6","7"],
        ["8","5","9","7","6","1","4","2","3"],
        ["4","2","6","8","5","3","7","9","1"],
        ["7","1","3","9","2","4","8","5","6"],
        ["9","6","1","5","3","7","2","8","4"],
        ["2","8","7","4","1","9","6","3","5"],
        ["3","4","5","2","8","6","1","7","9"]
    ]
    expected_2 = [
        ["5","1","9","7","4","8","6","3","2"],
        ["7","8","3","6","5","2","4","1","9"],
        ["4","2","6","1","3","9","8","7","5"],
        ["3","5","7","9","8","6","2","4","1"],
        ["2","6","4","3","1","7","5","9","8"],
        ["1","9","8","5","2","4","3","6","7"],
        ["9","7","5","8","6","3","1","2","4"],
        ["8","3","2","4","9","1","7","5","6"],
        ["6","4","1","2","7","5","9","8","3"]
    ]
    s = Solution()

    s2 = s.board_string(board_2)
    print(s2)
    s.solveSudoku(board_2)
    s2 = s.board_string(board_2)
    e2 = s.board_string(expected_2)
    print(s2, f'{"Passed" if s2 == e2 else "Failed!"}')
    print()
    s1 = s.board_string(board_1)
    print(s1)
    s.solveSudoku(board_1)
    s1 = s.board_string(board_1)
    e1 = s.board_string(expected_1)
    print(s1, f'{"Passed" if s1 == e1 else "Failed!"}')


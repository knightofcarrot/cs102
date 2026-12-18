import unittest
from contextlib import redirect_stdout
from io import StringIO

from src.lab3 import sudoku


class SudokuTestCase(unittest.TestCase):
    def setUp(self):
        self.grid = sudoku.read_sudoku(sudoku.PUZZLES / "puzzle1.txt")

    def test_group_and_read(self):
        self.assertEqual(sudoku.group([1, 2, 3, 4, 5], 2), [[1, 2], [3, 4], [5]])
        self.assertEqual(sudoku.group([], 2), [])
        with self.assertRaises(ValueError):
            sudoku.group([1], 0)
        self.assertEqual(sudoku.create_grid("12.\n 4\n"), [list("12.4")])
        self.assertEqual(len(self.grid), 9)
        self.assertEqual(self.grid[0], list("53..7...."))

    def test_row_column_and_block(self):
        self.assertEqual(sudoku.get_row(self.grid, (0, 2)), list("53..7...."))
        self.assertEqual(sudoku.get_col(self.grid, (8, 0)), list("56.847..."))
        self.assertEqual(sudoku.get_block(self.grid, (4, 7)), list("..3..1..6"))
        small_grid = [list("12."), list("456"), list("789")]
        self.assertEqual(sudoku.get_col(small_grid, (0, 2)), list(".69"))

    def test_empty_and_possible_values(self):
        self.assertEqual(sudoku.find_empty_positions(self.grid), (0, 2))
        self.assertIsNone(sudoku.find_empty_positions([list("123")]))
        self.assertEqual(sudoku.find_possible_values(self.grid, (0, 2)), {"1", "2", "4"})
        self.assertEqual(sudoku.find_possible_values(self.grid, (4, 7)), {"2", "5", "9"})

    def test_solves_all_puzzles_and_preserves_clues(self):
        for number in range(1, 4):
            with self.subTest(number=number):
                grid = sudoku.read_sudoku(sudoku.PUZZLES / f"puzzle{number}.txt")
                original = [row[:] for row in grid]
                solution = sudoku.solve(grid)
                self.assertIsNotNone(solution)
                self.assertTrue(sudoku.check_solution(solution))
                self.assertEqual(grid, original)
                for row_index, row in enumerate(grid):
                    for col_index, cell in enumerate(row):
                        if cell != ".":
                            self.assertEqual(solution[row_index][col_index], cell)

    def test_exact_solution(self):
        solution = sudoku.solve(self.grid)
        self.assertEqual(solution[0], list("534678912"))
        self.assertEqual(solution[8], list("345286179"))
        self.assertEqual(sudoku.solve(solution), solution)

    def test_unfillable_grid_without_duplicate_clues(self):
        grid = [list("12345678."), list("........9")] + [list(".........") for _ in range(7)]
        self.assertEqual(sudoku.find_possible_values(grid, (0, 8)), set())
        self.assertIsNone(sudoku.solve(grid))
        self.assertFalse(sudoku.check_solution(grid))

    def test_invalid_grids(self):
        repeated = [row[:] for row in self.grid]
        repeated[0][1] = "5"
        invalid_value = [row[:] for row in self.grid]
        invalid_value[0][0] = "0"
        for grid in (repeated, invalid_value, self.grid[:-1]):
            with self.subTest(grid=grid):
                self.assertIsNone(sudoku.solve(grid))
                self.assertFalse(sudoku.check_solution(grid))
        self.assertFalse(sudoku.check_solution(self.grid))

    def test_generated_puzzles(self):
        for requested, expected in ((-4, 0), (0, 0), (40, 40), (81, 81), (1000, 81)):
            with self.subTest(requested=requested):
                grid = sudoku.generate_sudoku(requested)
                self.assertEqual(sum(cell != "." for row in grid for cell in row), expected)
                self.assertTrue(sudoku.check_solution(sudoku.solve(grid)))

    def test_display(self):
        output = StringIO()
        with redirect_stdout(output):
            sudoku.display(self.grid)
        lines = output.getvalue().splitlines()
        self.assertEqual(lines.count("------+------+------"), 2)
        self.assertEqual(lines[0].split("|")[0].split(), ["5", "3", "."])

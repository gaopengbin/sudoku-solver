"""
测试数独求解器
"""
from sudoku_solver import SudokuSolver
import numpy as np

# 测试数独（0表示空格）
test_board = np.array([
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
])

print("=" * 50)
print("数独求解器测试")
print("=" * 50)

print("\n原始数独:")
SudokuSolver.print_board(test_board)

print("\n求解中...")
solver = SudokuSolver(test_board)

if solver.solve():
    print("\n✓ 求解成功!")
    solution = solver.get_solution()
    print("\n解题答案:")
    SudokuSolver.print_board(solution)
else:
    print("\n✗ 无解!")

print("\n" + "=" * 50)

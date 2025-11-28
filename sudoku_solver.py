"""
数独求解算法模块
使用回溯算法求解9x9数独
"""
import numpy as np


class SudokuSolver:
    """数独求解器"""
    
    def __init__(self, board):
        """
        初始化数独求解器
        参数:
            board: 9x9的numpy数组，0表示空格
        """
        self.board = board.copy()
        self.solution = None
        
    def is_valid(self, row, col, num):
        """
        检查在指定位置放置数字是否有效
        参数:
            row: 行索引
            col: 列索引
            num: 要放置的数字(1-9)
        返回:
            bool: 是否有效
        """
        # 检查行
        if num in self.board[row]:
            return False
        
        # 检查列
        if num in self.board[:, col]:
            return False
        
        # 检查3x3宫格
        box_row = (row // 3) * 3
        box_col = (col // 3) * 3
        if num in self.board[box_row:box_row+3, box_col:box_col+3]:
            return False
        
        return True
    
    def find_empty(self):
        """
        找到下一个空格位置
        返回:
            (row, col) 或 None
        """
        for i in range(9):
            for j in range(9):
                if self.board[i][j] == 0:
                    return (i, j)
        return None
    
    def solve(self):
        """
        使用回溯算法求解数独
        返回:
            bool: 是否成功求解
        """
        empty = self.find_empty()
        
        # 没有空格，求解完成
        if not empty:
            self.solution = self.board.copy()
            return True
        
        row, col = empty
        
        # 尝试1-9的数字
        for num in range(1, 10):
            if self.is_valid(row, col, num):
                self.board[row][col] = num
                
                # 递归求解
                if self.solve():
                    return True
                
                # 回溯
                self.board[row][col] = 0
        
        return False
    
    def get_solution(self):
        """
        获取求解结果
        返回:
            numpy数组或None
        """
        return self.solution
    
    @staticmethod
    def is_valid_sudoku(board):
        """
        检查数独是否有效（不检查是否可解）
        参数:
            board: 9x9的numpy数组
        返回:
            bool: 是否有效
        """
        if board.shape != (9, 9):
            return False
        
        # 检查所有值是否在0-9范围内
        if not np.all((board >= 0) & (board <= 9)):
            return False
        
        # 检查行
        for i in range(9):
            row = board[i][board[i] != 0]
            if len(row) != len(set(row)):
                return False
        
        # 检查列
        for j in range(9):
            col = board[:, j][board[:, j] != 0]
            if len(col) != len(set(col)):
                return False
        
        # 检查3x3宫格
        for i in range(0, 9, 3):
            for j in range(0, 9, 3):
                box = board[i:i+3, j:j+3].flatten()
                box = box[box != 0]
                if len(box) != len(set(box)):
                    return False
        
        return True
    
    @staticmethod
    def print_board(board):
        """
        打印数独板
        参数:
            board: 9x9的numpy数组
        """
        for i in range(9):
            if i % 3 == 0 and i != 0:
                print("-" * 21)
            
            for j in range(9):
                if j % 3 == 0 and j != 0:
                    print("|", end=" ")
                
                if j == 8:
                    print(board[i][j])
                else:
                    print(board[i][j], end=" ")


def test_solver():
    """测试函数"""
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
    
    print("原始数独:")
    SudokuSolver.print_board(test_board)
    
    print("\n求解中...")
    solver = SudokuSolver(test_board)
    
    if solver.solve():
        print("\n求解成功!")
        solution = solver.get_solution()
        SudokuSolver.print_board(solution)
    else:
        print("\n无解!")


if __name__ == '__main__':
    test_solver()

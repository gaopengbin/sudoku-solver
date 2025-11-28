"""
数独求解器主程序
整合屏幕选择、OCR识别和数独求解功能
"""
import tkinter as tk
from tkinter import messagebox
import numpy as np
from PIL import Image, ImageTk
import cv2

from screen_selector import ScreenSelector
from ocr_recognizer import SudokuOCR
from sudoku_solver import SudokuSolver
from gui import SudokuGUI


class SudokuApp(SudokuGUI):
    """数独应用主类"""
    
    def __init__(self, root, debug=False):
        super().__init__(root)
        self.selector = ScreenSelector()
        self.ocr = SudokuOCR(debug=debug)
        self.debug = debug
    
    def select_area(self):
        """选择屏幕区域并识别"""
        self.status_var.set("请在屏幕上框选数独区域...")
        self.root.update()
        
        # 最小化主窗口
        self.root.iconify()
        
        # 选择区域
        area = self.selector.select_area()
        
        # 恢复主窗口
        self.root.deiconify()
        
        if not area:
            self.status_var.set("未选择区域")
            return
        
        # 截取屏幕
        self.status_var.set("正在截取屏幕...")
        self.root.update()
        
        screenshot = ScreenSelector.capture_screen_area(area)
        if not screenshot:
            messagebox.showerror("错误", "截图失败")
            self.status_var.set("截图失败")
            return
        
        self.screenshot = screenshot
        
        # 显示原始图像
        self.display_image(screenshot, self.original_canvas)
        
        # OCR识别
        self.status_var.set("正在识别数独...")
        self.root.update()
        
        try:
            board = self.ocr.recognize_sudoku(screenshot)
            self.original_board = board
            
            # 显示识别结果
            self.display_board(board, self.original_text)
            
            # 检查是否有效
            if SudokuSolver.is_valid_sudoku(board):
                self.status_var.set(f"识别完成 - 已识别 {np.count_nonzero(board)} 个数字")
            else:
                self.status_var.set("识别完成 - 警告: 数独可能无效")
                messagebox.showwarning("警告", "识别的数独可能存在错误，请检查识别结果")
        
        except Exception as e:
            messagebox.showerror("错误", f"OCR识别失败: {str(e)}\n\n请确保已安装Tesseract OCR")
            self.status_var.set("识别失败")
    
    def solve_sudoku(self):
        """求解数独"""
        if self.original_board is None:
            messagebox.showwarning("警告", "请先选择并识别数独区域")
            return
        
        # 检查数独有效性
        if not SudokuSolver.is_valid_sudoku(self.original_board):
            messagebox.showerror("错误", "数独无效，无法求解")
            return
        
        self.status_var.set("正在求解...")
        self.root.update()
        
        try:
            # 求解
            solver = SudokuSolver(self.original_board)
            
            if solver.solve():
                self.solved_board = solver.get_solution()
                
                # 显示解题结果
                self.display_board(self.solved_board, self.solution_text)
                
                # 创建可视化图像
                solution_img = self.create_solution_image()
                if solution_img is not None:
                    self.display_image(solution_img, self.solution_canvas)
                
                self.status_var.set("求解成功!")
                messagebox.showinfo("成功", "数独求解成功!")
            else:
                self.status_var.set("无解")
                messagebox.showerror("错误", "该数独无解")
        
        except Exception as e:
            messagebox.showerror("错误", f"求解失败: {str(e)}")
            self.status_var.set("求解失败")
    
    def create_solution_image(self):
        """创建解题结果的可视化图像"""
        if self.screenshot is None or self.solved_board is None:
            return None
        
        # 转换为numpy数组
        img = np.array(self.screenshot)
        if len(img.shape) == 2:
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
        elif img.shape[2] == 4:
            img = cv2.cvtColor(img, cv2.COLOR_RGBA2RGB)
        
        # 创建网格覆盖
        height, width = img.shape[:2]
        cell_height = height // 9
        cell_width = width // 9
        
        # 在空格位置填充答案
        for i in range(9):
            for j in range(9):
                if self.original_board[i][j] == 0:
                    # 计算文字位置
                    x = j * cell_width + cell_width // 2
                    y = i * cell_height + cell_height // 2
                    
                    # 绘制答案（绿色）
                    text = str(self.solved_board[i][j])
                    font = cv2.FONT_HERSHEY_SIMPLEX
                    font_scale = min(cell_width, cell_height) / 50
                    thickness = max(2, int(font_scale * 2))
                    
                    # 获取文字大小
                    (text_width, text_height), _ = cv2.getTextSize(text, font, font_scale, thickness)
                    
                    # 绘制文字
                    cv2.putText(
                        img,
                        text,
                        (x - text_width // 2, y + text_height // 2),
                        font,
                        font_scale,
                        (0, 255, 0),
                        thickness
                    )
        
        return img


def main():
    """主函数"""
    import sys
    
    # 检查是否启用调试模式
    debug = '--debug' in sys.argv or '-d' in sys.argv
    
    root = tk.Tk()
    app = SudokuApp(root, debug=debug)
    
    # 显示使用说明
    info_text = "欢迎使用数独求解器!\n\n" \
                "使用步骤:\n" \
                "1. 点击'选择区域'按钮\n" \
                "2. 在屏幕上拖拽框选数独区域\n" \
                "3. 等待OCR识别完成\n" \
                "4. 点击'求解数独'获取答案\n\n" \
                "注意: 需要先安装Tesseract OCR"
    
    if debug:
        info_text += "\n\n🔍 调试模式已启用\n" \
                     "识别过程会输出详细信息到控制台"
    
    messagebox.showinfo("使用说明", info_text)
    
    root.mainloop()


if __name__ == '__main__':
    main()

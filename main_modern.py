"""
数独求解器 - 现代专业版
Sudoku Solver - Modern Professional Edition
"""
import tkinter as tk
from tkinter import messagebox
import os
import sys
import numpy as np
from gui_modern import ModernGUI
from screen_selector import ScreenSelector
from knn_recognizer import SudokuOCR_KNN
from train_knn_model import DigitModelTrainer
from sudoku_solver import SudokuSolver

class ModernSudokuApp(ModernGUI):
    def __init__(self, root, debug=False):
        super().__init__(root)
        self.selector = ScreenSelector()
        self.debug = debug
        self.knn_ocr = None
        self.screenshot = None
        
        self.log("系统初始化完成...", "info")
        self.init_ai_model()
        
    def init_ai_model(self):
        """初始化AI模型"""
        model_path = 'knn_digits_model.xml'
        
        if not os.path.exists(model_path):
            self.log("未找到识别模型，准备训练...", "warning")
            response = messagebox.askyesno(
                "首次运行",
                "需要初始化AI识别模型（耗时约10秒）。\n"
                "是否现在开始？"
            )
            
            if response:
                self.log("正在训练模型...", "info")
                self.root.update()
                try:
                    trainer = DigitModelTrainer()
                    trainer.generate_training_data()
                    trainer.train()
                    self.log("模型训练完成。", "success")
                except Exception as e:
                    self.log(f"训练失败: {e}", "error")
                    return
            else:
                self.log("已取消模型加载。", "error")
                return
                
        try:
            self.knn_ocr = SudokuOCR_KNN(model_path=model_path, debug=self.debug)
            self.log("AI 识别核心已就绪。", "success")
        except Exception as e:
            self.log(f"模型加载错误: {e}", "error")

    def select_area(self):
        """选择区域"""
        self.log("等待区域选择...", "info")
        self.root.iconify()
        
        try:
            area = self.selector.select_area()
        except Exception as e:
            self.root.deiconify()
            self.log(f"选择失败: {e}", "error")
            return
            
        self.root.deiconify()
        
        if not area:
            self.log("取消选择。", "warning")
            return
            
        self.log(f"区域已锁定: {area}", "info")
        
        screenshot = ScreenSelector.capture_screen_area(area)
        if not screenshot:
            self.log("截图失败。", "error")
            return
            
        self.screenshot = screenshot
        
        # 显示图片
        self.img_view.set_image(screenshot)
        
        # 自动识别
        self.ocr_recognize()

    def ocr_recognize(self):
        """执行AI识别"""
        if self.screenshot is None:
            self.log("请先截取数独区域。", "warning")
            messagebox.showwarning("提示", "请先截取数独区域")
            return
            
        if self.knn_ocr is None:
            self.init_ai_model()
            if self.knn_ocr is None: return
            
        self.log("正在识别数字...", "info")
        self.img_view.show_scan_effect() # 播放一次扫描动画
        self.root.update()
        
        try:
            # 识别
            board = self.knn_ocr.recognize_sudoku(self.screenshot)
            
            # 统计
            digit_count = np.count_nonzero(board)
            self.log(f"识别完成，发现 {digit_count} 个数字。", "success")
            
            # 更新网格
            self.grid_editor.set_board(board, is_original=True)
            self.update_stats()
            
            # 检查有效性
            if SudokuSolver.is_valid_sudoku(board):
                if digit_count >= 17:
                    self.log("数据校验通过，正在求解...", "info")
                    self.solve_sudoku(silent=True)
                else:
                    self.log(f"数字太少 ({digit_count}/17)，请手动补充。", "warning")
                    self.set_status("需补充数字", is_error=True)
            else:
                self.log("识别结果存在冲突，请检查。", "error")
                self.set_status("数据冲突", is_error=True)
                
        except Exception as e:
            self.log(f"识别过程出错: {e}", "error")

    def solve_sudoku(self, silent=False):
        """求解"""
        if not silent: self.log("开始计算...", "info")
        
        board = self.grid_editor.get_board()
        
        if not SudokuSolver.is_valid_sudoku(board):
            self.log("当前数独无效（有重复数字）。", "error")
            self.set_status("无效数独", is_error=True)
            return
            
        try:
            solver = SudokuSolver(board)
            if solver.solve():
                solution = solver.get_solution()
                self.grid_editor.set_board(solution, is_original=False)
                self.log("成功找到解答！", "success")
                self.set_status("求解成功")
                self.update_stats()
            else:
                self.log("此数独无解。", "error")
                self.set_status("无解", is_error=True)
        except Exception as e:
            self.log(f"求解出错: {e}", "error")

    def clear_all(self):
        self.grid_editor.clear_all()
        self.img_view.delete('all')
        self.screenshot = None
        self.log("面板已清空。", "info")
        self.set_status("Ready")
        self.update_stats()
        
    def update_stats(self):
        board = self.grid_editor.get_board()
        count = np.count_nonzero(board)
        self.set_status(f"当前数字: {count}/81")

def main():
    # 启用高DPI
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
        
    debug = '--debug' in sys.argv or '-d' in sys.argv
    
    root = tk.Tk()
    app = ModernSudokuApp(root, debug=debug)
    root.mainloop()

if __name__ == '__main__':
    main()

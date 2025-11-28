"""
数独求解器 - 赛博朋克 AI 版
Sudoku Solver - Cyberpunk AI Edition
"""
import tkinter as tk
from tkinter import messagebox
import os
import sys
import numpy as np
from gui_cyberpunk import CyberpunkGUI
from screen_selector import ScreenSelector
from knn_recognizer import SudokuOCR_KNN
from train_knn_model import DigitModelTrainer
from sudoku_solver import SudokuSolver

class CyberSudokuApp(CyberpunkGUI):
    def __init__(self, root, debug=False):
        super().__init__(root)
        self.selector = ScreenSelector()
        self.debug = debug
        self.knn_ocr = None
        self.screenshot = None
        
        self.log("Initializing Neural Network...", "INFO")
        self.init_ai_model()
        
    def init_ai_model(self):
        """初始化AI模型"""
        model_path = 'knn_digits_model.xml'
        
        if not os.path.exists(model_path):
            self.log("Model not found. Initiating training sequence...", "WARNING")
            response = messagebox.askyesno(
                "INIT_REQUIRED",
                "Neural Network Model Missing.\n"
                "Initialize training sequence? (Approx. 10s)"
            )
            
            if response:
                self.log("Training model... Please wait.", "INFO")
                try:
                    trainer = DigitModelTrainer()
                    trainer.generate_training_data()
                    trainer.train()
                    self.log("Model training complete.", "SUCCESS")
                except Exception as e:
                    self.log(f"Training failed: {e}", "ERROR")
                    return
            else:
                self.log("AI Model loading aborted.", "ERROR")
                return
                
        try:
            self.knn_ocr = SudokuOCR_KNN(model_path=model_path, debug=self.debug)
            self.log("KNN Model Loaded. Neural Core Online.", "SUCCESS")
        except Exception as e:
            self.log(f"Model load error: {e}", "ERROR")

    def select_area(self):
        """选择区域"""
        self.log("Engaging target selector...", "INFO")
        
        # 最小化
        self.root.iconify()
        
        try:
            area = self.selector.select_area()
        except Exception as e:
            self.root.deiconify()
            self.log(f"Selection failed: {e}", "ERROR")
            return
            
        self.root.deiconify()
        
        if not area:
            self.log("Target selection canceled.", "WARNING")
            return
            
        self.log(f"Target locked: {area}", "INFO")
        self.log("Capturing visual data...", "INFO")
        
        screenshot = ScreenSelector.capture_screen_area(area)
        if not screenshot:
            self.log("Screen capture failed.", "ERROR")
            return
            
        self.screenshot = screenshot
        
        # 显示在雷达视图
        self.radar.set_image(screenshot)
        self.log("Visual data acquired. Ready for analysis.", "SUCCESS")
        
        # 自动识别
        self.ocr_recognize()

    def ocr_recognize(self):
        """执行AI识别"""
        if self.screenshot is None:
            self.log("No visual data. Select target first.", "WARNING")
            return
            
        if self.knn_ocr is None:
            self.init_ai_model()
            if self.knn_ocr is None: return
            
        self.log("Processing matrix data...", "INFO")
        
        try:
            # 识别
            board = self.knn_ocr.recognize_sudoku(self.screenshot)
            
            # 统计
            digit_count = np.count_nonzero(board)
            self.log(f"Analysis complete. Digits detected: {digit_count}", "SUCCESS")
            
            # 更新网格
            self.grid_editor.set_board(board, is_original=True)
            self.update_stats()
            
            # 检查有效性
            if SudokuSolver.is_valid_sudoku(board):
                if digit_count >= 17:
                    self.log("Matrix integrity verified. Ready to solve.", "SUCCESS")
                    # 自动尝试求解
                    self.solve_sudoku(silent=True)
                else:
                    self.log(f"Insufficient data ({digit_count}/17). Manual input required.", "WARNING")
            else:
                self.log("Matrix corruption detected (Invalid Sudoku). Check inputs.", "ERROR")
                
        except Exception as e:
            self.log(f"Analysis error: {e}", "ERROR")

    def solve_sudoku(self, silent=False):
        """求解"""
        if not silent: self.log("Initiating logic solver...", "INFO")
        
        board = self.grid_editor.get_board()
        
        if not SudokuSolver.is_valid_sudoku(board):
            if not silent: self.log("Invalid matrix configuration.", "ERROR")
            return
            
        try:
            solver = SudokuSolver(board)
            if solver.solve():
                solution = solver.get_solution()
                self.grid_editor.set_board(solution, is_original=False)
                self.log("Solution calculated successfully.", "SUCCESS")
                self.update_stats()
                
                # 停止扫描动画
                self.radar.stop_scan()
            else:
                self.log("No valid solution exists.", "ERROR")
        except Exception as e:
            self.log(f"Solver exception: {e}", "ERROR")

    def clear_all(self):
        self.grid_editor.clear_all()
        self.radar.delete('img')
        self.radar.stop_scan()
        self.screenshot = None
        self.log("Buffer cleared. System reset.", "INFO")
        self.update_stats()
        
    def update_stats(self):
        board = self.grid_editor.get_board()
        count = np.count_nonzero(board)
        valid = SudokuSolver.is_valid_sudoku(board)
        status = "VERIFIED" if valid else "CORRUPTED"
        color = COLORS['fg'] if valid else COLORS['error']
        
        self.stats_label.config(
            text=f"DIGITS_FOUND: {count}/81 | INTEGRITY: {status}",
            fg=color
        )

def main():
    import sys
    # 强制启用高DPI适配，防止界面模糊
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
        
    debug = '--debug' in sys.argv or '-d' in sys.argv
    
    root = tk.Tk()
    # 尝试设置窗口图标（如果有的话）
    # root.iconbitmap('icon.ico') 
    
    app = CyberSudokuApp(root, debug=debug)
    root.mainloop()

if __name__ == '__main__':
    main()

"""
数独求解器 - AI版 (KNN)
使用 OpenCV KNN 机器学习模型进行识别，比OCR更准确
"""
import tkinter as tk
from tkinter import messagebox
import os
import sys
import numpy as np
from gui_enhanced import EnhancedSudokuGUI
from screen_selector import ScreenSelector
from knn_recognizer import SudokuOCR_KNN
from train_knn_model import DigitModelTrainer
from sudoku_solver import SudokuSolver

class AI_SudokuApp(EnhancedSudokuGUI):
    def __init__(self, root, debug=False):
        super().__init__(root)
        self.selector = ScreenSelector()
        self.debug = debug
        self.knn_ocr = None
        
        # 初始化AI模型
        self.init_ai_model()
        
    def init_ai_model(self):
        """初始化AI模型，如果不存在则训练"""
        model_path = 'knn_digits_model.xml'
        
        if not os.path.exists(model_path):
            response = messagebox.askyesno(
                "模型未找到",
                "首次运行需要训练AI识别模型（耗时约10秒）。\n"
                "将使用系统字体生成训练数据。\n\n"
                "是否立即开始训练？"
            )
            
            if response:
                self.status_var.set("正在训练AI模型，请稍候...")
                self.root.update()
                
                try:
                    trainer = DigitModelTrainer()
                    trainer.generate_training_data()
                    trainer.train()
                    messagebox.showinfo("成功", "AI模型训练完成！")
                except Exception as e:
                    messagebox.showerror("训练失败", f"无法训练模型: {e}")
                    return
            else:
                self.status_var.set("未加载AI模型")
                return
                
        try:
            self.knn_ocr = SudokuOCR_KNN(model_path=model_path, debug=self.debug)
            self.status_var.set("AI模型加载就绪")
        except Exception as e:
            self.status_var.set(f"模型加载失败: {e}")

    def select_area(self):
        """选择屏幕区域并截图"""
        self.status_var.set("请在屏幕上框选数独区域...")
        self.root.update()
        
        # 最小化主窗口
        self.root.iconify()
        
        # 选择区域
        try:
            area = self.selector.select_area()
        except Exception as e:
            self.root.deiconify()
            messagebox.showerror("错误", f"选择区域失败: {e}")
            return
        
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
        
        # 显示截图
        self.display_image(screenshot)
        
        self.status_var.set(f"截图完成 - 区域大小: {area[2]-area[0]}x{area[3]-area[1]}")
        
        # 自动进行识别
        self.ocr_recognize()

    def display_image(self, image):
        """显示图像"""
        from PIL import ImageTk
        
        # 调整大小
        display_img = image.copy()
        # 保持纵横比缩放
        display_img.thumbnail((480, 480))
        
        photo = ImageTk.PhotoImage(display_img)
        
        self.image_canvas.delete("all")
        # 居中显示
        c_width = self.image_canvas.winfo_width()
        c_height = self.image_canvas.winfo_height()
        if c_width < 10: c_width = 500 # 默认值
        if c_height < 10: c_height = 500
        
        self.image_canvas.create_image(c_width//2, c_height//2, image=photo)
        self.image_canvas.image = photo  # 保持引用

    def ocr_recognize(self):
        """重写识别方法，使用KNN"""
        if self.screenshot is None:
            messagebox.showwarning("提示", "请先选择屏幕区域")
            return
            
        if self.knn_ocr is None:
            self.init_ai_model()
            if self.knn_ocr is None:
                return
        
        self.status_var.set("AI正在识别...")
        self.root.update()
        
        try:
            # 使用KNN识别
            board = self.knn_ocr.recognize_sudoku(self.screenshot)
            
            # 显示识别结果
            self.ocr_text.delete(1.0, tk.END)
            self.ocr_text.insert(tk.END, "AI (KNN) 识别结果:\n\n")
            
            for i in range(9):
                if i % 3 == 0 and i != 0:
                    self.ocr_text.insert(tk.END, "-" * 21 + "\n")
                
                row_text = ""
                for j in range(9):
                    if j % 3 == 0 and j != 0:
                        row_text += "| "
                    row_text += str(board[i][j]) + " "
                self.ocr_text.insert(tk.END, row_text + "\n")
            
            # 统计
            digit_count = np.count_nonzero(board)
            self.ocr_text.insert(tk.END, f"\n识别到 {digit_count} 个数字\n")
            
            # 更新网格
            self.grid_editor.set_board(board, is_original=True)
            
            # 检查有效性
            if SudokuSolver.is_valid_sudoku(board):
                self.status_var.set(f"✓ AI识别完成 - 识别到 {digit_count} 个数字")
                
                if digit_count < 17:
                    messagebox.showwarning("提示", "识别数字较少，请手动补充")
                elif digit_count >= 17:
                     # 尝试自动求解
                    solver = SudokuSolver(board)
                    if solver.solve():
                         self.status_var.set(f"✓ 识别成功并已找到解！")
                    
            else:
                self.status_var.set("⚠️ 识别完成但存在冲突")
                
        except Exception as e:
            messagebox.showerror("识别错误", str(e))
            self.status_var.set("识别失败")

def main():
    import sys
    debug = '--debug' in sys.argv or '-d' in sys.argv
    
    root = tk.Tk()
    root.title("数独求解器 - AI增强版")
    app = AI_SudokuApp(root, debug=debug)
    
    # 自动开始选择区域（如果用户想要更自动化）
    # app.select_area() 
    
    root.mainloop()

if __name__ == '__main__':
    main()

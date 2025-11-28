"""
GUI界面模块
提供数独识别和求解的图形界面
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import numpy as np
from PIL import Image, ImageTk
import cv2


class SudokuGUI:
    """数独求解器GUI"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("数独求解器 - 桌面区域识别")
        self.root.geometry("1000x700")
        
        self.original_board = None
        self.solved_board = None
        self.screenshot = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 按钮区域
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=0, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="选择区域", command=self.select_area, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="求解数独", command=self.solve_sudoku, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="清空", command=self.clear_all, width=15).pack(side=tk.LEFT, padx=5)
        
        # 左侧：原始图像和识别结果
        left_frame = ttk.LabelFrame(main_frame, text="识别结果", padding="10")
        left_frame.grid(row=1, column=0, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.original_canvas = tk.Canvas(left_frame, width=400, height=400, bg='white')
        self.original_canvas.pack()
        
        ttk.Label(left_frame, text="识别的数独:").pack(pady=(10, 5))
        self.original_text = scrolledtext.ScrolledText(left_frame, width=30, height=12, font=('Courier', 10))
        self.original_text.pack()
        
        # 右侧：解题结果
        right_frame = ttk.LabelFrame(main_frame, text="解题结果", padding="10")
        right_frame.grid(row=1, column=1, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.solution_canvas = tk.Canvas(right_frame, width=400, height=400, bg='white')
        self.solution_canvas.pack()
        
        ttk.Label(right_frame, text="求解答案:").pack(pady=(10, 5))
        self.solution_text = scrolledtext.ScrolledText(right_frame, width=30, height=12, font=('Courier', 10))
        self.solution_text.pack()
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # 配置权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
    
    def select_area(self):
        """选择屏幕区域"""
        self.status_var.set("请在屏幕上框选数独区域...")
        self.root.update()
    
    def solve_sudoku(self):
        """求解数独"""
        if self.original_board is None:
            messagebox.showwarning("警告", "请先选择并识别数独区域")
            return
        
        self.status_var.set("正在求解...")
        self.root.update()
    
    def clear_all(self):
        """清空所有内容"""
        self.original_board = None
        self.solved_board = None
        self.screenshot = None
        self.original_canvas.delete("all")
        self.solution_canvas.delete("all")
        self.original_text.delete(1.0, tk.END)
        self.solution_text.delete(1.0, tk.END)
        self.status_var.set("已清空")
    
    def display_board(self, board, text_widget):
        """显示数独板"""
        text_widget.delete(1.0, tk.END)
        for i in range(9):
            if i % 3 == 0 and i != 0:
                text_widget.insert(tk.END, "-" * 21 + "\n")
            
            row_text = ""
            for j in range(9):
                if j % 3 == 0 and j != 0:
                    row_text += "| "
                row_text += str(board[i][j]) + " "
            text_widget.insert(tk.END, row_text + "\n")
    
    def display_image(self, image, canvas):
        """在画布上显示图像"""
        if isinstance(image, np.ndarray):
            image = Image.fromarray(image)
        
        # 调整图像大小
        image.thumbnail((380, 380), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(image)
        
        canvas.delete("all")
        canvas.create_image(200, 200, image=photo)
        canvas.image = photo


def main():
    """主函数"""
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()

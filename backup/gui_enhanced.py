"""
增强版GUI - 支持手动输入和编辑
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import numpy as np
from PIL import Image, ImageTk
import cv2


class SudokuGridEditor(tk.Frame):
    """可编辑的数独网格"""
    
    def __init__(self, parent, on_change=None):
        super().__init__(parent)
        self.on_change = on_change
        self.entries = []
        self.board = np.zeros((9, 9), dtype=int)
        self.original_board = np.zeros((9, 9), dtype=int)
        
        self.setup_grid()
    
    def setup_grid(self):
        """创建9x9的输入网格"""
        # 标题
        title = tk.Label(self, text="数独网格（可编辑）", font=('Arial', 12, 'bold'))
        title.grid(row=0, column=0, columnspan=9, pady=5)
        
        # 创建9x9网格
        for i in range(9):
            row_entries = []
            for j in range(9):
                # 计算边框
                borderwidth = 1
                relief = tk.SOLID
                
                # 3x3宫格的粗边框
                if i % 3 == 0 and i != 0:
                    pady = (3, 0)
                else:
                    pady = (0, 0)
                
                if j % 3 == 0 and j != 0:
                    padx = (3, 0)
                else:
                    padx = (0, 0)
                
                # 创建输入框
                entry = tk.Entry(
                    self,
                    width=3,
                    font=('Arial', 16, 'bold'),
                    justify='center',
                    relief=relief,
                    borderwidth=borderwidth
                )
                entry.grid(row=i+1, column=j, padx=padx, pady=pady, ipady=5)
                
                # 绑定事件
                entry.bind('<KeyRelease>', lambda e, r=i, c=j: self.on_entry_change(r, c))
                entry.bind('<FocusIn>', lambda e, entry=entry: entry.select_range(0, tk.END))
                
                # 只允许输入1-9或删除
                entry.bind('<Key>', self.validate_input)
                
                row_entries.append(entry)
            
            self.entries.append(row_entries)
        
        # 按钮区域
        btn_frame = tk.Frame(self)
        btn_frame.grid(row=10, column=0, columnspan=9, pady=10)
        
        tk.Button(btn_frame, text="清空", command=self.clear_all, width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="重置", command=self.reset_to_original, width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="验证", command=self.validate_board, width=10).pack(side=tk.LEFT, padx=5)
    
    def validate_input(self, event):
        """验证输入"""
        # 允许的按键
        allowed = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 
                   'BackSpace', 'Delete', 'Left', 'Right', 'Up', 'Down', 
                   'Tab', 'Return']
        
        if event.keysym not in allowed:
            return 'break'
    
    def on_entry_change(self, row, col):
        """输入框内容改变"""
        entry = self.entries[row][col]
        value = entry.get().strip()
        
        # 只保留第一个字符
        if len(value) > 1:
            value = value[0]
            entry.delete(0, tk.END)
            entry.insert(0, value)
        
        # 验证是否为1-9
        if value and not value.isdigit():
            entry.delete(0, tk.END)
            value = ''
        
        if value and (int(value) < 1 or int(value) > 9):
            entry.delete(0, tk.END)
            value = ''
        
        # 更新board
        self.board[row][col] = int(value) if value else 0
        
        # 更新颜色
        self.update_cell_color(row, col)
        
        # 回调
        if self.on_change:
            self.on_change()
    
    def update_cell_color(self, row, col):
        """更新单元格颜色"""
        entry = self.entries[row][col]
        value = self.board[row][col]
        
        if value == 0:
            # 空格 - 白色
            entry.config(bg='white', fg='black')
        elif self.original_board[row][col] != 0:
            # 原始数字 - 浅蓝色
            entry.config(bg='#E3F2FD', fg='#1976D2')
        else:
            # 用户输入 - 浅绿色
            entry.config(bg='#E8F5E9', fg='#388E3C')
    
    def set_board(self, board, is_original=True):
        """设置数独板"""
        self.board = board.copy()
        if is_original:
            self.original_board = board.copy()
        
        # 更新显示
        for i in range(9):
            for j in range(9):
                entry = self.entries[i][j]
                value = board[i][j]
                
                entry.delete(0, tk.END)
                if value != 0:
                    entry.insert(0, str(value))
                
                self.update_cell_color(i, j)
    
    def get_board(self):
        """获取当前数独板"""
        return self.board.copy()
    
    def clear_all(self):
        """清空所有"""
        self.set_board(np.zeros((9, 9), dtype=int), is_original=True)
    
    def reset_to_original(self):
        """重置到原始状态"""
        self.set_board(self.original_board, is_original=False)
    
    def validate_board(self):
        """验证数独有效性"""
        from sudoku_solver import SudokuSolver
        
        if SudokuSolver.is_valid_sudoku(self.board):
            digit_count = np.count_nonzero(self.board)
            messagebox.showinfo("验证结果", f"✓ 数独有效\n已填入 {digit_count} 个数字")
        else:
            messagebox.showerror("验证结果", "✗ 数独无效\n存在重复的数字")


class EnhancedSudokuGUI:
    """增强版数独GUI"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("数独求解器 - 增强版（支持手动编辑）")
        self.root.geometry("1400x800")
        
        self.screenshot = None
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        # 主容器
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧面板 - 图像和OCR
        left_panel = ttk.Frame(main_container)
        main_container.add(left_panel, weight=1)
        
        # 右侧面板 - 可编辑网格和求解
        right_panel = ttk.Frame(main_container)
        main_container.add(right_panel, weight=1)
        
        # === 左侧面板 ===
        # 按钮区
        btn_frame = ttk.Frame(left_panel)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="📷 选择区域", command=self.select_area, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🔍 OCR识别", command=self.ocr_recognize, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="✏️ 手动输入", command=self.manual_input, width=15).pack(side=tk.LEFT, padx=5)
        
        # 图像显示
        img_frame = ttk.LabelFrame(left_panel, text="截图预览", padding=10)
        img_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.image_canvas = tk.Canvas(img_frame, width=500, height=500, bg='white')
        self.image_canvas.pack()
        
        # OCR结果
        ocr_frame = ttk.LabelFrame(left_panel, text="OCR识别结果", padding=10)
        ocr_frame.pack(fill=tk.BOTH, pady=5)
        
        self.ocr_text = scrolledtext.ScrolledText(ocr_frame, width=50, height=12, font=('Courier', 10))
        self.ocr_text.pack()
        
        # === 右侧面板 ===
        # 可编辑网格
        grid_frame = ttk.LabelFrame(right_panel, text="数独编辑器", padding=10)
        grid_frame.pack(pady=10)
        
        self.grid_editor = SudokuGridEditor(grid_frame, on_change=self.on_grid_change)
        self.grid_editor.pack()
        
        # 操作按钮
        action_frame = ttk.Frame(right_panel)
        action_frame.pack(pady=10)
        
        ttk.Button(action_frame, text="🧩 求解数独", command=self.solve_sudoku, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="💾 导出结果", command=self.export_result, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="🗑️ 清空所有", command=self.clear_all, width=15).pack(side=tk.LEFT, padx=5)
        
        # 求解结果
        result_frame = ttk.LabelFrame(right_panel, text="求解结果", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, width=50, height=15, font=('Courier', 10))
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪 - 可以选择区域或直接手动输入")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 统计信息
        self.stats_var = tk.StringVar(value="已填入: 0/81")
        stats_label = ttk.Label(self.root, textvariable=self.stats_var)
        stats_label.pack(side=tk.BOTTOM, fill=tk.X)
    
    def select_area(self):
        """选择屏幕区域"""
        self.status_var.set("请在屏幕上框选数独区域...")
    
    def ocr_recognize(self):
        """OCR识别"""
        if self.screenshot is None:
            messagebox.showwarning("提示", "请先选择屏幕区域")
            return
        
        self.status_var.set("OCR识别中...")
        # OCR识别逻辑...
    
    def manual_input(self):
        """手动输入模式"""
        self.grid_editor.clear_all()
        self.status_var.set("手动输入模式 - 请在网格中输入数字")
        messagebox.showinfo("手动输入", 
                           "请在右侧网格中输入数独数字\n\n"
                           "提示:\n"
                           "• 只能输入1-9\n"
                           "• 蓝色=OCR识别的数字\n"
                           "• 绿色=手动输入的数字\n"
                           "• 可随时修改")
    
    def solve_sudoku(self):
        """求解数独"""
        from sudoku_solver import SudokuSolver
        
        board = self.grid_editor.get_board()
        
        # 验证
        if not SudokuSolver.is_valid_sudoku(board):
            messagebox.showerror("错误", "数独无效，请检查是否有重复数字")
            return
        
        digit_count = np.count_nonzero(board)
        if digit_count < 17:
            messagebox.showwarning("警告", f"数字太少({digit_count}个)，可能无法求解或有多个解")
        
        self.status_var.set("求解中...")
        self.root.update()
        
        try:
            solver = SudokuSolver(board)
            
            if solver.solve():
                solution = solver.get_solution()
                
                # 显示结果
                self.result_text.delete(1.0, tk.END)
                self.result_text.insert(tk.END, "求解成功！\n\n")
                
                for i in range(9):
                    if i % 3 == 0 and i != 0:
                        self.result_text.insert(tk.END, "-" * 21 + "\n")
                    
                    row_text = ""
                    for j in range(9):
                        if j % 3 == 0 and j != 0:
                            row_text += "| "
                        row_text += str(solution[i][j]) + " "
                    self.result_text.insert(tk.END, row_text + "\n")
                
                # 更新网格显示
                self.grid_editor.set_board(solution, is_original=False)
                
                self.status_var.set("✓ 求解成功!")
                messagebox.showinfo("成功", "数独求解成功！")
            else:
                self.status_var.set("✗ 无解")
                messagebox.showerror("失败", "该数独无解，请检查输入是否正确")
        
        except Exception as e:
            messagebox.showerror("错误", f"求解失败: {str(e)}")
            self.status_var.set("求解失败")
    
    def export_result(self):
        """导出结果"""
        board = self.grid_editor.get_board()
        
        # 保存为文本
        with open('sudoku_result.txt', 'w', encoding='utf-8') as f:
            for i in range(9):
                if i % 3 == 0 and i != 0:
                    f.write("-" * 21 + "\n")
                
                row_text = ""
                for j in range(9):
                    if j % 3 == 0 and j != 0:
                        row_text += "| "
                    row_text += str(board[i][j]) + " "
                f.write(row_text + "\n")
        
        messagebox.showinfo("导出成功", "结果已保存到 sudoku_result.txt")
    
    def clear_all(self):
        """清空所有"""
        self.grid_editor.clear_all()
        self.screenshot = None
        self.image_canvas.delete("all")
        self.ocr_text.delete(1.0, tk.END)
        self.result_text.delete(1.0, tk.END)
        self.status_var.set("已清空")
        self.update_stats()
    
    def on_grid_change(self):
        """网格改变"""
        self.update_stats()
    
    def update_stats(self):
        """更新统计"""
        board = self.grid_editor.get_board()
        filled = np.count_nonzero(board)
        self.stats_var.set(f"已填入: {filled}/81")


def main():
    """主函数"""
    root = tk.Tk()
    app = EnhancedSudokuGUI(root)
    
    messagebox.showinfo(
        "增强版数独求解器",
        "功能说明:\n\n"
        "1. 📷 选择区域 - 截取屏幕上的数独\n"
        "2. 🔍 OCR识别 - 自动识别数字（可能不准确）\n"
        "3. ✏️ 手动输入 - 直接在网格中输入\n"
        "4. 🧩 求解数独 - 自动求解\n\n"
        "提示:\n"
        "• OCR识别后可手动修正错误\n"
        "• 蓝色=OCR识别，绿色=手动输入\n"
        "• 支持随时编辑和验证"
    )
    
    root.mainloop()


if __name__ == '__main__':
    main()

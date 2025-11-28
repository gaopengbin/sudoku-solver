"""
交互式数独输入工具
显示数独图片，让用户边看边输入，比OCR更准确更快
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk, ImageDraw
import numpy as np
from gui_enhanced import SudokuGridEditor
from sudoku_solver import SudokuSolver


class InteractiveSudokuInput:
    """交互式数独输入界面"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("交互式数独输入 - 边看边输入")
        self.root.geometry("1200x700")
        
        self.image = None
        self.photo = None
        self.current_cell = (0, 0)
        
        self.setup_ui()
    
    def setup_ui(self):
        """设置UI"""
        # 主容器
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧 - 图片显示
        left_panel = ttk.Frame(main_container)
        main_container.add(left_panel, weight=1)
        
        # 右侧 - 输入网格
        right_panel = ttk.Frame(main_container)
        main_container.add(right_panel, weight=1)
        
        # === 左侧面板 ===
        # 工具栏
        toolbar = ttk.Frame(left_panel)
        toolbar.pack(pady=5)
        
        ttk.Button(toolbar, text="📁 打开图片", command=self.load_image, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="📋 从剪贴板", command=self.paste_from_clipboard, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="🔍 放大", command=self.zoom_in, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="🔍 缩小", command=self.zoom_out, width=10).pack(side=tk.LEFT, padx=5)
        
        # 图片显示区域
        img_frame = ttk.LabelFrame(left_panel, text="数独图片 - 对照此图输入", padding=10)
        img_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # 创建滚动区域
        canvas_frame = ttk.Frame(img_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # 滚动条
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 画布
        self.image_canvas = tk.Canvas(
            canvas_frame,
            bg='white',
            xscrollcommand=h_scrollbar.set,
            yscrollcommand=v_scrollbar.set
        )
        self.image_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        h_scrollbar.config(command=self.image_canvas.xview)
        v_scrollbar.config(command=self.image_canvas.yview)
        
        # 提示信息
        tip_frame = ttk.Frame(left_panel)
        tip_frame.pack(pady=5)
        
        tip_text = ("💡 提示：对照左侧图片，在右侧网格中输入数字\n"
                   "使用方向键或Tab键快速移动，只需输入看到的数字")
        ttk.Label(tip_frame, text=tip_text, foreground='blue').pack()
        
        # === 右侧面板 ===
        # 标题
        title = ttk.Label(right_panel, text="数独输入网格", font=('Arial', 14, 'bold'))
        title.pack(pady=10)
        
        # 当前位置提示
        self.position_var = tk.StringVar(value="当前位置: 行1, 列1")
        position_label = ttk.Label(right_panel, textvariable=self.position_var, font=('Arial', 11))
        position_label.pack(pady=5)
        
        # 网格编辑器
        grid_frame = ttk.Frame(right_panel)
        grid_frame.pack(pady=10)
        
        self.grid_editor = SudokuGridEditor(grid_frame, on_change=self.on_grid_change)
        self.grid_editor.pack()
        
        # 绑定焦点事件
        for i in range(9):
            for j in range(9):
                entry = self.grid_editor.entries[i][j]
                entry.bind('<FocusIn>', lambda e, r=i, c=j: self.on_cell_focus(r, c))
        
        # 操作按钮
        btn_frame = ttk.Frame(right_panel)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="✓ 验证", command=self.validate, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🧩 求解", command=self.solve, width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ 清空", command=self.clear, width=12).pack(side=tk.LEFT, padx=5)
        
        # 结果显示
        result_frame = ttk.LabelFrame(right_panel, text="求解结果", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.result_text = tk.Text(result_frame, width=30, height=12, font=('Courier', 10))
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # 统计信息
        self.stats_var = tk.StringVar(value="已填入: 0/81")
        stats_label = ttk.Label(right_panel, textvariable=self.stats_var, font=('Arial', 10))
        stats_label.pack(pady=5)
        
        # 状态栏
        self.status_var = tk.StringVar(value="请打开数独图片或从剪贴板粘贴")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 绑定键盘快捷键
        self.root.bind('<Control-o>', lambda e: self.load_image())
        self.root.bind('<Control-v>', lambda e: self.paste_from_clipboard())
        self.root.bind('<Control-s>', lambda e: self.solve())
        
        self.zoom_level = 1.0
    
    def load_image(self):
        """加载图片"""
        file_path = filedialog.askopenfilename(
            title="选择数独图片",
            filetypes=[
                ("图片文件", "*.png *.jpg *.jpeg *.bmp *.gif"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.image = Image.open(file_path)
                self.display_image()
                self.status_var.set(f"已加载图片: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"无法加载图片: {e}")
    
    def paste_from_clipboard(self):
        """从剪贴板粘贴"""
        try:
            from PIL import ImageGrab
            self.image = ImageGrab.grabclipboard()
            
            if self.image is None:
                messagebox.showwarning("提示", "剪贴板中没有图片")
                return
            
            self.display_image()
            self.status_var.set("已从剪贴板粘贴图片")
        except Exception as e:
            messagebox.showerror("错误", f"无法粘贴图片: {e}")
    
    def display_image(self):
        """显示图片"""
        if self.image is None:
            return
        
        # 调整大小
        display_img = self.image.copy()
        
        # 应用缩放
        new_width = int(display_img.width * self.zoom_level)
        new_height = int(display_img.height * self.zoom_level)
        display_img = display_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # 绘制网格辅助线（可选）
        draw = ImageDraw.Draw(display_img)
        cell_w = new_width / 9
        cell_h = new_height / 9
        
        for i in range(10):
            # 横线
            y = int(i * cell_h)
            width = 3 if i % 3 == 0 else 1
            draw.line([(0, y), (new_width, y)], fill='red', width=width)
            
            # 竖线
            x = int(i * cell_w)
            draw.line([(x, 0), (x, new_height)], fill='red', width=width)
        
        # 高亮当前单元格
        r, c = self.current_cell
        x1 = int(c * cell_w)
        y1 = int(r * cell_h)
        x2 = int((c + 1) * cell_w)
        y2 = int((r + 1) * cell_h)
        draw.rectangle([x1, y1, x2, y2], outline='yellow', width=3)
        
        self.photo = ImageTk.PhotoImage(display_img)
        
        # 更新画布
        self.image_canvas.delete("all")
        self.image_canvas.create_image(0, 0, anchor=tk.NW, image=self.photo)
        self.image_canvas.config(scrollregion=self.image_canvas.bbox(tk.ALL))
    
    def zoom_in(self):
        """放大"""
        self.zoom_level *= 1.2
        self.display_image()
    
    def zoom_out(self):
        """缩小"""
        self.zoom_level /= 1.2
        self.display_image()
    
    def on_cell_focus(self, row, col):
        """单元格获得焦点"""
        self.current_cell = (row, col)
        self.position_var.set(f"当前位置: 行{row+1}, 列{col+1}")
        self.display_image()
    
    def on_grid_change(self):
        """网格内容改变"""
        board = self.grid_editor.get_board()
        filled = np.count_nonzero(board)
        self.stats_var.set(f"已填入: {filled}/81")
    
    def validate(self):
        """验证数独"""
        self.grid_editor.validate_board()
    
    def solve(self):
        """求解数独"""
        board = self.grid_editor.get_board()
        
        # 验证
        if not SudokuSolver.is_valid_sudoku(board):
            messagebox.showerror("错误", "数独无效，请检查是否有重复数字")
            return
        
        digit_count = np.count_nonzero(board)
        if digit_count < 17:
            messagebox.showwarning("警告", f"数字太少({digit_count}个)，可能无法求解")
        
        self.status_var.set("求解中...")
        self.root.update()
        
        try:
            solver = SudokuSolver(board)
            
            if solver.solve():
                solution = solver.get_solution()
                
                # 显示结果
                self.result_text.delete(1.0, tk.END)
                self.result_text.insert(tk.END, "✓ 求解成功！\n\n")
                
                for i in range(9):
                    if i % 3 == 0 and i != 0:
                        self.result_text.insert(tk.END, "-" * 21 + "\n")
                    
                    row_text = ""
                    for j in range(9):
                        if j % 3 == 0 and j != 0:
                            row_text += "| "
                        row_text += str(solution[i][j]) + " "
                    self.result_text.insert(tk.END, row_text + "\n")
                
                # 更新网格
                self.grid_editor.set_board(solution, is_original=False)
                
                self.status_var.set("✓ 求解成功!")
                messagebox.showinfo("成功", "数独求解成功！")
            else:
                self.status_var.set("✗ 无解")
                messagebox.showerror("失败", "该数独无解")
        
        except Exception as e:
            messagebox.showerror("错误", f"求解失败: {e}")
            self.status_var.set("求解失败")
    
    def clear(self):
        """清空"""
        self.grid_editor.clear_all()
        self.result_text.delete(1.0, tk.END)
        self.status_var.set("已清空")


def main():
    """主函数"""
    root = tk.Tk()
    app = InteractiveSudokuInput(root)
    
    messagebox.showinfo(
        "交互式数独输入",
        "🎯 比OCR更快更准确的方法！\n\n"
        "使用方法：\n"
        "1. 打开数独图片（Ctrl+O）\n"
        "   或从剪贴板粘贴（Ctrl+V）\n\n"
        "2. 对照左侧图片，在右侧网格输入数字\n"
        "   • 左侧有红色辅助网格线\n"
        "   • 黄色框显示当前输入位置\n"
        "   • 可以放大/缩小图片\n\n"
        "3. 使用Tab或方向键快速移动\n\n"
        "4. 输入完成后点击'求解'(Ctrl+S)\n\n"
        "💡 此方法比OCR识别更快更准确！"
    )
    
    root.mainloop()


if __name__ == '__main__':
    main()

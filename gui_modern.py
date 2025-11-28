"""
现代专业风格 GUI 界面
Modern Professional Dark Theme (VS Code Style)
"""
import tkinter as tk
from tkinter import ttk, scrolledtext
import numpy as np
from PIL import ImageTk, Image, ImageDraw, ImageFont
import time
import os
import sys

# ----------------------
# 现代深色主题配色 (护眼)
# ----------------------
THEME = {
    'bg': '#1e1e1e',           # 主背景 (深灰)
    'panel': '#252526',        # 面板背景
    'sidebar': '#2d2d30',      # 侧边栏
    'fg': '#cccccc',           # 主文字 (柔和白)
    'fg_dim': '#858585',       # 次要文字 (灰)
    'accent': '#007acc',       # 强调色 (专业蓝)
    'accent_hover': '#0062a3', # 强调色悬停
    'border': '#3e3e42',       # 边框
    'input_bg': '#3c3c3c',     # 输入框背景
    'success': '#4ec9b0',      # 成功色 (柔和青)
    'warning': '#dcdcaa',      # 警告色 (柔和黄)
    'error': '#f48771'         # 错误色 (柔和红)
}

FONTS = {
    'header': ('Segoe UI', 14, 'bold'),
    'ui': ('Segoe UI', 10),
    'mono': ('Consolas', 10),
    'digit': ('Consolas', 16, 'bold'),
}

class ModernButton(tk.Frame):
    """现代风格扁平按钮"""
    def __init__(self, parent, text, command, width=120, height=35, kind='primary'):
        bg_color = THEME['accent'] if kind == 'primary' else THEME['panel']
        self.base_color = bg_color
        self.hover_color = THEME['accent_hover'] if kind == 'primary' else '#3e3e42'
        
        super().__init__(parent, width=width, height=height, bg=self.base_color, cursor='hand2')
        self.pack_propagate(False)
        
        self.lbl = tk.Label(self, text=text, bg=self.base_color, fg='#ffffff', font=FONTS['ui'], cursor='hand2')
        self.lbl.place(relx=0.5, rely=0.5, anchor='center')
        
        self.command = command
        
        # 绑定事件
        for widget in [self, self.lbl]:
            widget.bind('<Enter>', self.on_enter)
            widget.bind('<Leave>', self.on_leave)
            widget.bind('<Button-1>', self.on_click)
            
    def on_enter(self, e):
        self.config(bg=self.hover_color)
        self.lbl.config(bg=self.hover_color)
        
    def on_leave(self, e):
        self.config(bg=self.base_color)
        self.lbl.config(bg=self.base_color)
        
    def on_click(self, e):
        self.command()

class ModernGrid(tk.Frame):
    """现代风格网格"""
    def __init__(self, parent, on_change=None):
        super().__init__(parent, bg=THEME['bg'])
        self.on_change = on_change
        self.entries = []
        self.board = np.zeros((9, 9), dtype=int)
        self.original_board = np.zeros((9, 9), dtype=int)
        self.setup_grid()
        
    def setup_grid(self):
        # 外部容器添加边框
        container = tk.Frame(self, bg=THEME['border'], padx=1, pady=1)
        container.pack()
        
        inner = tk.Frame(container, bg=THEME['bg'])
        inner.pack()
        
        # 定义单元格大小 (像素)
        CELL_SIZE = 42
        
        for i in range(9):
            row_entries = []
            for j in range(9):
                # 3x3 宫格分隔
                pad_top = 0
                pad_left = 0
                if i % 3 == 0 and i != 0: pad_top = 4
                if j % 3 == 0 and j != 0: pad_left = 4
                
                # 外层容器处理宫格间距
                outer_frame = tk.Frame(inner, bg=THEME['bg'])
                outer_frame.grid(row=i, column=j, pady=(pad_top, 1), padx=(pad_left, 1))
                
                # 固定大小的单元格容器，强制正方形
                cell_frame = tk.Frame(outer_frame, bg=THEME['input_bg'], width=CELL_SIZE, height=CELL_SIZE)
                cell_frame.pack()
                cell_frame.pack_propagate(False) # 禁止自动调整大小
                
                entry = tk.Entry(
                    cell_frame,
                    font=('Consolas', 18, 'bold'), # 稍微加大字体
                    justify='center',
                    bg=THEME['input_bg'],
                    fg=THEME['fg'],
                    insertbackground=THEME['fg'],
                    relief='flat',
                    bd=0
                )
                # 使用 place 居中填满
                entry.place(relx=0.5, rely=0.5, anchor='center', relwidth=0.9, relheight=0.9)
                
                entry.bind('<KeyRelease>', lambda e, r=i, c=j: self.on_entry_change(r, c))
                entry.bind('<FocusIn>', lambda e, en=entry, cf=cell_frame: self.on_focus(en, cf))
                entry.bind('<FocusOut>', lambda e, en=entry, cf=cell_frame: self.on_unfocus(en, cf))
                
                # 保存引用，这里我们保存 entry 和它的容器以便改变颜色
                entry.cell_frame = cell_frame
                row_entries.append(entry)
            self.entries.append(row_entries)
    
    def on_focus(self, entry, cell_frame):
        entry.config(bg='#333333')
        cell_frame.config(bg='#333333')
        
    def on_unfocus(self, entry, cell_frame):
        entry.config(bg=THEME['input_bg'])
        cell_frame.config(bg=THEME['input_bg'])

    def on_entry_change(self, row, col):
        entry = self.entries[row][col]
        value = entry.get().strip()
        if len(value) > 1:
            value = value[-1]
            entry.delete(0, tk.END)
            entry.insert(0, value)
            
        self.board[row][col] = int(value) if value else 0
        self.update_cell_color(row, col)
        if self.on_change: self.on_change()

    def update_cell_color(self, row, col):
        entry = self.entries[row][col]
        value = self.board[row][col]
        
        if value == 0:
            entry.config(fg=THEME['fg'])
        elif self.original_board[row][col] != 0:
            # AI识别数字 - 强调色
            entry.config(fg=THEME['accent']) # 蓝色
            entry.config(font=('Consolas', 18, 'bold'))
        else:
            # 手动输入数字 - 成功色
            entry.config(fg=THEME['success']) # 青绿色
            entry.config(font=('Consolas', 18))

    def set_board(self, board, is_original=True):
        self.board = board.copy()
        if is_original: self.original_board = board.copy()
        for i in range(9):
            for j in range(9):
                entry = self.entries[i][j]
                entry.delete(0, tk.END)
                val = board[i][j]
                if val != 0: entry.insert(0, str(val))
                self.update_cell_color(i, j)
    
    def get_board(self): return self.board.copy()
    def clear_all(self): self.set_board(np.zeros((9,9), int), True)

class SmoothView(tk.Canvas):
    """平滑的图像显示区"""
    def __init__(self, parent, width=400, height=400):
        super().__init__(parent, width=width, height=height, bg='#000000', highlightthickness=0)
        self.scan_line_y = 0
        self.scanning = False
        
    def set_image(self, image):
        w, h = image.size
        scale = min(self.width/w, self.height/h)
        new_w, new_h = int(w*scale), int(h*scale)
        img = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        self.image_ref = ImageTk.PhotoImage(img)
        self.delete('all')
        # 居中
        cx, cy = self.winfo_reqwidth()/2, self.winfo_reqheight()/2
        self.create_image(cx, cy, image=self.image_ref)

    def show_scan_effect(self):
        """只扫描一次的优雅动画"""
        self.scan_line_y = 0
        self.scanning = True
        self.animate_scan()

    def animate_scan(self):
        if not self.scanning: 
            self.delete('scan_line')
            return
            
        self.delete('scan_line')
        h = self.winfo_height()
        w = self.winfo_width()
        
        # 柔和的蓝色扫描线
        self.create_line(0, self.scan_line_y, w, self.scan_line_y, fill=THEME['accent'], width=2, tags='scan_line')
        
        self.scan_line_y += 8
        if self.scan_line_y > h:
            self.scanning = False
            self.delete('scan_line')
        else:
            self.after(16, self.animate_scan)

    @property
    def width(self): return self.winfo_reqwidth()
    @property
    def height(self): return self.winfo_reqheight()

def resource_path(relative_path):
    """获取资源绝对路径，适用于开发环境和PyInstaller打包环境"""
    try:
        # PyInstaller创建的临时文件夹
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class ModernGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Solver AI - Pro")
        self.root.geometry("1000x700")
        self.root.configure(bg=THEME['bg'])
        
        # 设置窗口图标
        try:
            # 优先尝试加载 .ico (Windows原生支持更好)
            ico_path = resource_path("icon.ico")
            if os.path.exists(ico_path):
                self.root.iconbitmap(ico_path)
            else:
                # 回退到 .png
                png_path = resource_path("favicon-32x32.png")
                if os.path.exists(png_path):
                    icon = tk.PhotoImage(file=png_path)
                    self.root.iconphoto(True, icon)
        except Exception as e:
            # 在非控制台模式下看不到这个print，但为了逻辑完整保留
            print(f"加载图标失败: {e}")
        
        self.setup_ui()
        
    def setup_ui(self):
        # 1. 侧边栏 (操作区)
        sidebar = tk.Frame(self.root, bg=THEME['sidebar'], width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # 标题
        tk.Label(sidebar, text="SUDOKU AI", font=('Segoe UI', 20, 'bold'), bg=THEME['sidebar'], fg=THEME['accent']).pack(pady=(30, 5), padx=20, anchor='w')
        tk.Label(sidebar, text="Professional Edition", font=('Segoe UI', 10), bg=THEME['sidebar'], fg=THEME['fg_dim']).pack(pady=(0, 30), padx=20, anchor='w')
        
        # 按钮组
        btn_container = tk.Frame(sidebar, bg=THEME['sidebar'])
        btn_container.pack(fill=tk.X, padx=20)
        
        tk.Label(btn_container, text="Input", font=('Segoe UI', 9, 'bold'), bg=THEME['sidebar'], fg=THEME['fg_dim']).pack(anchor='w', pady=(10, 5))
        ModernButton(btn_container, "📷 截取屏幕", self.select_area, width=210, kind='primary').pack(pady=5)
        
        tk.Label(btn_container, text="Actions", font=('Segoe UI', 9, 'bold'), bg=THEME['sidebar'], fg=THEME['fg_dim']).pack(anchor='w', pady=(20, 5))
        ModernButton(btn_container, "🤖 AI 识别", self.ocr_recognize, width=210, kind='secondary').pack(pady=5)
        ModernButton(btn_container, "🧩 立即求解", self.solve_sudoku, width=210, kind='primary').pack(pady=5)
        ModernButton(btn_container, "🗑️ 清空面板", self.clear_all, width=210, kind='secondary').pack(pady=5)
        
        # 状态区
        self.status_frame = tk.Frame(sidebar, bg=THEME['sidebar'])
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=20)
        
        self.stat_lbl = tk.Label(self.status_frame, text="Ready", font=FONTS['ui'], bg=THEME['sidebar'], fg=THEME['fg'])
        self.stat_lbl.pack(anchor='w')

        # 2. 主内容区
        content = tk.Frame(self.root, bg=THEME['bg'])
        content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # 分左右两栏
        grid_frame = tk.Frame(content, bg=THEME['bg'])
        grid_frame.pack(fill=tk.BOTH, expand=True)
        
        # 左：图片预览
        preview_panel = tk.Frame(grid_frame, bg=THEME['bg'])
        preview_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        tk.Label(preview_panel, text="Original Image", font=FONTS['ui'], bg=THEME['bg'], fg=THEME['fg_dim']).pack(anchor='w', pady=(0, 10))
        
        # 预览容器（带边框）
        preview_border = tk.Frame(preview_panel, bg=THEME['border'], padx=1, pady=1)
        preview_border.pack(fill=tk.BOTH, expand=True)
        self.img_view = SmoothView(preview_border, width=350, height=350)
        self.img_view.pack(fill=tk.BOTH, expand=True)
        
        # 右：数字网格
        matrix_panel = tk.Frame(grid_frame, bg=THEME['bg'])
        matrix_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(15, 0))
        
        tk.Label(matrix_panel, text="Digital Matrix", font=FONTS['ui'], bg=THEME['bg'], fg=THEME['fg_dim']).pack(anchor='w', pady=(0, 10))
        self.grid_editor = ModernGrid(matrix_panel, on_change=self.update_stats)
        self.grid_editor.pack()
        
        # 3. 底部日志
        log_container = tk.Frame(content, bg=THEME['bg'])
        log_container.pack(fill=tk.X, pady=(20, 0))
        
        tk.Label(log_container, text="System Log", font=FONTS['ui'], bg=THEME['bg'], fg=THEME['fg_dim']).pack(anchor='w', pady=(0, 5))
        self.log_text = scrolledtext.ScrolledText(
            log_container, height=5, bg=THEME['panel'], fg=THEME['fg'],
            font=FONTS['mono'], relief='flat', bd=0
        )
        self.log_text.pack(fill=tk.X)

    def log(self, msg, level='info'):
        self.log_text.config(state='normal')
        timestamp = time.strftime("%H:%M:%S")
        
        color = THEME['fg']
        if level == 'error': color = THEME['error']
        elif level == 'success': color = THEME['success']
        
        tag = level
        self.log_text.tag_config(tag, foreground=color)
        
        self.log_text.insert(tk.END, f"[{timestamp}] {msg}\n", tag)
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
        self.root.update()

    def set_status(self, msg, is_error=False):
        color = THEME['error'] if is_error else THEME['success']
        self.stat_lbl.config(text=msg, fg=color)

    # 占位
    def select_area(self): pass
    def ocr_recognize(self): pass
    def solve_sudoku(self): pass
    def clear_all(self): pass
    def update_stats(self): pass

if __name__ == '__main__':
    root = tk.Tk()
    app = ModernGUI(root)
    root.mainloop()

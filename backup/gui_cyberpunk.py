"""
赛博朋克风格 GUI 界面
Cyberpunk / Hacker Style Interface for Sudoku Solver
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import numpy as np
from PIL import Image, ImageTk, ImageDraw, ImageFont
import time
import math

# ----------------------
# 样式配置
# ----------------------
COLORS = {
    'bg': '#050505',          # 极深黑
    'panel_bg': '#0a0a0a',    # 面板黑
    'fg': '#00ff41',          # 黑客绿
    'fg_dim': '#008f11',      # 暗绿
    'accent': '#00f3ff',      # 赛博蓝 (用于识别结果)
    'text': '#e0e0e0',        # 白字
    'grid_line': '#1a1a1a',   # 网格线
    'btn_bg': '#0f0f0f',      # 按钮黑
    'btn_hover': '#1f1f1f',   # 按钮悬停
    'error': '#ff0055'        # 错误红
}

FONTS = {
    'title': ('Consolas', 16, 'bold'),
    'main': ('Consolas', 10),
    'digit': ('Consolas', 18, 'bold'),
    'log': ('Consolas', 9)
}

class CyberButton(tk.Canvas):
    """自定义赛博朋克风格按钮"""
    def __init__(self, parent, text, command, width=120, height=40, color=COLORS['fg']):
        super().__init__(parent, width=width, height=height, bg=COLORS['bg'], highlightthickness=0)
        self.text = text
        self.command = command
        self.width = width
        self.height = height
        self.base_color = color
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_click)
        self.bind('<ButtonRelease-1>', self.on_release)
        
        self.draw()
        
    def draw(self, state='normal'):
        self.delete('all')
        
        # 边框颜色
        color = self.base_color
        fill = COLORS['bg']
        text_color = color
        
        if state == 'hover':
            fill = '#111111'
            # 发光效果
            self.create_rectangle(2, 2, self.width-2, self.height-2, outline=color, width=2)
            self.create_line(0, 0, 10, 0, fill=color, width=2)
            self.create_line(0, 0, 0, 10, fill=color, width=2)
            self.create_line(self.width, self.height, self.width-10, self.height, fill=color, width=2)
            self.create_line(self.width, self.height, self.width, self.height-10, fill=color, width=2)
        elif state == 'click':
            fill = '#222222'
            text_color = '#ffffff'
            self.create_rectangle(2, 2, self.width-2, self.height-2, outline=color, width=2, fill=color)
            text_color = COLORS['bg']
        else:
            # 正常态：角落装饰
            self.create_line(0, 0, 10, 0, fill=color, width=1)
            self.create_line(0, 0, 0, 10, fill=color, width=1)
            self.create_line(self.width-1, self.height-1, self.width-11, self.height-1, fill=color, width=1)
            self.create_line(self.width-1, self.height-1, self.width-1, self.height-11, fill=color, width=1)
            self.create_rectangle(5, 5, self.width-5, self.height-5, outline='#333333', width=1)
            
        self.create_text(self.width/2, self.height/2, text=self.text, fill=text_color, font=FONTS['main'])

    def on_enter(self, e): self.draw('hover')
    def on_leave(self, e): self.draw('normal')
    def on_click(self, e): self.draw('click'); self.command()
    def on_release(self, e): self.draw('hover')

class MatrixGrid(tk.Frame):
    """赛博矩阵数字网格"""
    def __init__(self, parent, on_change=None):
        super().__init__(parent, bg=COLORS['panel_bg'])
        self.on_change = on_change
        self.entries = []
        self.board = np.zeros((9, 9), dtype=int)
        self.original_board = np.zeros((9, 9), dtype=int)
        self.setup_grid()
        
    def setup_grid(self):
        # 外框装饰
        tk.Frame(self, bg=COLORS['fg_dim'], height=2).grid(row=0, column=0, columnspan=11, sticky='ew', pady=(0, 10))
        
        for i in range(9):
            row_entries = []
            for j in range(9):
                # 装饰性间隔
                padx = (1, 1)
                pady = (1, 1)
                if j % 3 == 0 and j != 0: padx = (8, 1)
                if i % 3 == 0 and i != 0: pady = (8, 1)
                
                entry = tk.Entry(
                    self,
                    width=2,
                    font=FONTS['digit'],
                    justify='center',
                    bg='#0f0f0f',
                    fg=COLORS['fg'],
                    insertbackground=COLORS['fg'], # 光标颜色
                    relief='flat',
                    highlightthickness=1,
                    highlightbackground='#222222',
                    highlightcolor=COLORS['accent']
                )
                entry.grid(row=i+1, column=j, padx=padx, pady=pady, ipady=8)
                
                entry.bind('<KeyRelease>', lambda e, r=i, c=j: self.on_entry_change(r, c))
                entry.bind('<FocusIn>', lambda e, en=entry: self.on_focus(en))
                entry.bind('<FocusOut>', lambda e, en=entry: self.on_unfocus(en))
                entry.bind('<Key>', self.validate_input)
                
                row_entries.append(entry)
            self.entries.append(row_entries)
            
    def on_focus(self, entry):
        entry.config(bg='#1a1a1a', highlightbackground=COLORS['fg'])
        
    def on_unfocus(self, entry):
        entry.config(bg='#0f0f0f', highlightbackground='#222222')

    def validate_input(self, event):
        if event.keysym in ['BackSpace', 'Delete', 'Left', 'Right', 'Up', 'Down', 'Tab', 'Return']: return
        if len(event.char) == 1 and event.char.isdigit() and event.char != '0': return
        return 'break'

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
            entry.config(fg=COLORS['fg'])
        elif self.original_board[row][col] != 0:
            # AI识别的数字 - 赛博蓝
            entry.config(fg=COLORS['accent'])
        else:
            # 手动输入的数字 - 霓虹绿
            entry.config(fg=COLORS['fg'])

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

class RadarView(tk.Canvas):
    """带有扫描动画的图像显示区"""
    def __init__(self, parent, width=400, height=400):
        super().__init__(parent, width=width, height=height, bg='#000000', highlightthickness=0)
        self.scan_line_y = 0
        self.scanning = False
        self.image_ref = None
        self.width = width
        self.height = height
        self.draw_grid()
        
    def draw_grid(self):
        self.delete('grid')
        # 绘制装饰网格
        step = 40
        for x in range(0, self.width, step):
            self.create_line(x, 0, x, self.height, fill='#111111', tags='grid')
        for y in range(0, self.height, step):
            self.create_line(0, y, self.width, y, fill='#111111', tags='grid')
            
        # 十字准星
        cx, cy = self.width/2, self.height/2
        self.create_line(cx-20, cy, cx+20, cy, fill=COLORS['fg_dim'], width=1, tags='grid')
        self.create_line(cx, cy-20, cx, cy+20, fill=COLORS['fg_dim'], width=1, tags='grid')

    def set_image(self, image):
        # 保持比例缩放
        w, h = image.size
        scale = min(self.width/w, self.height/h)
        new_w, new_h = int(w*scale), int(h*scale)
        img = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        self.image_ref = ImageTk.PhotoImage(img)
        self.delete('img')
        self.create_image(self.width/2, self.height/2, image=self.image_ref, tags='img')
        self.start_scan()

    def start_scan(self):
        self.scanning = True
        self.scan_line_y = 0
        self.animate_scan()

    def animate_scan(self):
        if not self.scanning: 
            self.delete('scan_line')
            return
            
        self.delete('scan_line')
        self.create_line(0, self.scan_line_y, self.width, self.scan_line_y, fill=COLORS['accent'], width=2, tags='scan_line')
        # 渐变尾迹效果 (用半透明矩形模拟)
        # tkinter不支持alpha通道的图形，只能用stipple
        
        self.scan_line_y += 5
        if self.scan_line_y > self.height:
            self.scan_line_y = 0
            
        self.after(20, self.animate_scan)

    def stop_scan(self):
        self.scanning = False
        self.delete('scan_line')

class CyberpunkGUI:
    """主界面类"""
    def __init__(self, root):
        self.root = root
        self.root.title("MATRIX SUDOKU SOLVER // AI KERNEL")
        self.root.geometry("1200x800")
        self.root.configure(bg=COLORS['bg'])
        
        self.setup_ui()
        
    def setup_ui(self):
        # --- 顶部标题栏 ---
        header = tk.Frame(self.root, bg=COLORS['bg'], height=60)
        header.pack(fill=tk.X, padx=20, pady=10)
        
        title = tk.Label(header, text="SYSTEM: SUDOKU_AI_SOLVER [v3.0]", font=FONTS['title'], bg=COLORS['bg'], fg=COLORS['fg'])
        title.pack(side=tk.LEFT)
        
        # 闪烁的光标装饰
        self.cursor_lbl = tk.Label(header, text="█", font=FONTS['title'], bg=COLORS['bg'], fg=COLORS['fg'])
        self.cursor_lbl.pack(side=tk.LEFT)
        self.blink_cursor()
        
        status_deco = tk.Label(header, text="KERNEL: ONLINE | SECURE CONNECTION", font=FONTS['main'], bg=COLORS['bg'], fg=COLORS['fg_dim'])
        status_deco.pack(side=tk.RIGHT)

        # --- 主内容区 ---
        content = tk.Frame(self.root, bg=COLORS['bg'])
        content.pack(fill=tk.BOTH, expand=True, padx=20)
        
        # 左侧：视觉输入
        left_panel = tk.Frame(content, bg=COLORS['bg'])
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 20))
        
        tk.Label(left_panel, text=">> VISUAL_INPUT_STREAM", font=FONTS['main'], bg=COLORS['bg'], fg=COLORS['fg_dim']).pack(anchor='w', pady=5)
        
        # 装饰框
        radar_frame = tk.Frame(left_panel, bg=COLORS['fg_dim'], padx=1, pady=1)
        radar_frame.pack(fill=tk.BOTH, expand=True)
        self.radar = RadarView(radar_frame, width=500, height=500)
        self.radar.pack(fill=tk.BOTH, expand=True)
        
        # 控制按钮组
        ctrl_panel = tk.Frame(left_panel, bg=COLORS['bg'])
        ctrl_panel.pack(fill=tk.X, pady=20)
        
        CyberButton(ctrl_panel, "[ TARGET LOCK ]", self.select_area, color=COLORS['fg']).pack(side=tk.LEFT, padx=5)
        CyberButton(ctrl_panel, "[ AI ANALYZE ]", self.ocr_recognize, color=COLORS['accent']).pack(side=tk.LEFT, padx=5)
        
        # 右侧：矩阵数据
        right_panel = tk.Frame(content, bg=COLORS['bg'])
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right_panel, text=">> DATA_MATRIX_DECODE", font=FONTS['main'], bg=COLORS['bg'], fg=COLORS['fg_dim']).pack(anchor='w', pady=5)
        
        self.grid_editor = MatrixGrid(right_panel, on_change=self.update_stats)
        self.grid_editor.pack()
        
        # 操作按钮
        action_panel = tk.Frame(right_panel, bg=COLORS['bg'])
        action_panel.pack(fill=tk.X, pady=20)
        
        CyberButton(action_panel, "EXECUTE_SOLVE()", self.solve_sudoku, width=200, color=COLORS['fg']).pack(side=tk.LEFT, padx=5)
        CyberButton(action_panel, "CLEAR_BUFFER", self.clear_all, width=120, color=COLORS['error']).pack(side=tk.LEFT, padx=5)

        # --- 底部日志区 ---
        log_frame = tk.Frame(self.root, bg=COLORS['bg'])
        log_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tk.Label(log_frame, text=">> SYSTEM_LOG", font=FONTS['log'], bg=COLORS['bg'], fg=COLORS['fg_dim']).pack(anchor='w')
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame, height=6, bg='#000000', fg=COLORS['text'],
            font=FONTS['log'], relief='flat', state='disabled'
        )
        self.log_text.pack(fill=tk.X)
        
        # 统计信息
        self.stats_label = tk.Label(right_panel, text="DIGITS_FOUND: 0/81 | INTEGRITY: UNKNOWN", font=FONTS['main'], bg=COLORS['bg'], fg=COLORS['fg_dim'])
        self.stats_label.pack(pady=5)

    def blink_cursor(self):
        current = self.cursor_lbl.cget("text")
        new = " " if current == "█" else "█"
        self.cursor_lbl.config(text=new)
        self.root.after(500, self.blink_cursor)

    def log(self, message, level='INFO'):
        self.log_text.config(state='normal')
        timestamp = time.strftime("%H:%M:%S")
        tag = 'norm'
        if level == 'ERROR': tag = 'err'
        if level == 'SUCCESS': tag = 'succ'
        
        self.log_text.tag_config('err', foreground=COLORS['error'])
        self.log_text.tag_config('succ', foreground=COLORS['fg'])
        self.log_text.tag_config('norm', foreground=COLORS['text'])
        
        self.log_text.insert(tk.END, f"[{timestamp}] [{level}] {message}\n", tag)
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
        self.root.update()

    # 占位方法，由继承类实现
    def select_area(self): pass
    def ocr_recognize(self): pass
    def solve_sudoku(self): pass
    def clear_all(self): pass
    def update_stats(self): pass

if __name__ == '__main__':
    root = tk.Tk()
    app = CyberpunkGUI(root)
    app.log("System initialized...", "SUCCESS")
    root.mainloop()

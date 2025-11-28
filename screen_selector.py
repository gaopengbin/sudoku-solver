"""
改进的屏幕区域选择模块
支持多显示器环境
"""
import tkinter as tk
from PIL import Image
import mss
import pyautogui


class ScreenSelector:
    """屏幕区域选择器 - 支持多显示器"""
    
    def __init__(self):
        self.start_x = None
        self.start_y = None
        self.end_x = None
        self.end_y = None
        self.rect = None
        self.root = None
        self.canvas = None
        
    def select_area(self):
        """
        启动区域选择界面
        返回: (x1, y1, x2, y2) 选中区域的坐标（绝对屏幕坐标）
        """
        self.root = tk.Tk()
        self.root.withdraw()  # 先隐藏主窗口
        
        # 获取所有显示器信息
        with mss.mss() as sct:
            monitors = sct.monitors
            # monitors[0] 是虚拟屏幕（所有显示器的总和）
            virtual_screen = monitors[0]
            
        # 创建覆盖所有显示器的顶层窗口
        self.root.deiconify()
        self.root.attributes('-alpha', 0.3)
        self.root.attributes('-topmost', True)
        self.root.overrideredirect(True)
        
        # 设置窗口覆盖整个虚拟屏幕
        x = virtual_screen['left']
        y = virtual_screen['top']
        width = virtual_screen['width']
        height = virtual_screen['height']
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.configure(bg='black')
        
        # 创建画布
        self.canvas = tk.Canvas(
            self.root,
            width=width,
            height=height,
            bg='black',
            highlightthickness=0,
            cursor='cross'
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # 绑定鼠标事件
        self.canvas.bind('<Button-1>', self.on_mouse_down)
        self.canvas.bind('<B1-Motion>', self.on_mouse_move)
        self.canvas.bind('<ButtonRelease-1>', self.on_mouse_up)
        
        # 绑定ESC键退出
        self.root.bind('<Escape>', lambda e: self.cancel_selection())
        
        # 添加提示文字
        self.canvas.create_text(
            width // 2,
            50,
            text='拖拽鼠标选择数独区域 (ESC取消)',
            fill='white',
            font=('Arial', 20, 'bold')
        )
        
        # 显示所有显示器的边界（调试用）
        if len(monitors) > 2:  # 有多个物理显示器
            for i, mon in enumerate(monitors[1:], 1):
                # 绘制显示器边界
                mon_x = mon['left'] - x
                mon_y = mon['top'] - y
                self.canvas.create_rectangle(
                    mon_x, mon_y,
                    mon_x + mon['width'], mon_y + mon['height'],
                    outline='green',
                    width=2,
                    dash=(5, 5)
                )
                self.canvas.create_text(
                    mon_x + 100, mon_y + 30,
                    text=f'显示器 {i}',
                    fill='green',
                    font=('Arial', 14)
                )
        
        self.root.mainloop()
        
        if self.start_x is not None and self.end_x is not None:
            # 确保坐标正确排序
            x1 = min(self.start_x, self.end_x)
            y1 = min(self.start_y, self.end_y)
            x2 = max(self.start_x, self.end_x)
            y2 = max(self.start_y, self.end_y)
            return (x1, y1, x2, y2)
        
        return None
    
    def on_mouse_down(self, event):
        """鼠标按下事件"""
        # 使用绝对屏幕坐标
        self.start_x = event.x_root
        self.start_y = event.y_root
        self.canvas_start_x = event.x
        self.canvas_start_y = event.y
        
    def on_mouse_move(self, event):
        """鼠标移动事件"""
        if hasattr(self, 'canvas_start_x') and self.canvas_start_x is not None:
            # 删除之前的矩形
            if self.rect:
                self.canvas.delete(self.rect)
            
            # 绘制新矩形（使用画布坐标）
            self.rect = self.canvas.create_rectangle(
                self.canvas_start_x,
                self.canvas_start_y,
                event.x,
                event.y,
                outline='red',
                width=3
            )
    
    def on_mouse_up(self, event):
        """鼠标释放事件"""
        # 使用绝对屏幕坐标
        self.end_x = event.x_root
        self.end_y = event.y_root
        self.root.quit()
        self.root.destroy()
    
    def cancel_selection(self):
        """取消选择"""
        self.start_x = None
        self.start_y = None
        self.end_x = None
        self.end_y = None
        if self.root:
            self.root.quit()
            self.root.destroy()
    
    @staticmethod
    def capture_screen_area(bbox):
        """
        截取屏幕指定区域（支持多显示器）
        参数:
            bbox: (x1, y1, x2, y2) 区域坐标（绝对屏幕坐标）
        返回:
            PIL Image对象
        """
        if not bbox:
            return None
        
        x1, y1, x2, y2 = bbox
        
        # 使用mss截取指定区域
        with mss.mss() as sct:
            monitor = {
                'left': int(x1),
                'top': int(y1),
                'width': int(x2 - x1),
                'height': int(y2 - y1)
            }
            
            # 截图
            screenshot = sct.grab(monitor)
            
            # 转换为PIL Image
            img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
            
        return img


def test_selector():
    """测试函数"""
    print("测试多显示器屏幕选择器")
    print("=" * 50)
    
    # 显示所有显示器信息
    with mss.mss() as sct:
        monitors = sct.monitors
        print(f"检测到 {len(monitors) - 1} 个显示器")
        print(f"虚拟屏幕: {monitors[0]}")
        for i, mon in enumerate(monitors[1:], 1):
            print(f"显示器 {i}: {mon}")
    
    print("\n" + "=" * 50)
    print("请在屏幕上选择区域...")
    
    selector = ScreenSelector()
    area = selector.select_area()
    
    if area:
        print(f"\n选中区域: {area}")
        print(f"区域大小: {area[2]-area[0]} x {area[3]-area[1]}")
        
        img = ScreenSelector.capture_screen_area(area)
        if img:
            img.save('selected_area.png')
            print("截图已保存为 selected_area.png")
    else:
        print("\n未选择区域")


if __name__ == '__main__':
    test_selector()

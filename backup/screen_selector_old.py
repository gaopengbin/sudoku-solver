"""
屏幕区域选择模块
支持鼠标拖拽选择桌面区域
"""
import tkinter as tk
from PIL import ImageGrab
import pyautogui


class ScreenSelector:
    """屏幕区域选择器"""
    
    def __init__(self):
        self.start_x = None
        self.start_y = None
        self.end_x = None
        self.end_y = None
        self.canvas_start_x = None
        self.canvas_start_y = None
        self.rect = None
        self.root = None
        self.canvas = None
        self.offset_x = 0
        self.offset_y = 0
        
    def select_area(self):
        """
        启动区域选择界面
        返回: (x1, y1, x2, y2) 选中区域的坐标（绝对屏幕坐标）
        """
        self.root = tk.Tk()
        
        # 获取所有显示器的虚拟屏幕尺寸
        # 使用pyautogui获取完整的多显示器范围
        screen_width, screen_height = pyautogui.size()
        
        # 设置窗口覆盖所有显示器
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-alpha', 0.3)
        self.root.attributes('-topmost', True)
        
        # 移除窗口装饰
        self.root.overrideredirect(True)
        
        # 设置窗口几何位置覆盖所有显示器
        # 获取虚拟屏幕的边界
        try:
            # 尝试获取所有显示器的边界
            monitors = pyautogui.getAllMonitors() if hasattr(pyautogui, 'getAllMonitors') else None
            if monitors:
                # 计算所有显示器的边界
                min_x = min(m.left for m in monitors)
                min_y = min(m.top for m in monitors)
                max_x = max(m.left + m.width for m in monitors)
                max_y = max(m.top + m.height for m in monitors)
                total_width = max_x - min_x
                total_height = max_y - min_y
                self.root.geometry(f"{total_width}x{total_height}+{min_x}+{min_y}")
                self.offset_x = min_x
                self.offset_y = min_y
            else:
                # 回退到单显示器模式
                self.root.geometry(f"{screen_width}x{screen_height}+0+0")
                self.offset_x = 0
                self.offset_y = 0
        except:
            # 如果获取失败，使用默认值
            self.root.geometry(f"{screen_width}x{screen_height}+0+0")
            self.offset_x = 0
            self.offset_y = 0
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # 创建画布
        self.canvas = tk.Canvas(
            self.root,
            width=screen_width,
            height=screen_height,
            bg='black',
            highlightthickness=0,
            cursor='cross'
        )
        self.canvas.pack()
        
        # 绑定鼠标事件
        self.canvas.bind('<Button-1>', self.on_mouse_down)
        self.canvas.bind('<B1-Motion>', self.on_mouse_move)
        self.canvas.bind('<ButtonRelease-1>', self.on_mouse_up)
        
        # 绑定ESC键退出
        self.root.bind('<Escape>', lambda e: self.cancel_selection())
        
        # 添加提示文字
        self.canvas.create_text(
            screen_width // 2,
            50,
            text='拖拽鼠标选择数独区域 (ESC取消)',
            fill='white',
            font=('Arial', 20, 'bold')
        )
        
        self.root.mainloop()
        
        if self.start_x and self.end_x:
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
        if self.canvas_start_x is not None and self.canvas_start_y is not None:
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
        self.root.quit()
        self.root.destroy()
    
    @staticmethod
    def capture_screen_area(bbox):
        """
        截取屏幕指定区域
        参数:
            bbox: (x1, y1, x2, y2) 区域坐标
        返回:
            PIL Image对象
        """
        if bbox:
            return ImageGrab.grab(bbox=bbox)
        return None


def test_selector():
    """测试函数"""
    selector = ScreenSelector()
    area = selector.select_area()
    
    if area:
        print(f"选中区域: {area}")
        img = ScreenSelector.capture_screen_area(area)
        if img:
            img.save('selected_area.png')
            print("截图已保存为 selected_area.png")
    else:
        print("未选择区域")


if __name__ == '__main__':
    test_selector()

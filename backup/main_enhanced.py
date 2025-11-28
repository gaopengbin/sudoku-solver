"""
数独求解器 - 增强版主程序
支持OCR识别 + 手动编辑
"""
import tkinter as tk
from tkinter import messagebox
import numpy as np
from gui_enhanced import EnhancedSudokuGUI, SudokuGridEditor
from screen_selector import ScreenSelector
from ocr_recognizer import SudokuOCR
from sudoku_solver import SudokuSolver


class EnhancedSudokuApp(EnhancedSudokuGUI):
    """增强版数独应用"""
    
    def __init__(self, root, debug=False):
        super().__init__(root)
        self.selector = ScreenSelector()
        self.ocr = SudokuOCR(debug=debug)
        self.debug = debug
    
    def select_area(self):
        """选择屏幕区域并截图"""
        self.status_var.set("请在屏幕上框选数独区域...")
        self.root.update()
        
        # 最小化主窗口
        self.root.iconify()
        
        # 选择区域
        area = self.selector.select_area()
        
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
        
        # 提示下一步
        response = messagebox.askyesno(
            "截图完成",
            "是否立即进行OCR识别？\n\n"
            "提示：OCR识别可能不准确，\n"
            "识别后可以手动修正错误的数字"
        )
        
        if response:
            self.ocr_recognize()
    
    def ocr_recognize(self):
        """OCR识别"""
        if self.screenshot is None:
            messagebox.showwarning("提示", "请先选择屏幕区域")
            return
        
        self.status_var.set("OCR识别中...")
        self.root.update()
        
        try:
            # OCR识别
            board = self.ocr.recognize_sudoku(self.screenshot)
            
            # 显示识别结果
            self.ocr_text.delete(1.0, tk.END)
            self.ocr_text.insert(tk.END, "OCR识别结果:\n\n")
            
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
                self.status_var.set(f"✓ OCR识别完成 - 识别到 {digit_count} 个数字")
                
                if digit_count < 17:
                    messagebox.showwarning(
                        "识别完成",
                        f"识别到 {digit_count} 个数字\n\n"
                        "⚠️ 数字较少，请检查并手动补充\n"
                        "数独至少需要17个数字才能有唯一解"
                    )
                elif digit_count < 25:
                    messagebox.showinfo(
                        "识别完成",
                        f"识别到 {digit_count} 个数字\n\n"
                        "⚠️ 识别率较低，请仔细检查\n"
                        "可以在右侧网格中手动修正错误"
                    )
                else:
                    messagebox.showinfo(
                        "识别完成",
                        f"识别到 {digit_count} 个数字\n\n"
                        "✓ 识别率较好\n"
                        "请检查右侧网格，修正错误后点击求解"
                    )
            else:
                self.status_var.set("⚠️ OCR识别完成但数独无效")
                messagebox.showwarning(
                    "识别完成",
                    f"识别到 {digit_count} 个数字\n\n"
                    "✗ 数独无效（存在重复数字）\n"
                    "请在右侧网格中手动修正"
                )
        
        except Exception as e:
            messagebox.showerror("错误", f"OCR识别失败: {str(e)}\n\n请确保已正确安装Tesseract OCR")
            self.status_var.set("OCR识别失败")
    
    def display_image(self, image):
        """显示图像"""
        from PIL import ImageTk
        
        # 调整大小
        display_img = image.copy()
        display_img.thumbnail((480, 480))
        
        photo = ImageTk.PhotoImage(display_img)
        
        self.image_canvas.delete("all")
        self.image_canvas.create_image(240, 240, image=photo)
        self.image_canvas.image = photo  # 保持引用


def main():
    """主函数"""
    import sys
    
    # 检查调试模式
    debug = '--debug' in sys.argv or '-d' in sys.argv
    
    root = tk.Tk()
    app = EnhancedSudokuApp(root, debug=debug)
    
    # 显示使用说明
    info_text = (
        "欢迎使用增强版数独求解器！\n\n"
        "📋 功能说明:\n"
        "1. 📷 选择区域 - 截取屏幕上的数独图片\n"
        "2. 🔍 OCR识别 - 自动识别数字（可能不准确）\n"
        "3. ✏️ 手动输入 - 直接在网格中输入数字\n"
        "4. 🧩 求解数独 - 自动求解并显示答案\n\n"
        "💡 使用建议:\n"
        "• OCR识别后请仔细检查右侧网格\n"
        "• 蓝色数字=OCR识别，绿色=手动输入\n"
        "• 可随时修改任何数字\n"
        "• 点击'验证'按钮检查数独有效性\n\n"
        "⚠️ 注意:\n"
        "• OCR识别准确率取决于图片质量\n"
        "• 建议识别后手动检查和修正\n"
        "• 数独至少需要17个数字才能有唯一解"
    )
    
    if debug:
        info_text += "\n\n🔍 调试模式已启用"
    
    messagebox.showinfo("使用说明", info_text)
    
    root.mainloop()


if __name__ == '__main__':
    main()

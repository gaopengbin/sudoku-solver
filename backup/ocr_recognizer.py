"""
OCR识别模块
使用Tesseract OCR识别数独图片中的数字
"""
import cv2
import numpy as np
import pytesseract
from PIL import Image


class SudokuOCR:
    """数独OCR识别器"""
    
    def __init__(self, tesseract_path=None, debug=False):
        """
        初始化OCR识别器
        参数:
            tesseract_path: Tesseract可执行文件路径（Windows需要）
            debug: 是否启用调试模式
        """
        self.debug = debug
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        else:
            # Windows默认路径
            try:
                pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
            except:
                pass
    
    def preprocess_image(self, image, method='adaptive'):
        """
        预处理图像
        参数:
            image: PIL Image或numpy数组
            method: 预处理方法 ('adaptive', 'otsu', 'simple')
        返回:
            预处理后的numpy数组
        """
        # 转换为numpy数组
        if isinstance(image, Image.Image):
            img = np.array(image)
        else:
            img = image.copy()
        
        # 转换为灰度图
        if len(img.shape) == 3:
            gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        else:
            gray = img
        
        # 增强对比度
        gray = cv2.equalizeHist(gray)
        
        if method == 'adaptive':
            # 自适应阈值处理
            binary = cv2.adaptiveThreshold(
                gray, 255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,  # 改为BINARY而不是BINARY_INV
                11, 2
            )
        elif method == 'otsu':
            # Otsu阈值
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        else:
            # 简单阈值
            _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        # 去噪
        denoised = cv2.medianBlur(binary, 3)
        
        if self.debug:
            cv2.imwrite('debug_preprocessed.png', denoised)
        
        return denoised
    
    def find_sudoku_grid(self, image):
        """
        检测数独网格
        参数:
            image: 预处理后的图像
        返回:
            数独网格的轮廓或None
        """
        # 查找轮廓
        contours, _ = cv2.findContours(
            image,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        if not contours:
            return None
        
        # 找到最大的矩形轮廓
        max_area = 0
        best_contour = None
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > max_area:
                # 近似为多边形
                peri = cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
                
                # 检查是否为四边形
                if len(approx) == 4:
                    max_area = area
                    best_contour = approx
        
        return best_contour
    
    def extract_cells(self, image):
        """
        提取9x9个单元格
        参数:
            image: 预处理后的图像
        返回:
            9x9的单元格图像列表
        """
        height, width = image.shape
        cell_height = height // 9
        cell_width = width // 9
        
        cells = []
        for i in range(9):
            row_cells = []
            for j in range(9):
                y1 = i * cell_height
                y2 = (i + 1) * cell_height
                x1 = j * cell_width
                x2 = (j + 1) * cell_width
                
                cell = image[y1:y2, x1:x2]
                row_cells.append(cell)
            cells.append(row_cells)
        
        return cells
    
    def recognize_digit(self, cell_image, row=0, col=0):
        """
        识别单个单元格中的数字
        参数:
            cell_image: 单元格图像
            row: 行索引（用于调试）
            col: 列索引（用于调试）
        返回:
            识别的数字(0-9)，0表示空格
        """
        h, w = cell_image.shape
        
        # 检查单元格是否为空
        # 计算黑色像素占比（数字通常是黑色）
        black_pixels = np.sum(cell_image == 0)
        white_pixels = np.sum(cell_image == 255)
        total_pixels = cell_image.size
        
        black_ratio = black_pixels / total_pixels
        white_ratio = white_pixels / total_pixels
        
        # 如果几乎全是白色，说明是空格
        if white_ratio > 0.95:
            return 0
        
        # 如果黑色像素太少，也认为是空格
        if black_ratio < 0.02:
            return 0
        
        # 裁剪边缘，只保留中心区域
        margin_h = int(h * 0.15)
        margin_w = int(w * 0.15)
        cropped = cell_image[margin_h:h-margin_h, margin_w:w-margin_w]
        
        if cropped.size == 0:
            return 0
        
        # 放大图像以提高识别率
        scale = 3
        enlarged = cv2.resize(cropped, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        
        # 再次二值化
        _, enlarged = cv2.threshold(enlarged, 127, 255, cv2.THRESH_BINARY)
        
        if self.debug:
            cv2.imwrite(f'debug_cell_{row}_{col}.png', enlarged)
        
        # 尝试多种OCR配置
        configs = [
            r'--oem 3 --psm 10 -c tessedit_char_whitelist=123456789',
            r'--oem 3 --psm 8 -c tessedit_char_whitelist=123456789',
            r'--oem 3 --psm 7 -c tessedit_char_whitelist=123456789',
        ]
        
        for config in configs:
            try:
                text = pytesseract.image_to_string(enlarged, config=config)
                text = ''.join(filter(str.isdigit, text))  # 只保留数字
                
                if text and len(text) == 1:
                    digit = int(text)
                    if 1 <= digit <= 9:
                        if self.debug:
                            print(f"Cell [{row},{col}]: 识别为 {digit} (黑色:{black_ratio:.2%}, 白色:{white_ratio:.2%})")
                        return digit
            except Exception as e:
                if self.debug:
                    print(f"Cell [{row},{col}]: OCR错误 - {e}")
                continue
        
        if self.debug and black_ratio > 0.05:
            print(f"Cell [{row},{col}]: 未识别 (黑色:{black_ratio:.2%}, 白色:{white_ratio:.2%})")
        
        return 0
    
    def recognize_sudoku(self, image):
        """
        识别完整的数独
        参数:
            image: PIL Image或numpy数组
        返回:
            9x9的numpy数组，0表示空格
        """
        if self.debug:
            print("\n开始识别数独...")
            print("=" * 50)
        
        # 尝试不同的预处理方法
        best_board = None
        max_digits = 0
        
        for method in ['adaptive', 'otsu']:
            if self.debug:
                print(f"\n尝试预处理方法: {method}")
            
            # 预处理图像
            processed = self.preprocess_image(image, method=method)
            
            # 提取单元格
            cells = self.extract_cells(processed)
            
            # 识别每个单元格
            board = np.zeros((9, 9), dtype=int)
            for i in range(9):
                for j in range(9):
                    digit = self.recognize_digit(cells[i][j], i, j)
                    board[i][j] = digit
            
            # 统计识别到的数字数量
            digit_count = np.count_nonzero(board)
            
            if self.debug:
                print(f"识别到 {digit_count} 个数字")
            
            # 选择识别数字最多的结果
            if digit_count > max_digits:
                max_digits = digit_count
                best_board = board
        
        if self.debug:
            print("\n" + "=" * 50)
            print(f"最终识别到 {max_digits} 个数字")
        
        return best_board if best_board is not None else np.zeros((9, 9), dtype=int)
    
    def recognize_with_visualization(self, image):
        """
        识别数独并返回可视化结果
        参数:
            image: PIL Image或numpy数组
        返回:
            (board, processed_image) 元组
        """
        processed = self.preprocess_image(image)
        board = self.recognize_sudoku(image)
        
        return board, processed


def test_ocr():
    """测试函数"""
    # 创建一个简单的测试图像
    print("OCR模块已加载")
    print("请使用主程序进行测试")
    print("\n注意: 需要先安装Tesseract OCR")
    print("Windows: https://github.com/UB-Mannheim/tesseract/wiki")
    print("Linux: sudo apt-get install tesseract-ocr")


if __name__ == '__main__':
    test_ocr()

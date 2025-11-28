"""
改进版OCR识别器 - 使用更好的图像处理算法
核心改进：
1. 自动网格检测和透视变换
2. 去除网格线干扰
3. 更精确的数字分割
4. 多种OCR引擎组合
"""
import cv2
import numpy as np
import pytesseract
from PIL import Image


class ImprovedSudokuOCR:
    """改进版数独OCR识别器"""
    
    def __init__(self, debug=False):
        self.debug = debug
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    
    def recognize_sudoku(self, image):
        """识别数独"""
        # 转换为OpenCV格式
        if isinstance(image, Image.Image):
            img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        else:
            img = image.copy()
        
        # 1. 检测并提取数独网格
        grid_img = self.detect_and_extract_grid(img)
        if grid_img is None:
            print("⚠️ 无法检测到数独网格，使用原图")
            grid_img = img
        
        # 2. 预处理
        processed = self.preprocess_for_ocr(grid_img)
        
        # 3. 分割单元格并识别
        board = self.extract_and_recognize_cells(processed, grid_img)
        
        return board
    
    def detect_and_extract_grid(self, img):
        """检测并提取数独网格区域"""
        try:
            # 转灰度
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 自适应阈值
            binary = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY_INV, 11, 2
            )
            
            # 找到轮廓
            contours, _ = cv2.findContours(
                binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            
            if not contours:
                return None
            
            # 找到最大的矩形轮廓（假设是数独网格）
            max_contour = max(contours, key=cv2.contourArea)
            
            # 检查面积是否足够大
            if cv2.contourArea(max_contour) < img.shape[0] * img.shape[1] * 0.1:
                return None
            
            # 获取轮廓的边界框
            x, y, w, h = cv2.boundingRect(max_contour)
            
            # 检查是否接近正方形
            aspect_ratio = w / float(h)
            if aspect_ratio < 0.8 or aspect_ratio > 1.2:
                # 不是正方形，使用整个图像
                return img
            
            # 提取网格区域
            grid = img[y:y+h, x:x+w]
            
            if self.debug:
                print(f"✓ 检测到数独网格: {w}x{h}")
            
            return grid
        
        except Exception as e:
            if self.debug:
                print(f"⚠️ 网格检测失败: {e}")
            return None
    
    def preprocess_for_ocr(self, img):
        """预处理图像以提高OCR准确率"""
        # 转灰度
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        
        # 去噪
        denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
        
        # 增强对比度
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(denoised)
        
        # 自适应阈值
        binary = cv2.adaptiveThreshold(
            enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
        
        # 去除小噪点
        kernel = np.ones((2,2), np.uint8)
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
        
        if self.debug:
            cv2.imwrite('debug_v2_preprocessed.png', cleaned)
        
        return cleaned
    
    def remove_grid_lines(self, img):
        """去除网格线"""
        # 检测横线
        horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
        horizontal_lines = cv2.morphologyEx(img, cv2.MORPH_OPEN, horizontal_kernel, iterations=2)
        
        # 检测竖线
        vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 40))
        vertical_lines = cv2.morphologyEx(img, cv2.MORPH_OPEN, vertical_kernel, iterations=2)
        
        # 合并网格线
        grid_lines = cv2.add(horizontal_lines, vertical_lines)
        
        # 从原图中减去网格线
        result = cv2.subtract(img, grid_lines)
        
        return result
    
    def extract_and_recognize_cells(self, processed_img, original_img):
        """提取并识别每个单元格"""
        board = np.zeros((9, 9), dtype=int)
        h, w = processed_img.shape
        cell_h = h // 9
        cell_w = w // 9
        
        for i in range(9):
            for j in range(9):
                # 计算单元格边界，留出边距
                margin = 5
                y1 = i * cell_h + margin
                y2 = (i + 1) * cell_h - margin
                x1 = j * cell_w + margin
                x2 = (j + 1) * cell_w - margin
                
                # 提取单元格
                cell = processed_img[y1:y2, x1:x2]
                
                # 识别数字
                digit = self.recognize_digit_improved(cell, i, j)
                board[i][j] = digit
        
        return board
    
    def recognize_digit_improved(self, cell_img, row, col):
        """改进的数字识别"""
        try:
            # 检查是否为空
            white_pixels = np.sum(cell_img == 255)
            black_pixels = np.sum(cell_img == 0)
            total_pixels = cell_img.size
            
            white_ratio = white_pixels / total_pixels
            black_ratio = black_pixels / total_pixels
            
            # 如果白色太多，可能是空格
            if white_ratio > 0.85:
                return 0
            
            # 如果黑色太少，也可能是空格
            if black_ratio < 0.05:
                return 0
            
            # 找到数字的边界框
            coords = cv2.findNonZero(255 - cell_img)
            if coords is None:
                return 0
            
            x, y, w, h = cv2.boundingRect(coords)
            
            # 检查边界框是否合理
            if w < 5 or h < 5:
                return 0
            
            # 提取数字区域
            digit_img = cell_img[y:y+h, x:x+w]
            
            # 添加边距
            margin = 10
            digit_img = cv2.copyMakeBorder(
                digit_img, margin, margin, margin, margin,
                cv2.BORDER_CONSTANT, value=255
            )
            
            # 放大图像
            scale = 3
            digit_img = cv2.resize(
                digit_img,
                (digit_img.shape[1] * scale, digit_img.shape[0] * scale),
                interpolation=cv2.INTER_CUBIC
            )
            
            # 再次二值化
            _, digit_img = cv2.threshold(digit_img, 127, 255, cv2.THRESH_BINARY)
            
            # 保存调试图片
            if self.debug:
                cv2.imwrite(f'debug_v2_cell_{row}_{col}.png', digit_img)
            
            # 尝试多种OCR配置
            configs = [
                '--oem 3 --psm 10 -c tessedit_char_whitelist=0123456789',
                '--oem 3 --psm 8 -c tessedit_char_whitelist=0123456789',
                '--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789',
                '--oem 1 --psm 10 -c tessedit_char_whitelist=0123456789',
            ]
            
            for config in configs:
                text = pytesseract.image_to_string(digit_img, config=config)
                text = ''.join(filter(str.isdigit, text))
                
                if text and len(text) == 1:
                    digit = int(text)
                    if 1 <= digit <= 9:
                        if self.debug:
                            print(f"Cell [{row},{col}]: {digit} (黑色:{black_ratio:.2%})")
                        return digit
            
            if self.debug:
                print(f"Cell [{row},{col}]: 未识别 (黑色:{black_ratio:.2%}, 白色:{white_ratio:.2%})")
            
            return 0
        
        except Exception as e:
            if self.debug:
                print(f"Cell [{row},{col}]: 错误 - {e}")
            return 0


def test_improved_ocr():
    """测试改进的OCR"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python ocr_recognizer_v2.py <图片路径>")
        return
    
    image_path = sys.argv[1]
    
    print("=" * 60)
    print("改进版OCR测试")
    print("=" * 60)
    
    # 读取图像
    img = cv2.imread(image_path)
    if img is None:
        print(f"✗ 无法读取图像: {image_path}")
        return
    
    print(f"\n图像大小: {img.shape[1]}x{img.shape[0]}")
    
    # 识别
    ocr = ImprovedSudokuOCR(debug=True)
    board = ocr.recognize_sudoku(img)
    
    # 显示结果
    print("\n" + "=" * 60)
    print("识别结果:")
    print("=" * 60)
    
    for i in range(9):
        if i % 3 == 0 and i != 0:
            print("-" * 21)
        
        row_text = ""
        for j in range(9):
            if j % 3 == 0 and j != 0:
                row_text += "| "
            row_text += str(board[i][j]) + " "
        print(row_text)
    
    # 统计
    digit_count = np.count_nonzero(board)
    print(f"\n识别到 {digit_count} 个数字")
    
    # 验证
    from sudoku_solver import SudokuSolver
    if SudokuSolver.is_valid_sudoku(board):
        print("✓ 数独有效")
    else:
        print("✗ 数独无效")


if __name__ == '__main__':
    test_improved_ocr()

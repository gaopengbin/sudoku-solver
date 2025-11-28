"""
基于KNN的数独识别器
特点：
1. 强大的透视变换，自动拉正图片
2. 使用KNN模型识别数字，比Tesseract更准
3. 专门针对数独格子优化
"""
import cv2
import numpy as np
from PIL import Image

class SudokuOCR_KNN:
    def __init__(self, model_path='knn_digits_model.xml', debug=False):
        self.debug = debug
        self.model = cv2.ml.KNearest_create()
        
        # 加载模型
        if cv2.os.path.exists(model_path):
            self.model = cv2.ml.KNearest_load(model_path)
            print(f"✓ 已加载KNN模型: {model_path}")
        else:
            print(f"⚠️ 找不到模型文件 {model_path}，请先运行 train_knn_model.py")
            raise FileNotFoundError("KNN Model not found")

    def recognize_sudoku(self, image):
        """主识别函数"""
        # 转换图像
        if isinstance(image, Image.Image):
            img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        else:
            img = image.copy()
            
        if self.debug:
            cv2.imwrite('debug_knn_0_original.png', img)
            
        # 1. 预处理和透视变换
        warped = self.locate_and_warp_sudoku(img)
        if warped is None:
            print("⚠️ 无法定位数独网格，使用原图")
            warped = cv2.resize(img, (450, 450))
        
        if self.debug:
            cv2.imwrite('debug_knn_1_warped.png', warped)
            
        # 2. 提取并识别单元格
        board = self.extract_cells(warped)
        
        return board

    def locate_and_warp_sudoku(self, img):
        """定位数独并进行透视变换"""
        # 转灰度
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # 模糊
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        # 自适应阈值
        thresh = cv2.adaptiveThreshold(blur, 255, 1, 1, 11, 2)
        
        # 寻找轮廓
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        max_area = 0
        best_cnt = None
        
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area > 50: # 过滤微小轮廓
                peri = cv2.arcLength(cnt, True)
                approx = cv2.approxPolyDP(cnt, 0.02 * peri, True)
                
                # 如果是四边形且面积最大
                if len(approx) == 4 and area > max_area:
                    max_area = area
                    best_cnt = approx
        
        if best_cnt is not None:
            # 对角点排序
            points = self.order_points(best_cnt.reshape(4, 2))
            
            # 透视变换到固定大小 (450x450)
            pts1 = np.float32(points)
            pts2 = np.float32([[0, 0], [450, 0], [0, 450], [450, 450]])
            matrix = cv2.getPerspectiveTransform(pts1, pts2)
            result = cv2.warpPerspective(img, matrix, (450, 450))
            return result
            
        return None

    def order_points(self, pts):
        """对矩形的四个点进行排序: 左上, 右上, 左下, 右下"""
        rect = np.zeros((4, 2), dtype="float32")
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)] # 左上
        rect[3] = pts[np.argmax(s)] # 右下
        
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)] # 右上
        rect[2] = pts[np.argmax(diff)] # 左下
        return rect

    def extract_cells(self, img):
        """提取每个单元格并识别"""
        board = np.zeros((9, 9), dtype=int)
        cell_size = img.shape[0] // 9
        
        if self.debug:
             # 创建调试目录
            import os
            if not os.path.exists('debug_cells'):
                os.makedirs('debug_cells')

        # 预处理：转灰度
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        for i in range(9):
            for j in range(9):
                # 提取单元格坐标
                y1 = i * cell_size
                y2 = (i + 1) * cell_size
                x1 = j * cell_size
                x2 = (j + 1) * cell_size
                
                # 获取单元格图像 (留出一点边距避免网格线)
                margin = 5
                cell_gray = gray[y1+margin:y2-margin, x1+margin:x2-margin]
                
                # 提取数字图像（核心改进：智能处理黑白）
                digit_img = self.extract_digit_image(cell_gray)
                
                if self.debug:
                     cv2.imwrite(f'debug_cells/cell_{i}_{j}.png', digit_img)

                # 识别数字
                digit = self.predict_digit(digit_img)
                board[i][j] = digit
                
                if self.debug and digit > 0:
                    cv2.putText(img, str(digit), (x1+10, y2-10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        
        if self.debug:
            cv2.imwrite('debug_knn_2_result.png', img)
            
        return board

    def extract_digit_image(self, cell_gray):
        """从单元格中提取数字图像（预处理）"""
        # 1. 自适应阈值二值化
        # ADAPTIVE_THRESH_GAUSSIAN_C: 局部加权平均
        # THRESH_BINARY_INV: 默认反转，假设是白纸黑字 -> 变为黑纸白字
        thresh = cv2.adaptiveThreshold(
            cell_gray, 255, 
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 11, 2
        )
        
        # 2. 智能背景检测：确保是黑底白字
        # 统计边缘像素的平均值
        h, w = thresh.shape
        border_pixels = np.concatenate([
            thresh[0, :], thresh[-1, :], 
            thresh[:, 0], thresh[:, -1]
        ])
        avg_border = np.mean(border_pixels)
        
        # 如果边缘大部分是白色（>127），说明现在是白底黑字，需要反转
        # 我们需要的是黑底白字（数字是255，背景是0）
        if avg_border > 127:
            thresh = cv2.bitwise_not(thresh)
            
        return thresh

    def predict_digit(self, digit_img):
        """使用KNN预测数字"""
        # 1. 判断是否为空格
        # 计算白色像素比例 (此时数字应该是白色)
        white_pixels = np.count_nonzero(digit_img)
        total_pixels = digit_img.size
        
        # 如果白色像素太少（<2%），认为是噪点或空格
        if white_pixels / total_pixels < 0.02:
            return 0
            
        # 2. 寻找数字轮廓
        contours, _ = cv2.findContours(digit_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return 0
            
        # 找到最大的轮廓
        cnt = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(cnt)
        
        # 过滤太小的轮廓（噪点）
        if area < 20: 
            return 0
            
        # 过滤太大的轮廓（可能是残留的网格线）
        if area > total_pixels * 0.9:
            return 0

        x, y, w, h = cv2.boundingRect(cnt)
        
        # 宽高比过滤 (数字通常不会特别扁或特别细，除了1)
        aspect_ratio = w / float(h)
        if aspect_ratio > 3 or aspect_ratio < 0.1:
             return 0

        roi = digit_img[y:y+h, x:x+w]
        
        # 3. 调整大小到 20x20 (与训练数据一致)
        # 保持比例缩放
        if h > w:
            new_h = 20
            new_w = int(w * (20.0 / h))
        else:
            new_w = 20
            new_h = int(h * (20.0 / w))
            
        # 避免尺寸为0
        if new_w == 0: new_w = 1
        if new_h == 0: new_h = 1
            
        resized = cv2.resize(roi, (new_w, new_h))
        
        # 填充到 20x20 的中心
        final = np.zeros((20, 20), dtype=np.uint8)
        start_x = (20 - new_w) // 2
        start_y = (20 - new_h) // 2
        final[start_y:start_y+new_h, start_x:start_x+new_w] = resized
        
        # 展平
        sample = final.reshape(1, 400).astype(np.float32)
        
        # 4. 预测
        ret, results, neighbours, dist = self.model.findNearest(sample, k=5) # k=5 增加鲁棒性
        digit = int(results[0][0])
        
        return digit

if __name__ == '__main__':
    # 测试代码
    try:
        ocr = SudokuOCR_KNN(debug=True)
        print("KNN识别器加载成功")
    except Exception as e:
        print(f"错误: {e}")

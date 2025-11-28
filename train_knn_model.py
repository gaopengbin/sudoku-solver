"""
KNN 数字识别模型训练器
使用系统字体生成训练数据，训练 OpenCV KNN 模型
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
import random

class DigitModelTrainer:
    def __init__(self):
        self.samples = []
        self.responses = []
        self.model = cv2.ml.KNearest_create()
        
    def generate_training_data(self):
        """生成训练数据"""
        print("正在生成训练数据...")
        
        # 常用数字字体
        fonts = [
            "arial.ttf", "arialbd.ttf", 
            "times.ttf", "timesbd.ttf",
            "calibri.ttf", "calibrib.ttf",
            "consola.ttf", "consolab.ttf",
            "seguiemj.ttf", "tahoma.ttf",
            "verdana.ttf", "cour.ttf"
        ]
        
        # 尝试加载系统字体
        loaded_fonts = []
        font_paths = [
            r"C:\Windows\Fonts",
            r"C:\Users\{}\AppData\Local\Microsoft\Windows\Fonts".format(os.getlogin())
        ]
        
        count = 0
        
        for font_name in fonts:
            font_path = None
            for path in font_paths:
                full_path = os.path.join(path, font_name)
                if os.path.exists(full_path):
                    font_path = full_path
                    break
            
            # 如果找不到具体字体，使用默认
            try:
                if font_path:
                    font = ImageFont.truetype(font_path, 40)
                else:
                    font = ImageFont.load_default()
            except:
                continue
                
            # 为每个数字生成样本
            for digit in range(10):  # 0-9
                # 生成多种变化的样本
                for _ in range(50): # 每个字体每个数字生成50个样本
                    img = self.create_digit_image(str(digit), font)
                    
                    # 提取特征
                    sample = self.preprocess_image(img)
                    
                    self.samples.append(sample)
                    self.responses.append(digit)
                    count += 1
                    
        print(f"生成了 {count} 个训练样本")
        
    def create_digit_image(self, text, font):
        """创建单个数字图像"""
        # 创建白色背景
        size = 50
        img = Image.new('L', (size, size), 255)
        draw = ImageDraw.Draw(img)
        
        # 获取文字大小
        bbox = draw.textbbox((0, 0), text, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        
        # 随机偏移
        x = (size - w) // 2 + random.randint(-2, 2)
        y = (size - h) // 2 + random.randint(-2, 2)
        
        draw.text((x, y), text, font=font, fill=0)
        
        # 转换为numpy数组
        img_np = np.array(img)
        
        # 添加随机噪点
        noise = np.random.randint(-20, 20, (size, size))
        img_np = np.clip(img_np + noise, 0, 255).astype(np.uint8)
        
        # 随机旋转
        angle = random.randint(-10, 10)
        M = cv2.getRotationMatrix2D((size/2, size/2), angle, 1)
        img_np = cv2.warpAffine(img_np, M, (size, size), borderValue=255)
        
        return img_np

    def preprocess_image(self, img_np):
        """预处理图像用于训练/识别"""
        # 1. 二值化
        _, binary = cv2.threshold(img_np, 127, 255, cv2.THRESH_BINARY_INV)
        
        # 2. 寻找数字边界
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # 找到最大的轮廓
            cnt = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(cnt)
            
            # 提取ROI
            roi = binary[y:y+h, x:x+w]
            
            # 保持比例调整大小到 20x20
            h, w = roi.shape
            if h > w:
                new_h = 20
                new_w = int(w * (20 / h))
            else:
                new_w = 20
                new_h = int(h * (20 / w))
                
            if new_w > 0 and new_h > 0:
                resized = cv2.resize(roi, (new_w, new_h))
                
                # 填充到 20x20
                final = np.zeros((20, 20), dtype=np.uint8)
                start_x = (20 - new_w) // 2
                start_y = (20 - new_h) // 2
                final[start_y:start_y+new_h, start_x:start_x+new_w] = resized
                
                # 展平为一维数组 (1x400)
                return final.reshape(1, 400).astype(np.float32)
        
        # 如果失败，返回全0
        return np.zeros((1, 400), dtype=np.float32)

    def train(self):
        """训练并保存模型"""
        samples = np.array(self.samples, dtype=np.float32)
        samples = samples.reshape(-1, 400)
        responses = np.array(self.responses, dtype=np.int32)
        
        print("开始训练 KNN 模型...")
        self.model.train(samples, cv2.ml.ROW_SAMPLE, responses)
        
        print("模型训练完成，正在保存...")
        self.model.save('knn_digits_model.xml')
        print("✓ 模型已保存为 knn_digits_model.xml")

if __name__ == '__main__':
    trainer = DigitModelTrainer()
    trainer.generate_training_data()
    trainer.train()

"""
Tesseract OCR 安装检查和配置脚本
"""
import os
import sys
import subprocess

def check_tesseract():
    """检查Tesseract安装状态"""
    print("=" * 60)
    print("Tesseract OCR 安装检查")
    print("=" * 60)
    
    # 常见的Tesseract安装路径
    possible_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'C:\Tesseract-OCR\tesseract.exe',
    ]
    
    tesseract_path = None
    
    # 检查路径
    print("\n1. 检查Tesseract可执行文件...")
    for path in possible_paths:
        if os.path.exists(path):
            print(f"  ✓ 找到: {path}")
            tesseract_path = path
            break
        else:
            print(f"  ✗ 未找到: {path}")
    
    if not tesseract_path:
        print("\n❌ 未找到Tesseract OCR!")
        print("\n请按以下步骤安装:")
        print("1. 访问: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. 下载最新版本的安装程序")
        print("3. 运行安装程序，使用默认路径安装")
        print("4. 重新运行此脚本")
        return None
    
    # 检查tessdata目录
    print("\n2. 检查语言数据文件...")
    tessdata_dir = os.path.join(os.path.dirname(tesseract_path), 'tessdata')
    
    if os.path.exists(tessdata_dir):
        print(f"  ✓ tessdata目录存在: {tessdata_dir}")
        
        # 检查eng.traineddata
        eng_data = os.path.join(tessdata_dir, 'eng.traineddata')
        if os.path.exists(eng_data):
            print(f"  ✓ 英文语言包存在")
        else:
            print(f"  ✗ 英文语言包不存在: {eng_data}")
            print("\n请重新安装Tesseract，确保勾选语言包选项")
            return None
    else:
        print(f"  ✗ tessdata目录不存在: {tessdata_dir}")
        return None
    
    # 测试Tesseract
    print("\n3. 测试Tesseract...")
    try:
        result = subprocess.run(
            [tesseract_path, '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version_info = result.stdout.split('\n')[0]
            print(f"  ✓ Tesseract版本: {version_info}")
        else:
            print(f"  ✗ Tesseract运行失败")
            return None
    except Exception as e:
        print(f"  ✗ 测试失败: {e}")
        return None
    
    # 检查环境变量
    print("\n4. 检查环境变量...")
    tessdata_prefix = os.environ.get('TESSDATA_PREFIX')
    if tessdata_prefix:
        print(f"  TESSDATA_PREFIX = {tessdata_prefix}")
    else:
        print(f"  ⚠ TESSDATA_PREFIX 未设置")
        print(f"  建议设置为: {tessdata_dir}")
    
    print("\n" + "=" * 60)
    print("✓ Tesseract OCR 配置正常!")
    print("=" * 60)
    print(f"\nTesseract路径: {tesseract_path}")
    print(f"Tessdata目录: {tessdata_dir}")
    
    return tesseract_path


def test_ocr(tesseract_path):
    """测试OCR功能"""
    print("\n" + "=" * 60)
    print("测试OCR识别功能")
    print("=" * 60)
    
    try:
        import pytesseract
        from PIL import Image, ImageDraw, ImageFont
        import numpy as np
        
        # 设置Tesseract路径
        pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        # 创建测试图片
        print("\n创建测试图片...")
        img = Image.new('RGB', (200, 100), color='white')
        draw = ImageDraw.Draw(img)
        
        # 绘制数字
        try:
            font = ImageFont.truetype("arial.ttf", 60)
        except:
            font = ImageFont.load_default()
        
        draw.text((70, 20), "123", fill='black', font=font)
        img.save('test_ocr.png')
        print("  ✓ 测试图片已保存: test_ocr.png")
        
        # OCR识别
        print("\n执行OCR识别...")
        config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789'
        text = pytesseract.image_to_string(img, config=config)
        text = ''.join(filter(str.isdigit, text))
        
        print(f"  识别结果: '{text}'")
        
        if '123' in text or text == '123':
            print("  ✓ OCR识别正常!")
            return True
        else:
            print("  ⚠ OCR识别结果不准确")
            return False
            
    except Exception as e:
        print(f"  ✗ OCR测试失败: {e}")
        return False


def main():
    """主函数"""
    tesseract_path = check_tesseract()
    
    if tesseract_path:
        test_ocr(tesseract_path)
        
        print("\n" + "=" * 60)
        print("配置建议:")
        print("=" * 60)
        print("\n如果OCR识别仍有问题，请尝试:")
        print("1. 重启计算机")
        print("2. 以管理员身份运行程序")
        print("3. 检查Tesseract安装是否完整")
        print("\n启动主程序时使用调试模式:")
        print("  python main.py --debug")
    else:
        print("\n请先正确安装Tesseract OCR后再使用本程序")


if __name__ == '__main__':
    main()

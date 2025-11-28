"""
自动下载Tesseract语言包
"""
import os
import urllib.request
import sys

def download_language_data():
    """下载英文语言包"""
    print("=" * 60)
    print("Tesseract 语言包下载工具")
    print("=" * 60)
    
    # Tesseract安装路径
    tesseract_dir = r'C:\Program Files\Tesseract-OCR'
    tessdata_dir = os.path.join(tesseract_dir, 'tessdata')
    
    if not os.path.exists(tessdata_dir):
        print(f"\n✗ Tessdata目录不存在: {tessdata_dir}")
        print("请先安装Tesseract OCR")
        return False
    
    # 语言包下载URL
    base_url = "https://github.com/tesseract-ocr/tessdata/raw/main/"
    language_files = [
        'eng.traineddata',  # 英文
    ]
    
    print(f"\n目标目录: {tessdata_dir}")
    print("\n开始下载语言包...")
    
    for lang_file in language_files:
        target_path = os.path.join(tessdata_dir, lang_file)
        
        # 检查是否已存在
        if os.path.exists(target_path):
            print(f"\n✓ {lang_file} 已存在，跳过")
            continue
        
        url = base_url + lang_file
        print(f"\n下载 {lang_file}...")
        print(f"  URL: {url}")
        
        try:
            # 下载文件
            print("  下载中...", end='', flush=True)
            urllib.request.urlretrieve(url, target_path)
            
            # 检查文件大小
            file_size = os.path.getsize(target_path)
            print(f" 完成! ({file_size / 1024 / 1024:.2f} MB)")
            
        except PermissionError:
            print(f"\n  ✗ 权限不足，无法写入文件")
            print(f"\n请以管理员身份运行此脚本:")
            print(f"  1. 右键点击 PowerShell")
            print(f"  2. 选择'以管理员身份运行'")
            print(f"  3. 切换到项目目录")
            print(f"  4. 运行: python download_tessdata.py")
            return False
            
        except Exception as e:
            print(f"\n  ✗ 下载失败: {e}")
            print(f"\n手动下载方法:")
            print(f"  1. 访问: {url}")
            print(f"  2. 下载文件")
            print(f"  3. 将文件复制到: {tessdata_dir}")
            return False
    
    print("\n" + "=" * 60)
    print("✓ 语言包下载完成!")
    print("=" * 60)
    return True


def verify_installation():
    """验证安装"""
    print("\n验证安装...")
    
    tessdata_dir = r'C:\Program Files\Tesseract-OCR\tessdata'
    eng_data = os.path.join(tessdata_dir, 'eng.traineddata')
    
    if os.path.exists(eng_data):
        file_size = os.path.getsize(eng_data)
        print(f"✓ eng.traineddata 存在 ({file_size / 1024 / 1024:.2f} MB)")
        return True
    else:
        print(f"✗ eng.traineddata 不存在")
        return False


def main():
    """主函数"""
    if download_language_data():
        if verify_installation():
            print("\n现在可以运行主程序了:")
            print("  python main.py")
            print("\n或使用调试模式:")
            print("  python main.py --debug")
    else:
        print("\n如果自动下载失败，请手动下载:")
        print("\n方法1: 重新安装Tesseract")
        print("  1. 卸载当前版本")
        print("  2. 重新下载安装程序")
        print("  3. 安装时确保勾选'Additional language data'")
        print("\n方法2: 手动下载语言包")
        print("  1. 访问: https://github.com/tesseract-ocr/tessdata")
        print("  2. 下载 eng.traineddata")
        print("  3. 复制到: C:\\Program Files\\Tesseract-OCR\\tessdata\\")


if __name__ == '__main__':
    main()

"""
数独求解器启动脚本
自动检查依赖并启动程序
"""
import os
import sys
import subprocess

def check_tesseract_quick():
    """快速检查Tesseract"""
    tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    tessdata_dir = r'C:\Program Files\Tesseract-OCR\tessdata'
    eng_data = os.path.join(tessdata_dir, 'eng.traineddata')
    
    if not os.path.exists(tesseract_path):
        return False, "Tesseract未安装"
    
    if not os.path.exists(eng_data):
        return False, "缺少英文语言包"
    
    return True, "OK"


def main():
    """主函数"""
    print("=" * 60)
    print("数独求解器 - 启动检查")
    print("=" * 60)
    
    # 检查Tesseract
    print("\n检查Tesseract OCR...")
    ok, msg = check_tesseract_quick()
    
    if not ok:
        print(f"✗ {msg}")
        print("\n请先解决Tesseract配置问题:")
        print("  1. 运行: python check_tesseract.py")
        print("  2. 查看: TESSERACT_SETUP.md")
        print("\n或以管理员身份运行:")
        print("  python download_tessdata.py")
        
        response = input("\n是否继续启动程序? (y/n): ")
        if response.lower() != 'y':
            print("已取消")
            return
    else:
        print(f"✓ Tesseract配置正常")
    
    # 检查是否启用调试模式
    debug = '--debug' in sys.argv or '-d' in sys.argv
    
    if debug:
        print("\n🔍 调试模式已启用")
    
    # 启动主程序
    print("\n" + "=" * 60)
    print("启动主程序...")
    print("=" * 60)
    
    try:
        if debug:
            subprocess.run([sys.executable, 'main.py', '--debug'])
        else:
            subprocess.run([sys.executable, 'main.py'])
    except KeyboardInterrupt:
        print("\n\n程序已退出")
    except Exception as e:
        print(f"\n启动失败: {e}")


if __name__ == '__main__':
    main()

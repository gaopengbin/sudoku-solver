"""
OCR识别调试脚本
用于测试和调试数独图片识别
"""
import sys
from PIL import Image
from ocr_recognizer import SudokuOCR
from sudoku_solver import SudokuSolver
import numpy as np

def test_ocr_with_image(image_path):
    """
    测试OCR识别
    参数:
        image_path: 图片路径
    """
    print("=" * 60)
    print("数独OCR识别调试")
    print("=" * 60)
    
    # 加载图片
    try:
        img = Image.open(image_path)
        print(f"\n✓ 成功加载图片: {image_path}")
        print(f"  图片尺寸: {img.size}")
    except Exception as e:
        print(f"\n✗ 加载图片失败: {e}")
        return
    
    # 创建OCR识别器（启用调试模式）
    print("\n" + "=" * 60)
    print("开始OCR识别（调试模式）")
    print("=" * 60)
    
    ocr = SudokuOCR(debug=True)
    
    # 识别数独
    board = ocr.recognize_sudoku(img)
    
    # 显示识别结果
    print("\n" + "=" * 60)
    print("识别结果:")
    print("=" * 60)
    SudokuSolver.print_board(board)
    
    # 统计
    digit_count = np.count_nonzero(board)
    print(f"\n识别到 {digit_count} 个数字")
    
    # 检查有效性
    if SudokuSolver.is_valid_sudoku(board):
        print("✓ 数独有效")
    else:
        print("✗ 数独无效（可能存在重复数字）")
    
    # 尝试求解
    if digit_count > 0:
        print("\n" + "=" * 60)
        print("尝试求解...")
        print("=" * 60)
        
        solver = SudokuSolver(board)
        if solver.solve():
            print("\n✓ 求解成功!")
            solution = solver.get_solution()
            SudokuSolver.print_board(solution)
        else:
            print("\n✗ 无法求解（可能识别有误）")
    
    print("\n" + "=" * 60)
    print("调试文件已保存:")
    print("  - debug_preprocessed.png (预处理后的图像)")
    print("  - debug_cell_*.png (各个单元格图像)")
    print("=" * 60)


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python test_ocr_debug.py <图片路径>")
        print("\n示例:")
        print("  python test_ocr_debug.py selected_area.png")
        print("  python test_ocr_debug.py sudoku.jpg")
        
        # 尝试使用默认图片
        import os
        if os.path.exists('selected_area.png'):
            print("\n检测到 selected_area.png，使用该图片进行测试...")
            test_ocr_with_image('selected_area.png')
        else:
            print("\n请先使用屏幕选择功能截取数独图片")
    else:
        image_path = sys.argv[1]
        test_ocr_with_image(image_path)


if __name__ == '__main__':
    main()

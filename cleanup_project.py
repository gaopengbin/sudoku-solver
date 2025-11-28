import os
import shutil

# 定义要保留的核心文件和文件夹
KEEP_FILES = {
    # 核心代码
    'main_modern.py',
    'gui_modern.py',
    'knn_recognizer.py',
    'train_knn_model.py',
    'screen_selector.py',
    'sudoku_solver.py',
    
    # 辅助脚本
    'build_exe.bat',
    'convert_icon.py',
    '启动-现代版.bat',
    'cleanup_project.py',
    'requirements.txt',
    'README.md',
    
    # 资源文件
    'favicon-32x32.png',
    'icon.ico',
    'knn_digits_model.xml',
}

# 也要保留 dist 和 build 文件夹（打包用的）
KEEP_DIRS = {'dist', 'build', '.git', '.vscode', '__pycache__'}

def cleanup():
    if not os.path.exists('backup'):
        os.makedirs('backup')
        print("创建备份文件夹: backup/")

    # 获取当前目录下的所有文件和文件夹
    for item in os.listdir('.'):
        # 忽略备份文件夹本身
        if item == 'backup':
            continue
            
        # 检查是否在保留列表中
        if item in KEEP_FILES:
            print(f"保留: {item}")
            continue
            
        if item in KEEP_DIRS:
            print(f"保留文件夹: {item}")
            continue

        # 如果是文件夹，且不在保留列表中，移动到 backup
        if os.path.isdir(item):
            try:
                # 检查是否是 __pycache__ 等可能需要特殊处理的，但在 KEEP_DIRS 里已经处理了
                target = os.path.join('backup', item)
                if os.path.exists(target):
                    shutil.rmtree(target) # 如果备份里已有，先删除
                shutil.move(item, 'backup/')
                print(f"已归档文件夹: {item}")
            except Exception as e:
                print(f"移动文件夹失败 {item}: {e}")
            continue

        # 移动文件
        try:
            shutil.move(item, os.path.join('backup', item))
            print(f"已归档文件: {item}")
        except Exception as e:
            print(f"移动文件失败 {item}: {e}")

    print("\n清理完成！所有旧文件已移动到 backup/ 文件夹。")
    print("确认无误后，你可以手动删除 backup 文件夹。")

if __name__ == '__main__':
    cleanup()

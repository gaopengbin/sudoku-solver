@echo off
echo ==========================================
echo 正在打包 数独求解器 (现代专业版)...
echo ==========================================
echo.

:: 确保安装了 pyinstaller
pip install pyinstaller -q

:: 清理旧的构建文件
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist *.spec del *.spec

:: 生成ico图标
python convert_icon.py

:: 执行打包
:: --onefile: 打包成单个exe
:: --noconsole: 不显示黑框控制台
:: --name: 指定exe名字
:: --icon: 指定exe文件图标
:: --add-data: 打包资源文件 (Windows使用;分隔)
:: --hidden-import: 显式导入可能被漏掉的库
pyinstaller --onefile ^
            --noconsole ^
            --clean ^
            --name "SudokuSolver_Modern" ^
            --icon "icon.ico" ^
            --add-data "favicon-32x32.png;." ^
            --add-data "icon.ico;." ^
            --hidden-import "PIL" ^
            --hidden-import "PIL._tkinter_finder" ^
            --hidden-import "cv2" ^
            --hidden-import "numpy" ^
            main_modern.py

echo.
echo ==========================================
echo 打包完成！
echo 文件位于: dist\SudokuSolver_Modern.exe
echo.
echo 提示: 运行exe时，请确保同目录下有 knn_digits_model.xml
echo (如果没有，程序会自动重新训练)
echo ==========================================
pause

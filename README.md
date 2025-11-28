# Sudoku Solver with Desktop Area Selection

一个支持实时桌面区域选择和图像识别的数独解题工具。

## 功能特性

- 🖱️ **桌面区域框选**: 通过鼠标拖拽选择屏幕上的数独区域
- 🖥️ **多显示器支持**: 支持在任意显示器上框选区域（v1.1新增）
- 🔍 **OCR识别**: 使用Tesseract OCR识别数独数字
- 🧩 **智能求解**: 使用回溯算法快速求解数独
- 🎨 **可视化界面**: 直观的GUI界面显示识别结果和解题过程

## 安装依赖

### 1. 安装Tesseract OCR

**Windows:**
- 下载安装: https://github.com/UB-Mannheim/tesseract/wiki
- 默认安装路径: `C:\Program Files\Tesseract-OCR\tesseract.exe`

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

### 2. 安装Python依赖

```bash
pip install -r requirements.txt
```

## 📥 下载与安装

### 方式一：直接下载 EXE (推荐)

如果你不想安装 Python 环境，可以直接下载打包好的程序：

1. 前往 [Releases](https://github.com/yourusername/sudoku-solver/releases) 页面 (示例)
2. 下载 `SudokuSolver_Modern.exe`
3. 双击直接运行

**首次运行说明**: 
- 第一次打开时，程序会自动进行AI模型训练（约需10秒），请耐心等待。
- 训练完成后即可正常使用。

### 方式二：源码运行

1. 克隆仓库
```bash
git clone https://github.com/yourusername/sudoku-solver.git
```

```bash
python main_knn.py
```

**为什么推荐？**
- ✅ **更准确**: 使用专门训练的KNN机器学习模型识别数字，而非通用OCR
- ✅ **透视矫正**: 自动纠正倾斜的图片，无论怎么截图都能识别
- ✅ **无需Tesseract**: 纯Python+OpenCV实现，无需安装外部软件
- ✅ **自动训练**: 首次运行会自动利用系统字体训练模型，适应性强

**使用流程**:
1. 启动程序（首次运行会训练模型，约10秒）
2. 点击"选择区域"截取数独
3. 点击"OCR识别"（这里实际是AI识别）
4. 几乎不需要手动修正

---

### 🥇 交互式输入（100%准确）

```bash
python interactive_input.py
```

**适用场景**: 图片质量极差或AI识别失败时
- ✅ **100%准确率** - 人眼识别
- ✅ **速度快** - 熟练后1-2分钟完成

---

### 🥈 增强版OCR (需要Tesseract)

```bash
python main_enhanced.py
```
**适用场景**: 已安装Tesseract且想用传统OCR时

---

### 🥉 原版 - 纯OCR模式（不推荐）

```bash
python main.py
```

**注意**: 识别率低（20-40%），不推荐使用

## 项目结构

```
sudoku-solver/
├── interactive_input.py # 🥇 交互式输入（强烈推荐）
├── main_enhanced.py     # 🥈 增强版主程序（OCR+编辑）
├── ocr_recognizer_v2.py # 🥉 改进版OCR识别
├── main.py              # 原版主程序（纯OCR）
├── gui_enhanced.py      # 增强版GUI
├── gui.py               # 原版GUI
├── screen_selector.py   # 屏幕区域选择模块
├── ocr_recognizer.py    # OCR识别模块
├── sudoku_solver.py     # 数独求解算法
├── requirements.txt     # 依赖包列表
├── 识别方案对比.md      # 📊 方案详细对比
├── 使用指南.md          # 详细使用指南
└── README.md            # 项目说明
```

## 注意事项

- ⚠️ **OCR识别准确率有限，建议使用增强版手动修正**
- 确保数独图片清晰，数字易于识别
- 建议使用标准9x9数独格式
- 首次使用需要配置Tesseract路径
- **多显示器用户**: 程序会自动检测所有显示器，可以在任意屏幕上框选

## 💡 使用建议

### 🎯 最佳方案：交互式输入

**强烈推荐使用交互式输入，而不是OCR！**

**为什么？**
- ✅ **准确率**: 100% vs OCR的20-40%
- ✅ **总时间**: 1-2分钟 vs OCR识别10秒+检查修正3-5分钟
- ✅ **无需配置**: 不需要安装Tesseract
- ✅ **体验更好**: 边看图边输入，直观高效

**实际对比**:
```
OCR方案:
  识别 10秒 → 检查所有数字 3分钟 → 修正错误 1分钟 = 总计4分钟+
  
交互式输入:
  打开图片 5秒 → 对照输入 1-2分钟 = 总计1-2分钟
  
结论: 交互式输入更快！
```

**使用方法**:
```bash
python interactive_input.py
# 或双击 "启动-交互式输入.bat"
```

详见: [识别方案对比.md](识别方案对比.md)

## 多显示器支持说明

程序启动后：
1. 选择界面会覆盖所有显示器（半透明黑色遮罩）
2. 如果有多个显示器，会显示绿色虚线边界标识每个显示器
3. 可以在任意显示器上拖拽鼠标框选数独区域
4. 支持负坐标和跨显示器截图

测试命令：
```bash
python screen_selector.py  # 单独测试屏幕选择功能
```

## 故障排除

### OCR识别全是0？

**原因**: Tesseract缺少英文语言包

**解决方案**: 查看 [TESSERACT_SETUP.md](TESSERACT_SETUP.md) 获取详细安装指南

**快速检查**:
```bash
python check_tesseract.py  # 检查Tesseract配置
```

**快速修复**（需要管理员权限）:
```powershell
# 以管理员身份运行PowerShell
python download_tessdata.py
```

### 调试模式

启用调试模式查看详细识别信息：
```bash
python main.py --debug
```

调试模式会：
- 输出每个单元格的识别过程
- 保存预处理图像 `debug_preprocessed.png`
- 保存单元格图像 `debug_cell_*.png`

### 测试OCR识别

```bash
python test_ocr_debug.py selected_area.png
```

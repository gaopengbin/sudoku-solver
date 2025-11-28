# Tesseract OCR 安装和配置指南

## 问题诊断

你的Tesseract已安装，但**缺少英文语言包**，导致OCR识别全是0。

```
✓ Tesseract已安装: C:\Program Files\Tesseract-OCR\tesseract.exe
✗ 缺少语言包: eng.traineddata
```

## 解决方案（3种方法）

### 方法1: 以管理员身份下载语言包（推荐）

1. **以管理员身份打开PowerShell**
   - 按 `Win + X`
   - 选择"Windows PowerShell (管理员)"或"终端(管理员)"

2. **切换到项目目录**
   ```powershell
   cd d:\03MyCode\play\py\sudoku-solver
   ```

3. **运行下载脚本**
   ```powershell
   python download_tessdata.py
   ```

4. **验证安装**
   ```powershell
   python check_tesseract.py
   ```

---

### 方法2: 手动下载语言包

1. **下载语言包**
   - 访问: https://github.com/tesseract-ocr/tessdata/raw/main/eng.traineddata
   - 或使用备用链接: https://github.com/tesseract-ocr/tessdata_fast/raw/main/eng.traineddata
   - 文件大小约 24 MB

2. **复制到tessdata目录**
   - 将下载的 `eng.traineddata` 文件复制到:
   - `C:\Program Files\Tesseract-OCR\tessdata\`
   - 需要管理员权限

3. **验证**
   ```powershell
   python check_tesseract.py
   ```

---

### 方法3: 重新安装Tesseract（最彻底）

1. **卸载当前版本**
   - 控制面板 → 程序和功能
   - 找到 Tesseract-OCR
   - 卸载

2. **下载完整安装包**
   - 访问: https://github.com/UB-Mannheim/tesseract/wiki
   - 下载最新版本（例如: tesseract-ocr-w64-setup-5.3.3.20231005.exe）

3. **安装时注意**
   - ✅ 勾选 "Additional language data"
   - ✅ 选择 "English" 语言包
   - 使用默认安装路径: `C:\Program Files\Tesseract-OCR`

4. **验证安装**
   ```powershell
   python check_tesseract.py
   ```

---

## 验证步骤

安装完成后，运行以下命令验证：

```powershell
# 1. 检查Tesseract配置
python check_tesseract.py

# 2. 测试OCR识别（使用调试模式）
python test_ocr_debug.py

# 3. 启动主程序
python main.py --debug
```

---

## 预期结果

正确安装后，`check_tesseract.py` 应该显示：

```
✓ 找到: C:\Program Files\Tesseract-OCR\tesseract.exe
✓ tessdata目录存在
✓ 英文语言包存在
✓ Tesseract版本: tesseract 5.x.x
✓ OCR识别正常!
```

---

## 常见问题

### Q: 为什么需要管理员权限？
A: `C:\Program Files` 目录需要管理员权限才能写入文件。

### Q: 可以安装到其他目录吗？
A: 可以，但需要修改代码中的路径配置。

### Q: 下载速度慢怎么办？
A: 可以使用国内镜像或VPN，或者直接从GitHub下载后手动复制。

### Q: 安装后还是识别不准确？
A: 
1. 确保数独图片清晰
2. 使用调试模式查看详细信息: `python main.py --debug`
3. 查看生成的 `debug_cell_*.png` 文件
4. 可能需要调整预处理参数

---

## 下一步

语言包安装完成后：

1. **测试OCR功能**
   ```powershell
   python test_ocr_debug.py selected_area.png
   ```

2. **启动主程序（调试模式）**
   ```powershell
   python main.py --debug
   ```

3. **查看识别过程**
   - 控制台会输出详细的识别信息
   - 每个单元格的黑白像素比例
   - OCR识别结果

---

## 技术支持

如果以上方法都无法解决问题，请：

1. 查看 `debug_preprocessed.png` - 预处理后的图像
2. 查看 `debug_cell_*.png` - 各个单元格图像
3. 检查数独图片质量和格式
4. 尝试不同的数独图片

---

**重要提示**: 必须先解决Tesseract语言包问题，OCR才能正常工作！

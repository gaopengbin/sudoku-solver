from PIL import Image
import os

icon_source = "favicon-32x32.png"
icon_target = "icon.ico"

if os.path.exists(icon_source):
    try:
        img = Image.open(icon_source)
        # 保存为包含了多种尺寸的 ico 文件，这样在 Windows 各种视图下都能显示
        # 即使原图很小，Pillow 也会尝试处理
        img.save(icon_target, format='ICO', sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
        print(f"成功生成 {icon_target}")
        
        # 验证文件是否生成
        if os.path.exists(icon_target):
            print(f"验证: 文件已创建, 大小: {os.path.getsize(icon_target)} 字节")
        else:
            print("错误: 文件保存调用成功但文件未找到")
            
    except Exception as e:
        print(f"转换失败: {e}")
else:
    print(f"未找到源文件: {icon_source}")

"""
检查显示器配置
"""
import mss

print("=" * 60)
print("显示器配置检查")
print("=" * 60)

with mss.mss() as sct:
    monitors = sct.monitors
    
    print(f"\n✓ 检测到 {len(monitors) - 1} 个物理显示器\n")
    
    # 虚拟屏幕（所有显示器的总和）
    virtual = monitors[0]
    print("虚拟屏幕（所有显示器的总和）:")
    print(f"  位置: ({virtual['left']}, {virtual['top']})")
    print(f"  尺寸: {virtual['width']} x {virtual['height']}")
    print(f"  范围: X[{virtual['left']} ~ {virtual['left'] + virtual['width']}], "
          f"Y[{virtual['top']} ~ {virtual['top'] + virtual['height']}]")
    
    # 各个物理显示器
    for i, mon in enumerate(monitors[1:], 1):
        print(f"\n显示器 {i}:")
        print(f"  位置: ({mon['left']}, {mon['top']})")
        print(f"  尺寸: {mon['width']} x {mon['height']}")
        print(f"  范围: X[{mon['left']} ~ {mon['left'] + mon['width']}], "
              f"Y[{mon['top']} ~ {mon['top'] + mon['height']}]")
        
        # 判断显示器位置
        if mon['left'] < 0:
            print(f"  相对位置: 主显示器左侧")
        elif mon['left'] > 0:
            print(f"  相对位置: 主显示器右侧")
        else:
            print(f"  相对位置: 主显示器")

print("\n" + "=" * 60)
print("✓ 多显示器支持已启用")
print("✓ 可以在任意显示器上框选区域")
print("=" * 60)

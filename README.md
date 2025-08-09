# UI自动化截图结果校验方案

## 概述

这是一个综合的UI自动化截图结果校验方案，专门解决UI自动化测试中的截图校验问题。

## 主要特性

- **多种校验策略**: 模板匹配、OCR文字识别、颜色分析、边缘检测等
- **抗干扰能力**: 对像素偏移、文字变化、布局变化有良好的容忍性
- **灵活配置**: 支持场景化配置和参数调整
- **差异可视化**: 自动生成差异图像，便于问题定位

## 安装依赖

```bash
pip install opencv-python numpy pillow pytesseract pyyaml
```

## 快速开始

```python
from ui_validator import UIValidator, ValidationStrategy

# 创建校验器
validator = UIValidator()

# 基础校验
results = validator.validate_screenshot(
    current_screenshot="screenshots/current.png",
    baseline_screenshot="screenshots/baseline.png"
)

print(f"校验结果: {results['overall_success']}")
```

## 校验策略

1. **模板匹配**: 适合固定UI元素
2. **OCR文字识别**: 适合文字内容校验
3. **颜色分析**: 适合主题色彩校验
4. **边缘检测**: 适合绘图元素校验
5. **布局分析**: 适合整体布局校验
6. **特征匹配**: 适合复杂UI元素
7. **感知哈希**: 适合整体相似度校验
8. **区域校验**: 适合特定区域校验

## 使用示例

运行示例代码：
```bash
python example_usage.py
```

## 配置文件

使用 `config.yaml` 进行参数配置，支持场景化配置。

## 最佳实践

- 根据UI元素类型选择合适的校验策略
- 设置忽略区域避免无关变化影响
- 定期更新基准图像
- 使用差异图像进行问题定位 
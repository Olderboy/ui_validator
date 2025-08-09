#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI校验器使用示例
"""

import os
import logging
from ui_validator import UIValidator, ValidationStrategy

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def example_basic_validation():
    """基础校验示例"""
    print("=== 基础校验示例 ===")
    
    validator = UIValidator()
    
    results = validator.validate_screenshot(
        current_screenshot="screenshots/current.png",
        baseline_screenshot="screenshots/baseline.png"
    )
    
    print(f"校验结果: {results['overall_success']}")
    print(f"平均置信度: {results['average_confidence']:.3f}")

def example_custom_strategies():
    """自定义策略示例"""
    print("\n=== 自定义策略示例 ===")
    
    validator = UIValidator()
    
    strategies = [
        ValidationStrategy.TEMPLATE_MATCHING,
        ValidationStrategy.OCR_TEXT,
        ValidationStrategy.PERCEPTUAL_HASH
    ]
    
    results = validator.validate_screenshot(
        current_screenshot="screenshots/current.png",
        baseline_screenshot="screenshots/baseline.png",
        strategies=strategies
    )
    
    print(f"使用策略: {[s.value for s in strategies]}")
    print(f"校验结果: {results['overall_success']}")

def create_sample_screenshots():
    """创建示例截图"""
    import cv2
    import numpy as np
    
    os.makedirs("screenshots", exist_ok=True)
    
    if not os.path.exists("screenshots/baseline.png"):
        img = np.ones((400, 600, 3), dtype=np.uint8) * 255
        
        cv2.rectangle(img, (0, 0), (600, 50), (200, 200, 200), -1)
        cv2.putText(img, "Sample App", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        
        cv2.rectangle(img, (50, 100), (150, 140), (100, 150, 200), -1)
        cv2.putText(img, "Button", (70, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        cv2.imwrite("screenshots/baseline.png", img)
        print("基准图像已创建")
    
    if not os.path.exists("screenshots/current.png"):
        img = cv2.imread("screenshots/baseline.png")
        cv2.rectangle(img, (50, 100), (150, 140), (120, 170, 220), -1)
        cv2.imwrite("screenshots/current.png", img)
        print("当前图像已创建")

def main():
    """主函数"""
    print("UI校验器使用示例")
    print("=" * 50)
    
    create_sample_screenshots()
    example_basic_validation()
    example_custom_strategies()
    
    print("\n" + "=" * 50)
    print("示例执行完成！")

if __name__ == "__main__":
    main() 
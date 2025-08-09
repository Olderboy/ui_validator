#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI校验器测试文件
"""

import unittest
import os
import cv2
import numpy as np
from ui_validator import UIValidator, ValidationStrategy

class TestUIValidator(unittest.TestCase):
    """UI校验器测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.validator = UIValidator()
        self.test_dir = "test_screenshots"
        os.makedirs(self.test_dir, exist_ok=True)
        
        # 创建测试图像
        self.create_test_images()
    
    def create_test_images(self):
        """创建测试图像"""
        # 创建基准图像
        baseline_img = np.ones((300, 400, 3), dtype=np.uint8) * 255
        
        # 添加UI元素
        cv2.rectangle(baseline_img, (0, 0), (400, 50), (200, 200, 200), -1)
        cv2.putText(baseline_img, "Test App", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        
        cv2.rectangle(baseline_img, (50, 100), (150, 140), (100, 150, 200), -1)
        cv2.putText(baseline_img, "Button", (70, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        cv2.rectangle(baseline_img, (200, 100), (350, 140), (255, 255, 255), 2)
        cv2.putText(baseline_img, "Input Text", (210, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 100), 1)
        
        cv2.imwrite(os.path.join(self.test_dir, "baseline.png"), baseline_img)
        
        # 创建当前图像（稍微不同）
        current_img = baseline_img.copy()
        cv2.rectangle(current_img, (50, 100), (150, 140), (120, 170, 220), -1)
        cv2.putText(current_img, "Changed Text", (210, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 100, 100), 1)
        
        cv2.imwrite(os.path.join(self.test_dir, "current.png"), current_img)
    
    def test_basic_validation(self):
        """测试基础校验"""
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png")
        )
        
        self.assertIn('overall_success', results)
        self.assertIn('average_confidence', results)
        self.assertIn('detailed_results', results)
    
    def test_template_matching(self):
        """测试模板匹配"""
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png"),
            strategies=[ValidationStrategy.TEMPLATE_MATCHING]
        )
        
        self.assertIn('detailed_results', results)
        if results['detailed_results']:
            result = results['detailed_results'][0]
            self.assertEqual(result.strategy, ValidationStrategy.TEMPLATE_MATCHING)
    
    def test_ocr_text(self):
        """测试OCR文字识别"""
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png"),
            strategies=[ValidationStrategy.OCR_TEXT]
        )
        
        self.assertIn('detailed_results', results)
        if results['detailed_results']:
            result = results['detailed_results'][0]
            self.assertEqual(result.strategy, ValidationStrategy.OCR_TEXT)
    
    def test_color_analysis(self):
        """测试颜色分析"""
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png"),
            strategies=[ValidationStrategy.COLOR_ANALYSIS]
        )
        
        self.assertIn('detailed_results', results)
        if results['detailed_results']:
            result = results['detailed_results'][0]
            self.assertEqual(result.strategy, ValidationStrategy.COLOR_ANALYSIS)
    
    def test_edge_detection(self):
        """测试边缘检测"""
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png"),
            strategies=[ValidationStrategy.EDGE_DETECTION]
        )
        
        self.assertIn('detailed_results', results)
        if results['detailed_results']:
            result = results['detailed_results'][0]
            self.assertEqual(result.strategy, ValidationStrategy.EDGE_DETECTION)
    
    def test_layout_analysis(self):
        """测试布局分析"""
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png"),
            strategies=[ValidationStrategy.LAYOUT_ANALYSIS]
        )
        
        self.assertIn('detailed_results', results)
        if results['detailed_results']:
            result = results['detailed_results'][0]
            self.assertEqual(result.strategy, ValidationStrategy.LAYOUT_ANALYSIS)
    
    def test_feature_matching(self):
        """测试特征匹配"""
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png"),
            strategies=[ValidationStrategy.FEATURE_MATCHING]
        )
        
        self.assertIn('detailed_results', results)
        if results['detailed_results']:
            result = results['detailed_results'][0]
            self.assertEqual(result.strategy, ValidationStrategy.FEATURE_MATCHING)
    
    def test_perceptual_hash(self):
        """测试感知哈希"""
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png"),
            strategies=[ValidationStrategy.PERCEPTUAL_HASH]
        )
        
        self.assertIn('detailed_results', results)
        if results['detailed_results']:
            result = results['detailed_results'][0]
            self.assertEqual(result.strategy, ValidationStrategy.PERCEPTUAL_HASH)
    
    def test_region_based(self):
        """测试区域校验"""
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png"),
            strategies=[ValidationStrategy.REGION_BASED]
        )
        
        self.assertIn('detailed_results', results)
        if results['detailed_results']:
            result = results['detailed_results'][0]
            self.assertEqual(result.strategy, ValidationStrategy.REGION_BASED)
    
    def test_diff_generation(self):
        """测试差异图像生成"""
        success = self.validator.generate_diff_image(
            current=os.path.join(self.test_dir, "current.png"),
            baseline=os.path.join(self.test_dir, "baseline.png"),
            output=os.path.join(self.test_dir, "diff.png")
        )
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(os.path.join(self.test_dir, "diff.png")))
    
    def test_baseline_creation(self):
        """测试基准图像创建"""
        success = self.validator.create_baseline(
            screenshot_path=os.path.join(self.test_dir, "current.png"),
            baseline_path=os.path.join(self.test_dir, "new_baseline.png")
        )
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(os.path.join(self.test_dir, "new_baseline.png")))
    
    def test_custom_config(self):
        """测试自定义配置"""
        custom_config = {
            "template_matching": {
                "threshold": 0.7
            },
            "ocr_text": {
                "confidence_threshold": 0.6
            }
        }
        
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png"),
            custom_config=custom_config
        )
        
        self.assertIn('overall_success', results)
    
    def test_validation_summary(self):
        """测试校验结果摘要"""
        results = self.validator.validate_screenshot(
            current_screenshot=os.path.join(self.test_dir, "current.png"),
            baseline_screenshot=os.path.join(self.test_dir, "baseline.png")
        )
        
        summary = self.validator.get_validation_summary(results['detailed_results'])
        
        self.assertIn('overall_success', summary)
        self.assertIn('total_strategies', summary)
        self.assertIn('successful_strategies', summary)
        self.assertIn('average_confidence', summary)
    
    def tearDown(self):
        """测试后清理"""
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

if __name__ == "__main__":
    unittest.main() 
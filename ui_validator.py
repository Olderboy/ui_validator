#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI截图结果校验器
综合解决方案，解决UI自动化测试中的截图校验问题
"""

import cv2
import numpy as np
import pytesseract
from PIL import Image, ImageDraw, ImageFont
import json
import os
import logging
from typing import Dict, List, Tuple, Optional, Union
from dataclasses import dataclass
from enum import Enum
import hashlib
import base64
from io import BytesIO

# 导入扩展功能
from ui_validator_extensions import UIValidatorExtensions

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ValidationStrategy(Enum):
    """校验策略枚举"""
    TEMPLATE_MATCHING = "template_matching"      # 模板匹配
    OCR_TEXT = "ocr_text"                        # OCR文字识别
    COLOR_ANALYSIS = "color_analysis"            # 颜色分析
    EDGE_DETECTION = "edge_detection"            # 边缘检测
    LAYOUT_ANALYSIS = "layout_analysis"          # 布局分析
    FEATURE_MATCHING = "feature_matching"        # 特征匹配
    PERCEPTUAL_HASH = "perceptual_hash"          # 感知哈希
    REGION_BASED = "region_based"                # 区域校验

@dataclass
class ValidationResult:
    """校验结果数据类"""
    success: bool
    confidence: float
    message: str
    details: Dict
    strategy: ValidationStrategy
    execution_time: float

class UIValidator:
    """UI截图结果校验器主类"""
    
    def __init__(self, config: Dict = None):
        """
        初始化校验器
        
        Args:
            config: 配置字典
        """
        self.config = config or self._get_default_config()
        self.extensions = UIValidatorExtensions()
        
        # 设置OCR路径（Windows）
        if os.name == 'nt':
            pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    
    def _get_default_config(self) -> Dict:
        """获取默认配置"""
        return {
            "template_matching": {
                "threshold": 0.8,
                "max_scale": 1.2,
                "min_scale": 0.8
            },
            "ocr": {
                "lang": "chi_sim+eng",
                "confidence_threshold": 60,
                "preprocessing": True
            },
            "color_analysis": {
                "tolerance": 30,
                "dominant_colors_count": 5
            },
            "edge_detection": {
                "threshold": 100,
                "similarity_threshold": 0.8
            },
            "perceptual_hash": {
                "hash_size": 8,
                "similarity_threshold": 0.9
            },
            "region_based": {
                "ignore_regions": [],
                "focus_regions": []
            }
        }
    
    def validate_screenshot(self, 
                          current_screenshot: str,
                          baseline_screenshot: str,
                          strategies: List[ValidationStrategy] = None,
                          custom_config: Dict = None) -> Dict:
        """
        综合截图校验
        
        Args:
            current_screenshot: 当前截图路径
            baseline_screenshot: 基准截图路径
            strategies: 校验策略列表
            custom_config: 自定义配置
            
        Returns:
            校验结果字典
        """
        import time
        
        if strategies is None:
            strategies = [
                ValidationStrategy.PERCEPTUAL_HASH,
                ValidationStrategy.TEMPLATE_MATCHING,
                ValidationStrategy.OCR_TEXT
            ]
        
        if custom_config:
            self.config.update(custom_config)
        
        results = {
            "overall_success": False,
            "strategies": {},
            "summary": {},
            "execution_time": 0
        }
        
        start_time = time.time()
        
        # 执行各种校验策略
        for strategy in strategies:
            try:
                if strategy == ValidationStrategy.TEMPLATE_MATCHING:
                    result = self._validate_template_matching(current_screenshot, baseline_screenshot)
                elif strategy == ValidationStrategy.OCR_TEXT:
                    result = self._validate_ocr_text(current_screenshot, baseline_screenshot)
                elif strategy == ValidationStrategy.COLOR_ANALYSIS:
                    result = self._validate_color_analysis(current_screenshot, baseline_screenshot)
                elif strategy == ValidationStrategy.EDGE_DETECTION:
                    result = self._validate_edge_detection(current_screenshot, baseline_screenshot)
                elif strategy == ValidationStrategy.LAYOUT_ANALYSIS:
                    result = self._validate_layout_analysis(current_screenshot, baseline_screenshot)
                elif strategy == ValidationStrategy.FEATURE_MATCHING:
                    result = self._validate_feature_matching(current_screenshot, baseline_screenshot)
                elif strategy == ValidationStrategy.PERCEPTUAL_HASH:
                    result = self._validate_perceptual_hash(current_screenshot, baseline_screenshot)
                elif strategy == ValidationStrategy.REGION_BASED:
                    result = self._validate_region_based(current_screenshot, baseline_screenshot)
                else:
                    continue
                
                results["strategies"][strategy.value] = {
                    "success": result.success,
                    "confidence": result.confidence,
                    "message": result.message,
                    "details": result.details,
                    "execution_time": result.execution_time
                }
                
            except Exception as e:
                logger.error(f"策略 {strategy.value} 执行失败: {e}")
                results["strategies"][strategy.value] = {
                    "success": False,
                    "confidence": 0.0,
                    "message": f"执行异常: {str(e)}",
                    "details": {},
                    "execution_time": 0
                }
        
        # 计算总体结果
        execution_time = time.time() - start_time
        results["execution_time"] = execution_time
        
        # 根据策略权重计算总体成功率
        strategy_weights = {
            ValidationStrategy.PERCEPTUAL_HASH.value: 0.3,
            ValidationStrategy.TEMPLATE_MATCHING.value: 0.25,
            ValidationStrategy.OCR_TEXT.value: 0.2,
            ValidationStrategy.FEATURE_MATCHING.value: 0.15,
            ValidationStrategy.COLOR_ANALYSIS.value: 0.1
        }
        
        total_confidence = 0.0
        total_weight = 0.0
        
        for strategy_name, result in results["strategies"].items():
            weight = strategy_weights.get(strategy_name, 0.1)
            total_confidence += result["confidence"] * weight
            total_weight += weight
        
        overall_confidence = total_confidence / total_weight if total_weight > 0 else 0.0
        overall_success = overall_confidence >= 0.7  # 总体阈值
        
        results["overall_success"] = overall_success
        results["summary"] = {
            "overall_confidence": overall_confidence,
            "successful_strategies": sum(1 for r in results["strategies"].values() if r["success"]),
            "total_strategies": len(results["strategies"])
        }
        
        return results
    
    def _validate_template_matching(self, current: str, baseline: str) -> ValidationResult:
        """模板匹配校验"""
        import time
        start_time = time.time()
        
        config = self.config["template_matching"]
        result = self.extensions.validate_template_matching(
            current, baseline, config["threshold"]
        )
        
        execution_time = time.time() - start_time
        
        return ValidationResult(
            success=result["success"],
            confidence=result["confidence"],
            message=result["message"],
            details=result["details"],
            strategy=ValidationStrategy.TEMPLATE_MATCHING,
            execution_time=execution_time
        )
    
    def _validate_ocr_text(self, current: str, baseline: str) -> ValidationResult:
        """OCR文字识别校验"""
        import time
        start_time = time.time()
        
        try:
            config = self.config["ocr"]
            
            # 读取图像
            current_img = cv2.imread(current)
            baseline_img = cv2.imread(baseline)
            
            if current_img is None or baseline_img is None:
                return ValidationResult(
                    success=False,
                    confidence=0.0,
                    message="无法读取图像文件",
                    details={},
                    strategy=ValidationStrategy.OCR_TEXT,
                    execution_time=time.time() - start_time
                )
            
            # 预处理图像
            if config["preprocessing"]:
                current_img = self._preprocess_image_for_ocr(current_img)
                baseline_img = self._preprocess_image_for_ocr(baseline_img)
            
            # OCR识别
            current_text = pytesseract.image_to_string(current_img, lang=config["lang"])
            baseline_text = pytesseract.image_to_string(baseline_img, lang=config["lang"])
            
            # 计算文本相似度
            similarity = self._calculate_text_similarity(current_text, baseline_text)
            
            success = similarity >= (config["confidence_threshold"] / 100.0)
            
            execution_time = time.time() - start_time
            
            return ValidationResult(
                success=success,
                confidence=similarity,
                message=f"OCR文字相似度: {similarity:.3f}",
                details={
                    "current_text_length": len(current_text),
                    "baseline_text_length": len(baseline_text),
                    "similarity": similarity
                },
                strategy=ValidationStrategy.OCR_TEXT,
                execution_time=execution_time
            )
            
        except Exception as e:
            logger.error(f"OCR校验失败: {e}")
            return ValidationResult(
                success=False,
                confidence=0.0,
                message=f"OCR校验异常: {str(e)}",
                details={},
                strategy=ValidationStrategy.OCR_TEXT,
                execution_time=time.time() - start_time
            )
    
    def _validate_color_analysis(self, current: str, baseline: str) -> ValidationResult:
        """颜色分析校验"""
        import time
        start_time = time.time()
        
        config = self.config["color_analysis"]
        
        # 使用扩展功能
        result = self.extensions.validate_color_analysis(
            current, [], config["tolerance"]
        )
        
        execution_time = time.time() - start_time
        
        return ValidationResult(
            success=result["success"],
            confidence=result["confidence"],
            message=result["message"],
            details=result["details"],
            strategy=ValidationStrategy.COLOR_ANALYSIS,
            execution_time=execution_time
        )
    
    def _validate_edge_detection(self, current: str, baseline: str) -> ValidationResult:
        """边缘检测校验"""
        import time
        start_time = time.time()
        
        config = self.config["edge_detection"]
        
        result = self.extensions.validate_edge_detection(
            current, baseline, config["threshold"]
        )
        
        execution_time = time.time() - start_time
        
        return ValidationResult(
            success=result["success"],
            confidence=result["confidence"],
            message=result["message"],
            details=result["details"],
            strategy=ValidationStrategy.EDGE_DETECTION,
            execution_time=execution_time
        )
    
    def _validate_layout_analysis(self, current: str, baseline: str) -> ValidationResult:
        """布局分析校验"""
        import time
        start_time = time.time()
        
        try:
            # 读取图像
            current_img = cv2.imread(current, cv2.IMREAD_GRAYSCALE)
            baseline_img = cv2.imread(baseline, cv2.IMREAD_GRAYSCALE)
            
            if current_img is None or baseline_img is None:
                return ValidationResult(
                    success=False,
                    confidence=0.0,
                    message="无法读取图像文件",
                    details={},
                    strategy=ValidationStrategy.LAYOUT_ANALYSIS,
                    execution_time=time.time() - start_time
                )
            
            # 确保尺寸一致
            if current_img.shape != baseline_img.shape:
                baseline_img = cv2.resize(baseline_img, (current_img.shape[1], current_img.shape[0]))
            
            # 检测布局元素（按钮、输入框等）
            current_elements = self._detect_layout_elements(current_img)
            baseline_elements = self._detect_layout_elements(baseline_img)
            
            # 计算布局相似度
            layout_similarity = self._calculate_layout_similarity(current_elements, baseline_elements)
            
            success = layout_similarity >= 0.8
            execution_time = time.time() - start_time
            
            return ValidationResult(
                success=success,
                confidence=layout_similarity,
                message=f"布局相似度: {layout_similarity:.3f}",
                details={
                    "current_elements": len(current_elements),
                    "baseline_elements": len(baseline_elements),
                    "layout_similarity": layout_similarity
                },
                strategy=ValidationStrategy.LAYOUT_ANALYSIS,
                execution_time=execution_time
            )
            
        except Exception as e:
            logger.error(f"布局分析校验失败: {e}")
            return ValidationResult(
                success=False,
                confidence=0.0,
                message=f"布局分析校验异常: {str(e)}",
                details={},
                strategy=ValidationStrategy.LAYOUT_ANALYSIS,
                execution_time=time.time() - start_time
            )
    
    def _validate_feature_matching(self, current: str, baseline: str) -> ValidationResult:
        """特征匹配校验"""
        import time
        start_time = time.time()
        
        try:
            # 读取图像
            current_img = cv2.imread(current)
            baseline_img = cv2.imread(baseline)
            
            if current_img is None or baseline_img is None:
                return ValidationResult(
                    success=False,
                    confidence=0.0,
                    message="无法读取图像文件",
                    details={},
                    strategy=ValidationStrategy.FEATURE_MATCHING,
                    execution_time=time.time() - start_time
                )
            
            # 转换为灰度图
            current_gray = cv2.cvtColor(current_img, cv2.COLOR_BGR2GRAY)
            baseline_gray = cv2.cvtColor(baseline_img, cv2.COLOR_BGR2GRAY)
            
            # 使用SIFT特征检测
            sift = cv2.SIFT_create()
            
            # 检测关键点和描述符
            current_kp, current_des = sift.detectAndCompute(current_gray, None)
            baseline_kp, baseline_des = sift.detectAndCompute(baseline_gray, None)
            
            if current_des is None or baseline_des is None:
                return ValidationResult(
                    success=False,
                    confidence=0.0,
                    message="无法检测到特征点",
                    details={},
                    strategy=ValidationStrategy.FEATURE_MATCHING,
                    execution_time=time.time() - start_time
                )
            
            # 特征匹配
            bf = cv2.BFMatcher()
            matches = bf.knnMatch(current_des, baseline_des, k=2)
            
            # 应用比率测试
            good_matches = []
            for match_pair in matches:
                if len(match_pair) == 2:
                    m, n = match_pair
                    if m.distance < 0.75 * n.distance:
                        good_matches.append(m)
            
            # 计算匹配度
            match_ratio = len(good_matches) / min(len(current_kp), len(baseline_kp)) if min(len(current_kp), len(baseline_kp)) > 0 else 0
            
            success = match_ratio >= 0.1  # 至少10%的特征点匹配
            execution_time = time.time() - start_time
            
            return ValidationResult(
                success=success,
                confidence=min(match_ratio * 5, 1.0),  # 缩放置信度
                message=f"特征匹配度: {match_ratio:.3f}",
                details={
                    "current_keypoints": len(current_kp),
                    "baseline_keypoints": len(baseline_kp),
                    "good_matches": len(good_matches),
                    "match_ratio": match_ratio
                },
                strategy=ValidationStrategy.FEATURE_MATCHING,
                execution_time=execution_time
            )
            
        except Exception as e:
            logger.error(f"特征匹配校验失败: {e}")
            return ValidationResult(
                success=False,
                confidence=0.0,
                message=f"特征匹配校验异常: {str(e)}",
                details={},
                strategy=ValidationStrategy.FEATURE_MATCHING,
                execution_time=time.time() - start_time
            )
    
    def _validate_perceptual_hash(self, current: str, baseline: str) -> ValidationResult:
        """感知哈希校验"""
        import time
        start_time = time.time()
        
        try:
            config = self.config["perceptual_hash"]
            
            # 计算感知哈希
            current_hash = self._calculate_perceptual_hash(current, config["hash_size"])
            baseline_hash = self._calculate_perceptual_hash(baseline, config["hash_size"])
            
            # 计算哈希相似度
            similarity = self._calculate_hash_similarity(current_hash, baseline_hash)
            
            success = similarity >= config["similarity_threshold"]
            execution_time = time.time() - start_time
            
            return ValidationResult(
                success=success,
                confidence=similarity,
                message=f"感知哈希相似度: {similarity:.3f}",
                details={
                    "current_hash": current_hash,
                    "baseline_hash": baseline_hash,
                    "similarity": similarity
                },
                strategy=ValidationStrategy.PERCEPTUAL_HASH,
                execution_time=execution_time
            )
            
        except Exception as e:
            logger.error(f"感知哈希校验失败: {e}")
            return ValidationResult(
                success=False,
                confidence=0.0,
                message=f"感知哈希校验异常: {str(e)}",
                details={},
                strategy=ValidationStrategy.PERCEPTUAL_HASH,
                execution_time=time.time() - start_time
            )
    
    def _validate_region_based(self, current: str, baseline: str) -> ValidationResult:
        """区域校验"""
        import time
        start_time = time.time()
        
        try:
            config = self.config["region_based"]
            
            # 读取图像
            current_img = cv2.imread(current)
            baseline_img = cv2.imread(baseline)
            
            if current_img is None or baseline_img is None:
                return ValidationResult(
                    success=False,
                    confidence=0.0,
                    message="无法读取图像文件",
                    details={},
                    strategy=ValidationStrategy.REGION_BASED,
                    execution_time=time.time() - start_time
                )
            
            # 确保尺寸一致
            if current_img.shape != baseline_img.shape:
                baseline_img = cv2.resize(baseline_img, (current_img.shape[1], current_img.shape[0]))
            
            # 处理忽略区域
            if config["ignore_regions"]:
                for region in config["ignore_regions"]:
                    x, y, w, h = region
                    current_img[y:y+h, x:x+w] = 0
                    baseline_img[y:y+h, x:x+w] = 0
            
            # 计算区域相似度
            similarity = self._calculate_region_similarity(current_img, baseline_img)
            
            success = similarity >= 0.9
            execution_time = time.time() - start_time
            
            return ValidationResult(
                success=success,
                confidence=similarity,
                message=f"区域相似度: {similarity:.3f}",
                details={
                    "similarity": similarity,
                    "ignore_regions": config["ignore_regions"]
                },
                strategy=ValidationStrategy.REGION_BASED,
                execution_time=execution_time
            )
            
        except Exception as e:
            logger.error(f"区域校验失败: {e}")
            return ValidationResult(
                success=False,
                confidence=0.0,
                message=f"区域校验异常: {str(e)}",
                details={},
                strategy=ValidationStrategy.REGION_BASED,
                execution_time=time.time() - start_time
            )
    
    def _calculate_region_similarity(self, img1: np.ndarray, img2: np.ndarray) -> float:
        """计算区域相似度"""
        # 转换为灰度图
        gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
        
        # 计算结构相似性
        return self._calculate_ssim(gray1, gray2)
    
    def _calculate_ssim(self, img1: np.ndarray, img2: np.ndarray) -> float:
        """计算结构相似性指数"""
        # 简化版SSIM计算
        mu1 = np.mean(img1)
        mu2 = np.mean(img2)
        
        sigma1_sq = np.var(img1)
        sigma2_sq = np.var(img2)
        sigma12 = np.mean((img1 - mu1) * (img2 - mu2))
        
        c1 = 0.01 ** 2
        c2 = 0.03 ** 2
        
        ssim = ((2 * mu1 * mu2 + c1) * (2 * sigma12 + c2)) / \
               ((mu1 ** 2 + mu2 ** 2 + c1) * (sigma1_sq + sigma2_sq + c2))
        
        return ssim
    
    def _calculate_perceptual_hash(self, image_path: str, hash_size: int = 8) -> str:
        """计算感知哈希"""
        try:
            # 读取图像
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                return ""
            
            # 调整大小
            img = cv2.resize(img, (hash_size, hash_size))
            
            # 计算平均值
            avg = np.mean(img)
            
            # 生成哈希
            hash_str = ""
            for i in range(hash_size):
                for j in range(hash_size):
                    hash_str += "1" if img[i, j] > avg else "0"
            
            return hash_str
            
        except Exception as e:
            logger.error(f"计算感知哈希失败: {e}")
            return ""
    
    def _calculate_hash_similarity(self, hash1: str, hash2: str) -> float:
        """计算哈希相似度"""
        if len(hash1) != len(hash2):
            return 0.0
        
        # 计算汉明距离
        hamming_distance = sum(c1 != c2 for c1, c2 in zip(hash1, hash2))
        
        # 转换为相似度
        similarity = 1.0 - (hamming_distance / len(hash1))
        return similarity
    
    def _extract_text_regions(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """提取文字区域"""
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 使用形态学操作检测文字区域
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        morph = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
        
        # 查找轮廓
        contours, _ = cv2.findContours(morph, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 过滤文字区域
        text_regions = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 100:  # 过滤小区域
                x, y, w, h = cv2.boundingRect(contour)
                # 过滤不合理的宽高比
                if 0.1 < w/h < 10:
                    text_regions.append((x, y, w, h))
        
        return text_regions
    
    def _extract_layout_features(self, image: np.ndarray) -> Dict:
        """提取布局特征"""
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 边缘检测
        edges = cv2.Canny(gray, 50, 150)
        
        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 分析布局特征
        layout_features = {
            "contour_count": len(contours),
            "total_area": sum(cv2.contourArea(c) for c in contours),
            "avg_contour_area": np.mean([cv2.contourArea(c) for c in contours]) if contours else 0,
            "image_size": image.shape[:2],
            "text_regions": self._extract_text_regions(image)
        }
        
        return layout_features
    
    def _calculate_layout_similarity(self, features1: Dict, features2: Dict) -> float:
        """计算布局相似度"""
        # 计算各特征的相似度
        similarities = []
        
        # 轮廓数量相似度
        if features1["contour_count"] + features2["contour_count"] > 0:
            contour_sim = 1 - abs(features1["contour_count"] - features2["contour_count"]) / \
                         max(features1["contour_count"], features2["contour_count"])
            similarities.append(contour_sim)
        
        # 总面积相似度
        if features1["total_area"] + features2["total_area"] > 0:
            area_sim = 1 - abs(features1["total_area"] - features2["total_area"]) / \
                      max(features1["total_area"], features2["total_area"])
            similarities.append(area_sim)
        
        # 平均轮廓面积相似度
        if features1["avg_contour_area"] + features2["avg_contour_area"] > 0:
            avg_area_sim = 1 - abs(features1["avg_contour_area"] - features2["avg_contour_area"]) / \
                          max(features1["avg_contour_area"], features2["avg_contour_area"])
            similarities.append(avg_area_sim)
        
        # 文字区域数量相似度
        text_count1 = len(features1["text_regions"])
        text_count2 = len(features2["text_regions"])
        if text_count1 + text_count2 > 0:
            text_sim = 1 - abs(text_count1 - text_count2) / max(text_count1, text_count2)
            similarities.append(text_sim)
        
        # 返回平均相似度
        return np.mean(similarities) if similarities else 0.0
    
    def generate_diff_image(self, current: str, baseline: str, output: str) -> bool:
        """生成差异图像"""
        try:
            # 读取图像
            current_img = cv2.imread(current)
            baseline_img = cv2.imread(baseline)
            
            if current_img is None or baseline_img is None:
                return False
            
            # 确保尺寸一致
            if current_img.shape != baseline_img.shape:
                baseline_img = cv2.resize(baseline_img, (current_img.shape[1], current_img.shape[0]))
            
            # 计算差异
            diff = cv2.absdiff(current_img, baseline_img)
            
            # 转换为灰度图
            gray_diff = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
            
            # 应用阈值
            _, thresh = cv2.threshold(gray_diff, 30, 255, cv2.THRESH_BINARY)
            
            # 查找轮廓
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # 在原图上绘制差异区域
            result_img = current_img.copy()
            for contour in contours:
                if cv2.contourArea(contour) > 100:  # 过滤小差异
                    x, y, w, h = cv2.boundingRect(contour)
                    cv2.rectangle(result_img, (x, y), (x + w, y + h), (0, 0, 255), 2)
            
            # 保存结果
            cv2.imwrite(output, result_img)
            logger.info(f"差异图像已保存: {output}")
            return True
            
        except Exception as e:
            logger.error(f"生成差异图像失败: {e}")
            return False
    
    def create_baseline(self, screenshot_path: str, baseline_path: str) -> bool:
        """创建基准图像"""
        try:
            import shutil
            shutil.copy2(screenshot_path, baseline_path)
            logger.info(f"基准图像已创建: {baseline_path}")
            return True
        except Exception as e:
            logger.error(f"创建基准图像失败: {e}")
            return False
    
    def get_validation_summary(self, results: List[ValidationResult]) -> Dict:
        """获取校验结果摘要"""
        if not results:
            return {
                "overall_success": False,
                "total_strategies": 0,
                "successful_strategies": 0,
                "average_confidence": 0.0,
                "execution_time": 0.0,
                "failed_strategies": []
            }
        
        successful_results = [r for r in results if r.success]
        failed_results = [r for r in results if not r.success]
        
        return {
            "overall_success": len(successful_results) > len(failed_results),
            "total_strategies": len(results),
            "successful_strategies": len(successful_results),
            "average_confidence": np.mean([r.confidence for r in results]),
            "execution_time": sum(r.execution_time for r in results),
            "failed_strategies": [r.strategy.value for r in failed_results],
            "successful_strategies": [r.strategy.value for r in successful_results]
        }
   
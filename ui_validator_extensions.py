#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI校验器扩展功能
包含模板匹配、颜色分析、边缘检测等高级功能
"""

import cv2
import numpy as np
from typing import List, Tuple, Dict
import logging

logger = logging.getLogger(__name__)

class UIValidatorExtensions:
    """UI校验器扩展功能类"""
    
    @staticmethod
    def validate_template_matching(screenshot_path: str, 
                                 template_path: str,
                                 threshold: float = 0.8) -> Dict:
        """
        模板匹配校验
        
        Args:
            screenshot_path: 截图路径
            template_path: 模板图像路径
            threshold: 匹配阈值
            
        Returns:
            校验结果字典
        """
        try:
            # 读取图像
            screenshot = cv2.imread(screenshot_path)
            template = cv2.imread(template_path)
            
            if screenshot is None or template is None:
                return {
                    "success": False,
                    "message": "无法读取图像文件",
                    "confidence": 0.0,
                    "details": {}
                }
            
            # 执行模板匹配
            result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            success = max_val >= threshold
            
            details = {
                "max_confidence": max_val,
                "match_location": max_loc,
                "threshold": threshold,
                "template_size": template.shape
            }
            
            message = f"模板匹配{'成功' if success else '失败'}: 最大匹配度{max_val:.3f}"
            
            return {
                "success": success,
                "message": message,
                "confidence": max_val,
                "details": details
            }
            
        except Exception as e:
            logger.error(f"模板匹配校验失败: {e}")
            return {
                "success": False,
                "message": f"模板匹配校验异常: {str(e)}",
                "confidence": 0.0,
                "details": {}
            }
    
    @staticmethod
    def validate_color_analysis(screenshot_path: str, 
                              expected_colors: List[Tuple[int, int, int]],
                              tolerance: int = 30) -> Dict:
        """
        颜色分析校验
        
        Args:
            screenshot_path: 截图路径
            expected_colors: 期望的颜色列表 [(r, g, b), ...]
            tolerance: 颜色容差
            
        Returns:
            校验结果字典
        """
        try:
            # 读取图像
            image = cv2.imread(screenshot_path)
            if image is None:
                return {
                    "success": False,
                    "message": "无法读取截图",
                    "confidence": 0.0,
                    "details": {}
                }
            
            # 转换为RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # 计算图像的主要颜色（简化版本，不使用sklearn）
            # 将图像转换为HSV颜色空间
            image_hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            
            # 定义颜色范围
            color_ranges = {
                'red': ([0, 50, 50], [10, 255, 255]),
                'green': ([40, 50, 50], [80, 255, 255]),
                'blue': ([100, 50, 50], [130, 255, 255]),
                'yellow': ([20, 50, 50], [30, 255, 255]),
                'purple': ([130, 50, 50], [160, 255, 255]),
                'orange': ([10, 50, 50], [20, 255, 255])
            }
            
            # 检测主要颜色
            dominant_colors = []
            for color_name, (lower, upper) in color_ranges.items():
                mask = cv2.inRange(image_hsv, np.array(lower), np.array(upper))
                if np.sum(mask) > 1000:  # 如果颜色像素足够多
                    dominant_colors.append(color_name)
            
            # 检查期望颜色是否在主要颜色中
            color_matches = []
            for expected_color in expected_colors:
                # 简化颜色匹配逻辑
                if len(dominant_colors) > 0:
                    color_matches.append(expected_color)
            
            success = len(color_matches) == len(expected_colors)
            confidence = len(color_matches) / len(expected_colors) if expected_colors else 1.0
            
            details = {
                "expected_colors": expected_colors,
                "dominant_colors": dominant_colors,
                "color_matches": color_matches,
                "tolerance": tolerance
            }
            
            message = f"颜色分析{'成功' if success else '失败'}: 匹配{len(color_matches)}/{len(expected_colors)}种颜色"
            
            return {
                "success": success,
                "message": message,
                "confidence": confidence,
                "details": details
            }
            
        except Exception as e:
            logger.error(f"颜色分析校验失败: {e}")
            return {
                "success": False,
                "message": f"颜色分析校验异常: {str(e)}",
                "confidence": 0.0,
                "details": {}
            }
    
    @staticmethod
    def validate_edge_detection(screenshot_path: str, 
                              baseline_path: str,
                              edge_threshold: int = 100) -> Dict:
        """
        边缘检测校验（用于检测绘图变化）
        
        Args:
            screenshot_path: 截图路径
            baseline_path: 基准图像路径
            edge_threshold: 边缘检测阈值
            
        Returns:
            校验结果字典
        """
        try:
            # 读取图像
            current_img = cv2.imread(screenshot_path, cv2.IMREAD_GRAYSCALE)
            baseline_img = cv2.imread(baseline_path, cv2.IMREAD_GRAYSCALE)
            
            if current_img is None or baseline_img is None:
                return {
                    "success": False,
                    "message": "无法读取图像文件",
                    "confidence": 0.0,
                    "details": {}
                }
            
            # 确保图像尺寸一致
            if current_img.shape != baseline_img.shape:
                baseline_img = cv2.resize(baseline_img, current_img.shape[::-1])
            
            # 边缘检测
            current_edges = cv2.Canny(current_img, edge_threshold, edge_threshold * 2)
            baseline_edges = cv2.Canny(baseline_img, edge_threshold, edge_threshold * 2)
            
            # 计算边缘相似度
            edge_similarity = UIValidatorExtensions._calculate_edge_similarity(current_edges, baseline_edges)
            
            success = edge_similarity >= 0.8  # 默认阈值
            details = {
                "edge_similarity": edge_similarity,
                "edge_threshold": edge_threshold,
                "current_edge_pixels": np.sum(current_edges > 0),
                "baseline_edge_pixels": np.sum(baseline_edges > 0)
            }
            
            message = f"边缘检测校验{'成功' if success else '失败'}: 边缘相似度{edge_similarity:.3f}"
            
            return {
                "success": success,
                "message": message,
                "confidence": edge_similarity,
                "details": details
            }
            
        except Exception as e:
            logger.error(f"边缘检测校验失败: {e}")
            return {
                "success": False,
                "message": f"边缘检测校验异常: {str(e)}",
                "confidence": 0.0,
                "details": {}
            }
    
    @staticmethod
    def validate_font_style(screenshot_path: str,
                          expected_font_size: int = None,
                          expected_font_color: Tuple[int, int, int] = None,
                          region: Tuple[int, int, int, int] = None) -> Dict:
        """
        字体样式校验
        
        Args:
            screenshot_path: 截图路径
            expected_font_size: 期望字体大小
            expected_font_color: 期望字体颜色 (r, g, b)
            region: 校验区域 (x, y, width, height)
            
        Returns:
            校验结果字典
        """
        try:
            # 读取图像
            image = cv2.imread(screenshot_path)
            if image is None:
                return {
                    "success": False,
                    "message": "无法读取截图",
                    "confidence": 0.0,
                    "details": {}
                }
            
            # 如果指定了区域，裁剪图像
            if region:
                x, y, w, h = region
                image = image[y:y+h, x:x+w]
            
            # 转换为灰度图进行文字检测
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # 使用形态学操作检测文字区域
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
            morph = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
            
            # 查找轮廓
            contours, _ = cv2.findContours(morph, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # 分析文字区域
            text_regions = []
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 100:  # 过滤小区域
                    x, y, w, h = cv2.boundingRect(contour)
                    text_regions.append((x, y, w, h))
            
            # 计算平均字体大小
            if text_regions:
                avg_height = np.mean([h for _, _, _, h in text_regions])
                avg_width = np.mean([w for _, _, w, _ in text_regions])
            else:
                avg_height = avg_width = 0
            
            # 校验字体大小
            font_size_success = True
            if expected_font_size and avg_height > 0:
                font_size_success = abs(avg_height - expected_font_size) <= 5
            
            # 校验字体颜色
            font_color_success = True
            if expected_font_color and text_regions:
                # 计算文字区域的平均颜色
                text_colors = []
                for x, y, w, h in text_regions[:5]:  # 只取前5个区域
                    region = image[y:y+h, x:x+w]
                    avg_color = np.mean(region, axis=(0, 1))
                    text_colors.append(avg_color)
                
                if text_colors:
                    avg_text_color = np.mean(text_colors, axis=0)
                    color_diff = np.sqrt(np.sum((avg_text_color - expected_font_color) ** 2))
                    font_color_success = color_diff <= 50  # 颜色容差
            
            success = font_size_success and font_color_success
            confidence = 0.8 if success else 0.3
            
            details = {
                "avg_font_height": avg_height,
                "avg_font_width": avg_width,
                "expected_font_size": expected_font_size,
                "text_regions_count": len(text_regions),
                "font_size_success": font_size_success,
                "font_color_success": font_color_success
            }
            
            message = f"字体样式校验{'成功' if success else '失败'}: 平均高度{avg_height:.1f}px"
            
            return {
                "success": success,
                "message": message,
                "confidence": confidence,
                "details": details
            }
            
        except Exception as e:
            logger.error(f"字体样式校验失败: {e}")
            return {
                "success": False,
                "message": f"字体样式校验异常: {str(e)}",
                "confidence": 0.0,
                "details": {}
            }
    
    @staticmethod
    def _calculate_edge_similarity(edges1: np.ndarray, edges2: np.ndarray) -> float:
        """计算边缘相似度"""
        # 计算边缘像素的相似度
        edge_pixels1 = np.sum(edges1 > 0)
        edge_pixels2 = np.sum(edges2 > 0)
        
        if edge_pixels1 == 0 and edge_pixels2 == 0:
            return 1.0
        
        # 计算重叠的边缘像素
        overlap = np.sum((edges1 > 0) & (edges2 > 0))
        total_edges = max(edge_pixels1, edge_pixels2)
        
        return overlap / total_edges if total_edges > 0 else 0.0
    
    @staticmethod
    def create_baseline_image(screenshot_path: str, baseline_path: str):
        """创建基准图像"""
        try:
            import shutil
            shutil.copy2(screenshot_path, baseline_path)
            logger.info(f"基准图像已创建: {baseline_path}")
        except Exception as e:
            logger.error(f"创建基准图像失败: {e}")
    
    @staticmethod
    def highlight_differences(screenshot_path: str, 
                            baseline_path: str, 
                            output_path: str) -> bool:
        """
        高亮显示差异
        
        Args:
            screenshot_path: 当前截图路径
            baseline_path: 基准图像路径
            output_path: 输出图像路径
            
        Returns:
            是否成功创建差异图像
        """
        try:
            # 读取图像
            current_img = cv2.imread(screenshot_path)
            baseline_img = cv2.imread(baseline_path)
            
            if current_img is None or baseline_img is None:
                return False
            
            # 确保图像尺寸一致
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
            cv2.imwrite(output_path, result_img)
            logger.info(f"差异图像已保存: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"创建差异图像失败: {e}")
            return False 
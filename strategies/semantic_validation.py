#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语义化校验模块
用于评估截图内容的文字和绘图含义是否保持一致
"""

import logging
from typing import Dict, Optional, Tuple
from ui_validator import UIValidator, ValidationStrategy

# 配置日志
logger = logging.getLogger(__name__)

class SemanticValidator:
    """语义化校验器类"""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        初始化语义化校验器
        
        Args:
            config: 自定义配置字典
        """
        self.validator = UIValidator()
        self.config = config or self._get_default_config()
        
    def _get_default_config(self) -> Dict:
        """获取默认配置"""
        return {
            "text_config": {
                "ocr": {
                    "lang": "chi_sim+eng",
                    "confidence_threshold": 75,       # 提高文字识别精度
                    "preprocessing": True,
                    "ignore_case": True,              # 忽略大小写
                    "ignore_spaces": True             # 忽略空格差异
                }
            },
            "drawing_config": {
                "edge_detection": {
                    "threshold": 80,                  # 降低边缘检测阈值，提高敏感度
                    "similarity_threshold": 0.85      # 提高绘图相似度要求
                },
                "feature_matching": {
                    "similarity_threshold": 0.7,      # 提高特征匹配要求
                    "max_features": 2000              # 增加特征点数量
                },
                "color_analysis": {
                    "tolerance": 20,                  # 降低颜色容差
                    "dominant_colors_count": 8        # 增加颜色分析精度
                }
            },
            "overall_config": {
                "layout_analysis": {
                    "similarity_threshold": 0.75      # 布局相似度阈值
                },
                "perceptual_hash": {
                    "similarity_threshold": 0.85      # 感知哈希阈值
                }
            },
            "weights": {
                "text": 0.4,      # 文字权重
                "drawing": 0.4,   # 绘图权重
                "overall": 0.2    # 整体权重
            },
            "thresholds": {
                "semantic_consistent": 0.8,  # 语义一致性阈值
                "text_min_confidence": 0.6,  # 文字最小置信度
                "drawing_min_confidence": 0.6,  # 绘图最小置信度
                "overall_min_confidence": 0.7   # 整体最小置信度
            }
        }
    
    def get_semantic_validation_results(self, current: str, baseline: str) -> Dict:
        """
        获取语义化校验结果
        
        Args:
            current: 当前截图路径
            baseline: 基准截图路径
            
        Returns:
            包含各维度校验结果的字典
        """
        try:
            logger.info(f"开始语义化校验: {current} vs {baseline}")
            
            # 第一阶段：文字内容校验
            logger.debug("执行文字内容校验...")
            text_results = self.validator.validate_screenshot(
                current_screenshot=current,
                baseline_screenshot=baseline,
                strategies=[ValidationStrategy.OCR_TEXT],
                custom_config=self.config["text_config"]
            )
            
            # 第二阶段：绘图内容校验
            logger.debug("执行绘图内容校验...")
            drawing_results = self.validator.validate_screenshot(
                current_screenshot=current,
                baseline_screenshot=baseline,
                strategies=[
                    ValidationStrategy.EDGE_DETECTION,
                    ValidationStrategy.FEATURE_MATCHING,
                    ValidationStrategy.COLOR_ANALYSIS
                ],
                custom_config=self.config["drawing_config"]
            )
            
            # 第三阶段：整体语义校验
            logger.debug("执行整体语义校验...")
            overall_results = self.validator.validate_screenshot(
                current_screenshot=current,
                baseline_screenshot=baseline,
                strategies=[
                    ValidationStrategy.LAYOUT_ANALYSIS,
                    ValidationStrategy.PERCEPTUAL_HASH
                ],
                custom_config=self.config["overall_config"]
            )
            
            # 综合评估结果
            results = {
                "text_semantic": text_results.get("overall_success", False),
                "drawing_semantic": drawing_results.get("overall_success", False),
                "overall_semantic": overall_results.get("overall_success", False),
                "text_confidence": text_results.get("summary", {}).get("overall_confidence", 0.0),
                "drawing_confidence": drawing_results.get("summary", {}).get("overall_confidence", 0.0),
                "overall_confidence": overall_results.get("summary", {}).get("overall_confidence", 0.0),
                "text_details": text_results,
                "drawing_details": drawing_results,
                "overall_details": overall_results
            }
            
            logger.info(f"语义化校验完成: 文字={results['text_confidence']:.3f}, "
                       f"绘图={results['drawing_confidence']:.3f}, "
                       f"整体={results['overall_confidence']:.3f}")
            
            return results
            
        except Exception as e:
            logger.error(f"语义化校验失败: {e}")
            return {
                "text_semantic": False,
                "drawing_semantic": False,
                "overall_semantic": False,
                "text_confidence": 0.0,
                "drawing_confidence": 0.0,
                "overall_confidence": 0.0,
                "error": str(e)
            }

    def evaluate_semantic_consistency(self, current: str, baseline: str) -> Dict:
        """
        评估语义一致性
        
        Args:
            current: 当前截图路径
            baseline: 基准截图路径
            
        Returns:
            语义一致性评估结果
        """
        try:
            # 获取各维度的校验结果
            results = self.get_semantic_validation_results(current, baseline)
            
            if "error" in results:
                return {
                    "semantic_consistent": False,
                    "weighted_score": 0.0,
                    "text_score": 0.0,
                    "drawing_score": 0.0,
                    "overall_score": 0.0,
                    "error": results["error"],
                    "details": results
                }
            
            # 获取权重配置
            weights = self.config["weights"]
            thresholds = self.config["thresholds"]
            
            # 计算加权得分
            weighted_score = (
                results["text_confidence"] * weights["text"] +
                results["drawing_confidence"] * weights["drawing"] +
                results["overall_confidence"] * weights["overall"]
            )
            
            # 检查各维度最低要求
            text_ok = results["text_confidence"] >= thresholds["text_min_confidence"]
            drawing_ok = results["drawing_confidence"] >= thresholds["drawing_min_confidence"]
            overall_ok = results["overall_confidence"] >= thresholds["overall_min_confidence"]
            
            # 判断语义是否一致
            semantic_consistent = (
                results["text_semantic"] and 
                results["drawing_semantic"] and 
                results["overall_semantic"] and
                weighted_score >= thresholds["semantic_consistent"] and
                text_ok and drawing_ok and overall_ok
            )
            
            evaluation_result = {
                "semantic_consistent": semantic_consistent,
                "weighted_score": weighted_score,
                "text_score": results["text_confidence"],
                "drawing_score": results["drawing_confidence"],
                "overall_score": results["overall_confidence"],
                "text_ok": text_ok,
                "drawing_ok": drawing_ok,
                "overall_ok": overall_ok,
                "details": results
            }
            
            logger.info(f"语义一致性评估完成: {semantic_consistent}, 加权得分: {weighted_score:.3f}")
            
            return evaluation_result
            
        except Exception as e:
            logger.error(f"语义一致性评估失败: {e}")
            return {
                "semantic_consistent": False,
                "weighted_score": 0.0,
                "text_score": 0.0,
                "drawing_score": 0.0,
                "overall_score": 0.0,
                "error": str(e),
                "details": {}
            }
    
    def generate_semantic_diff(self, current: str, baseline: str, output: str) -> bool:
        """
        生成语义差异图像
        
        Args:
            current: 当前截图路径
            baseline: 基准截图路径
            output: 输出差异图像路径
            
        Returns:
            是否成功生成差异图像
        """
        try:
            success = self.validator.generate_diff_image(current, baseline, output)
            if success:
                logger.info(f"语义差异图像已生成: {output}")
            else:
                logger.warning(f"语义差异图像生成失败: {output}")
            return success
        except Exception as e:
            logger.error(f"生成语义差异图像失败: {e}")
            return False
    
    def get_validation_summary(self, evaluation: Dict) -> str:
        """
        获取校验结果摘要
        
        Args:
            evaluation: 评估结果字典
            
        Returns:
            格式化的摘要字符串
        """
        if "error" in evaluation:
            return f"❌ 校验失败: {evaluation['error']}"
        
        status = "✅ 语义一致" if evaluation["semantic_consistent"] else "❌ 语义不一致"
        
        summary = f"""
{status}
综合得分: {evaluation['weighted_score']:.3f}
文字得分: {evaluation['text_score']:.3f} {'✅' if evaluation.get('text_ok', True) else '❌'}
绘图得分: {evaluation['drawing_score']:.3f} {'✅' if evaluation.get('drawing_ok', True) else '❌'}
整体得分: {evaluation['overall_score']:.3f} {'✅' if evaluation.get('overall_ok', True) else '❌'}
        """.strip()
        
        return summary

# 兼容性函数，保持向后兼容
def get_semantic_validation_results(current: str, baseline: str) -> Dict:
    """兼容性函数：获取语义化校验结果"""
    validator = SemanticValidator()
    return validator.get_semantic_validation_results(current, baseline)

def evaluate_semantic_consistency(current: str, baseline: str) -> Dict:
    """兼容性函数：评估语义一致性"""
    validator = SemanticValidator()
    return validator.evaluate_semantic_consistency(current, baseline)

if __name__ == '__main__':
    # 配置日志
    logging.basicConfig(level=logging.INFO)
    
    # 创建语义化校验器
    semantic_validator = SemanticValidator()
    
    # 评估截图语义一致性
    evaluation = semantic_validator.evaluate_semantic_consistency(
        current="current.png",
        baseline="baseline.png"
    )

    # 输出结果
    print(semantic_validator.get_validation_summary(evaluation))

    if not evaluation['semantic_consistent']:
        # 生成差异图像用于分析
        semantic_validator.generate_semantic_diff(
            current="current.png",
            baseline="baseline.png",
            output="semantic_diff.png"
        )
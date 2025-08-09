#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语义化校验模块使用示例
演示如何使用语义化校验功能评估截图内容的一致性
"""

import os
import logging
from semantic_validation import SemanticValidator

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def example_basic_usage():
    """基础使用示例"""
    print("=== 基础使用示例 ===")
    
    # 创建语义化校验器
    validator = SemanticValidator()
    
    # 评估语义一致性
    evaluation = validator.evaluate_semantic_consistency(
        current="screenshots/current.png",
        baseline="screenshots/baseline.png"
    )
    
    # 输出结果摘要
    print(validator.get_validation_summary(evaluation))
    
    return evaluation

def example_custom_config():
    """自定义配置示例"""
    print("\n=== 自定义配置示例 ===")
    
    # 自定义配置 - 文字为主的内容
    text_focused_config = {
        "text_config": {
            "ocr": {
                "confidence_threshold": 80,  # 提高文字识别精度
                "lang": "chi_sim+eng",
                "preprocessing": True
            }
        },
        "weights": {
            "text": 0.6,      # 增加文字权重
            "drawing": 0.2,   # 减少绘图权重
            "overall": 0.2    # 保持整体权重
        },
        "thresholds": {
            "semantic_consistent": 0.85,  # 提高一致性要求
            "text_min_confidence": 0.7    # 提高文字最低要求
        }
    }
    
    # 使用自定义配置
    validator = SemanticValidator(text_focused_config)
    evaluation = validator.evaluate_semantic_consistency(
        current="screenshots/current.png",
        baseline="screenshots/baseline.png"
    )
    
    print("文字为主配置结果:")
    print(validator.get_validation_summary(evaluation))
    
    return evaluation

def example_drawing_focused():
    """绘图为主配置示例"""
    print("\n=== 绘图为主配置示例 ===")
    
    # 自定义配置 - 绘图为主的内容
    drawing_focused_config = {
        "drawing_config": {
            "edge_detection": {
                "threshold": 60,              # 降低边缘检测阈值
                "similarity_threshold": 0.9   # 提高相似度要求
            },
            "feature_matching": {
                "similarity_threshold": 0.8,  # 提高特征匹配要求
                "max_features": 3000          # 增加特征点数量
            },
            "color_analysis": {
                "tolerance": 15,              # 降低颜色容差
                "dominant_colors_count": 10   # 增加颜色分析精度
            }
        },
        "weights": {
            "text": 0.2,      # 减少文字权重
            "drawing": 0.6,   # 增加绘图权重
            "overall": 0.2    # 保持整体权重
        }
    }
    
    # 使用自定义配置
    validator = SemanticValidator(drawing_focused_config)
    evaluation = validator.evaluate_semantic_consistency(
        current="screenshots/current.png",
        baseline="screenshots/baseline.png"
    )
    
    print("绘图为主配置结果:")
    print(validator.get_validation_summary(evaluation))
    
    return evaluation

def example_error_handling():
    """错误处理示例"""
    print("\n=== 错误处理示例 ===")
    
    validator = SemanticValidator()
    
    # 测试不存在的文件
    evaluation = validator.evaluate_semantic_consistency(
        current="nonexistent.png",
        baseline="also_nonexistent.png"
    )
    
    print("错误处理结果:")
    print(validator.get_validation_summary(evaluation))
    
    # 检查错误
    if "error" in evaluation:
        print(f"检测到错误: {evaluation['error']}")
    
    return evaluation

def example_detailed_analysis():
    """详细分析示例"""
    print("\n=== 详细分析示例 ===")
    
    validator = SemanticValidator()
    evaluation = validator.evaluate_semantic_consistency(
        current="screenshots/current.png",
        baseline="screenshots/baseline.png"
    )
    
    # 详细分析结果
    print("详细分析结果:")
    print(f"语义一致性: {evaluation['semantic_consistent']}")
    print(f"加权得分: {evaluation['weighted_score']:.3f}")
    print(f"文字得分: {evaluation['text_score']:.3f} ({'通过' if evaluation['text_ok'] else '未通过'})")
    print(f"绘图得分: {evaluation['drawing_score']:.3f} ({'通过' if evaluation['drawing_ok'] else '未通过'})")
    print(f"整体得分: {evaluation['overall_score']:.3f} ({'通过' if evaluation['overall_ok'] else '未通过'})")
    
    # 查看详细信息
    details = evaluation['details']
    print(f"\n文字校验详情:")
    print(f"  语义通过: {details['text_semantic']}")
    print(f"  置信度: {details['text_confidence']:.3f}")
    
    print(f"\n绘图校验详情:")
    print(f"  语义通过: {details['drawing_semantic']}")
    print(f"  置信度: {details['drawing_confidence']:.3f}")
    
    print(f"\n整体校验详情:")
    print(f"  语义通过: {details['overall_semantic']}")
    print(f"  置信度: {details['overall_confidence']:.3f}")
    
    return evaluation

def example_diff_generation():
    """差异图像生成示例"""
    print("\n=== 差异图像生成示例 ===")
    
    validator = SemanticValidator()
    evaluation = validator.evaluate_semantic_consistency(
        current="screenshots/current.png",
        baseline="screenshots/baseline.png"
    )
    
    # 如果语义不一致，生成差异图像
    if not evaluation['semantic_consistent']:
        print("检测到语义不一致，生成差异图像...")
        success = validator.generate_semantic_diff(
            current="screenshots/current.png",
            baseline="screenshots/baseline.png",
            output="screenshots/semantic_diff.png"
        )
        
        if success:
            print("✅ 差异图像已生成: screenshots/semantic_diff.png")
        else:
            print("❌ 差异图像生成失败")
    else:
        print("语义一致，无需生成差异图像")
    
    return evaluation

def example_batch_validation():
    """批量校验示例"""
    print("\n=== 批量校验示例 ===")
    
    validator = SemanticValidator()
    
    # 模拟批量校验
    test_cases = [
        ("screenshots/test1_current.png", "screenshots/test1_baseline.png"),
        ("screenshots/test2_current.png", "screenshots/test2_baseline.png"),
        ("screenshots/test3_current.png", "screenshots/test3_baseline.png"),
    ]
    
    results = []
    for i, (current, baseline) in enumerate(test_cases, 1):
        print(f"\n校验测试用例 {i}:")
        
        # 检查文件是否存在
        if not (os.path.exists(current) and os.path.exists(baseline)):
            print(f"  跳过: 文件不存在")
            continue
        
        evaluation = validator.evaluate_semantic_consistency(current, baseline)
        results.append({
            "case": i,
            "current": current,
            "baseline": baseline,
            "consistent": evaluation['semantic_consistent'],
            "score": evaluation['weighted_score']
        })
        
        print(f"  结果: {'✅ 一致' if evaluation['semantic_consistent'] else '❌ 不一致'}")
        print(f"  得分: {evaluation['weighted_score']:.3f}")
    
    # 统计结果
    if results:
        consistent_count = sum(1 for r in results if r['consistent'])
        avg_score = sum(r['score'] for r in results) / len(results)
        
        print(f"\n批量校验统计:")
        print(f"  总用例数: {len(results)}")
        print(f"  一致用例数: {consistent_count}")
        print(f"  不一致用例数: {len(results) - consistent_count}")
        print(f"  平均得分: {avg_score:.3f}")
    
    return results

def example_performance_test():
    """性能测试示例"""
    print("\n=== 性能测试示例 ===")
    
    import time
    
    validator = SemanticValidator()
    
    # 测试执行时间
    start_time = time.time()
    
    evaluation = validator.evaluate_semantic_consistency(
        current="screenshots/current.png",
        baseline="screenshots/baseline.png"
    )
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    print(f"校验执行时间: {execution_time:.3f}秒")
    print(f"校验结果: {'✅ 一致' if evaluation['semantic_consistent'] else '❌ 不一致'}")
    
    return evaluation, execution_time

def create_sample_screenshots():
    """创建示例截图"""
    import cv2
    import numpy as np
    
    os.makedirs("screenshots", exist_ok=True)
    
    # 创建基准图像
    if not os.path.exists("screenshots/baseline.png"):
        img = np.ones((400, 600, 3), dtype=np.uint8) * 255
        
        # 添加文字
        cv2.putText(img, "Sample Document", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(img, "This is a test document with text and graphics.", (50, 100), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
        
        # 添加图形
        cv2.rectangle(img, (50, 150), (200, 250), (100, 150, 200), -1)
        cv2.circle(img, (400, 200), 50, (200, 100, 150), -1)
        
        cv2.imwrite("screenshots/baseline.png", img)
        print("基准图像已创建: screenshots/baseline.png")
    
    # 创建当前图像（稍微不同）
    if not os.path.exists("screenshots/current.png"):
        img = cv2.imread("screenshots/baseline.png")
        
        # 修改一些内容
        cv2.putText(img, "Modified Document", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.rectangle(img, (50, 150), (200, 250), (120, 170, 220), -1)
        
        cv2.imwrite("screenshots/current.png", img)
        print("当前图像已创建: screenshots/current.png")

def main():
    """主函数"""
    print("语义化校验模块使用示例")
    print("=" * 60)
    
    # 创建示例截图
    create_sample_screenshots()
    
    # 运行各种示例
    example_basic_usage()
    example_custom_config()
    example_drawing_focused()
    example_error_handling()
    example_detailed_analysis()
    example_diff_generation()
    example_batch_validation()
    example_performance_test()
    
    print("\n" + "=" * 60)
    print("所有示例执行完成！")

if __name__ == "__main__":
    main() 
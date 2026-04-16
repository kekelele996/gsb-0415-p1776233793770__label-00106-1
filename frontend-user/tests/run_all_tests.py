"""
运行所有测试的主脚本
"""
import unittest
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def run_all_tests():
    """运行所有测试"""
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加所有测试模块
    test_modules = [
        'test_elements',        # 单元测试：元素类
        'test_level_manager',   # 单元测试：关卡管理
        'test_game_engine',     # 集成测试：游戏引擎核心逻辑
        'test_integration',     # 集成测试：模块间交互
        'test_performance',     # 性能测试
        'test_ux',              # 用户体验测试
    ]
    
    for module in test_modules:
        try:
            tests = loader.loadTestsFromName(module)
            suite.addTests(tests)
            print(f"✓ 已加载测试模块: {module}")
        except Exception as e:
            print(f"✗ 加载测试模块失败 {module}: {e}")
    
    # 运行测试
    print("\n" + "="*70)
    print("开始运行测试...")
    print("="*70 + "\n")
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出测试结果摘要
    print("\n" + "="*70)
    print("测试结果摘要")
    print("="*70)
    print(f"运行测试数: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    print(f"跳过: {len(result.skipped)}")
    print("="*70)
    
    # 返回测试是否全部通过
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)

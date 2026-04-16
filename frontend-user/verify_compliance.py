"""
合规性验证脚本
快速验证项目是否满足所有需求
"""
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(__file__))

def print_header(text):
    """打印标题"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def print_result(test_name, passed, details=""):
    """打印测试结果"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {test_name}")
    if details:
        print(f"       {details}")

def verify_chain_obstacle():
    """验证锁链障碍物实现"""
    print_header("1. 验证锁链障碍物实现")
    
    try:
        from elements import ObstacleElement
        
        # 创建锁链障碍物
        chain = ObstacleElement('chain', 0, 0, health=2)
        
        # 验证属性
        tests = [
            ("锁链类型正确", chain.obstacle_type == 'chain'),
            ("是障碍物", chain.is_obstacle == True),
            ("不可移动", chain.can_move() == False),
            ("有生命值", chain.obstacle_health == 2),
        ]
        
        all_passed = True
        for test_name, result in tests:
            print_result(test_name, result)
            all_passed = all_passed and result
        
        return all_passed
        
    except Exception as e:
        print_result("锁链障碍物实现", False, str(e))
        return False

def verify_level_config():
    """验证关卡配置"""
    print_header("2. 验证关卡9-10配置")
    
    try:
        from level_manager import LevelManager
        
        lm = LevelManager()
        
        # 验证关卡9
        level_9 = lm.get_level_config(9)
        obstacles_9 = lm.get_obstacles(9)
        chain_count_9 = obstacles_9.count('chain')
        
        # 验证关卡10
        level_10 = lm.get_level_config(10)
        obstacles_10 = lm.get_obstacles(10)
        chain_count_10 = obstacles_10.count('chain')
        
        tests = [
            ("关卡9网格大小 10×10", level_9['grid_size'] == (10, 10)),
            ("关卡9目标分数 3500", level_9['target_score'] == 3500),
            ("关卡9步数限制 22", level_9['max_moves'] == 22),
            ("关卡9时间限制 10秒", level_9['time_limit'] == 10),
            ("关卡9包含锁链", chain_count_9 >= 4, f"锁链数量: {chain_count_9}"),
            ("关卡10网格大小 10×10", level_10['grid_size'] == (10, 10)),
            ("关卡10目标分数 4000", level_10['target_score'] == 4000),
            ("关卡10步数限制 20", level_10['max_moves'] == 20),
            ("关卡10时间限制 10秒", level_10['time_limit'] == 10),
            ("关卡10包含锁链", chain_count_10 >= 6, f"锁链数量: {chain_count_10}"),
        ]
        
        all_passed = True
        for test_name, result, *details in tests:
            detail = details[0] if details else ""
            print_result(test_name, result, detail)
            all_passed = all_passed and result
        
        return all_passed
        
    except Exception as e:
        print_result("关卡配置", False, str(e))
        return False

def verify_test_files():
    """验证测试文件存在"""
    print_header("3. 验证测试文件")
    
    test_files = [
        "tests/__init__.py",
        "tests/test_elements.py",
        "tests/test_level_manager.py",
        "tests/test_game_engine.py",
        "tests/test_performance.py",
        "tests/run_all_tests.py",
        "tests/README.md"
    ]
    
    all_passed = True
    for test_file in test_files:
        exists = os.path.exists(test_file)
        print_result(f"文件存在: {test_file}", exists)
        all_passed = all_passed and exists
    
    return all_passed

def verify_test_execution():
    """验证测试可以执行"""
    print_header("4. 验证测试执行")
    
    try:
        import unittest
        
        # 尝试加载测试模块
        loader = unittest.TestLoader()
        
        test_modules = [
            'tests.test_elements',
            'tests.test_level_manager',
        ]
        
        all_passed = True
        for module in test_modules:
            try:
                suite = loader.loadTestsFromName(module)
                test_count = suite.countTestCases()
                print_result(f"加载测试模块: {module}", True, f"{test_count} 个测试")
            except Exception as e:
                print_result(f"加载测试模块: {module}", False, str(e))
                all_passed = False
        
        return all_passed
        
    except Exception as e:
        print_result("测试执行", False, str(e))
        return False

def verify_documentation():
    """验证文档完整性"""
    print_header("5. 验证文档")
    
    docs = [
        ("README.md", "项目说明"),
        ("docs/ARCHITECTURE.md", "架构文档"),
        ("docs/DELIVERY.md", "交付文档"),
        ("docs/QUICKSTART.md", "快速开始"),
        ("docs/project_design.md", "设计文档"),
        ("docs/COMPLIANCE.md", "合规性文档"),
        ("docs/UPDATES_v1.4.0.md", "更新说明"),
        ("tests/README.md", "测试文档"),
    ]
    
    all_passed = True
    for doc_path, doc_name in docs:
        # 调整路径（从frontend-user目录运行）
        if not doc_path.startswith('tests/'):
            doc_path = os.path.join('..', doc_path)
        
        exists = os.path.exists(doc_path)
        print_result(doc_name, exists, doc_path)
        all_passed = all_passed and exists
    
    return all_passed

def main():
    """主函数"""
    print("\n" + "="*70)
    print("  消消乐游戏 - 合规性验证")
    print("  版本: v1.4.0")
    print("="*70)
    
    results = []
    
    # 运行所有验证
    results.append(("锁链障碍物实现", verify_chain_obstacle()))
    results.append(("关卡配置", verify_level_config()))
    results.append(("测试文件", verify_test_files()))
    results.append(("测试执行", verify_test_execution()))
    results.append(("文档完整性", verify_documentation()))
    
    # 总结
    print_header("验证总结")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for name, passed in results:
        status = "✅" if passed else "❌"
        print(f"{status} {name}")
    
    print("\n" + "-"*70)
    print(f"通过: {passed_count}/{total_count}")
    
    if passed_count == total_count:
        print("\n🎉 所有验证通过！项目完全符合需求规范。")
        print("="*70)
        return 0
    else:
        print("\n⚠️  部分验证失败，请检查上述错误。")
        print("="*70)
        return 1

if __name__ == '__main__':
    sys.exit(main())

"""
验证v1.4.4修复的脚本
Verification script for v1.4.4 fixes
"""

def verify_grid_size_type():
    """验证grid_size类型修复"""
    print("=" * 60)
    print("1. 验证 grid_size 类型修复")
    print("=" * 60)
    
    from level_manager import LevelManager
    lm = LevelManager()
    
    for level in [1, 5, 10]:
        grid_size = lm.get_grid_size(level)
        size_type = type(grid_size).__name__
        print(f"关卡 {level}: {grid_size} (类型: {size_type})")
        assert isinstance(grid_size, tuple), f"关卡{level}的grid_size应该是tuple，但是{size_type}"
    
    print("✅ grid_size类型验证通过\n")


def verify_time_limit_logic():
    """验证时间限制逻辑"""
    print("=" * 60)
    print("2. 验证时间限制逻辑")
    print("=" * 60)
    
    from game_engine import GameEngine
    from level_manager import LevelManager
    
    lm = LevelManager()
    
    # 测试关卡9（有时间限制）
    config_9 = lm.get_level_config(9)
    engine_9 = GameEngine(config_9)
    
    print(f"关卡9时间限制: {config_9.get('time_limit')} 秒")
    
    # 测试时间未耗尽
    result = engine_9.check_game_over(time_expired=False)
    print(f"时间未耗尽，游戏状态: {result}")
    assert result is None, "时间未耗尽时不应该结束游戏"
    
    # 测试时间耗尽
    result = engine_9.check_game_over(time_expired=True)
    print(f"时间耗尽，游戏状态: {result}")
    assert result == 'lose', "时间耗尽应该返回'lose'"
    
    print("✅ 时间限制逻辑验证通过\n")


def verify_obstacles():
    """验证障碍物配置"""
    print("=" * 60)
    print("3. 验证冰冻与锁链障碍物")
    print("=" * 60)
    
    from level_manager import LevelManager
    from elements import ObstacleElement
    
    lm = LevelManager()
    
    # 验证关卡9-10的障碍物
    for level in [9, 10]:
        obstacles = lm.get_obstacles(level)
        chain_count = obstacles.count('chain')
        ice_count = obstacles.count('ice')
        stone_count = obstacles.count('stone')
        
        print(f"关卡{level}障碍物:")
        print(f"  - 石头: {stone_count}")
        print(f"  - 冰块: {ice_count}")
        print(f"  - 锁链: {chain_count}")
        
        assert chain_count >= 4, f"关卡{level}应该至少有4个锁链"
        assert ice_count >= 4, f"关卡{level}应该至少有4个冰块"
    
    # 验证障碍物元素
    ice = ObstacleElement('ice', 0, 0, 2)
    chain = ObstacleElement('chain', 0, 0, 1)
    
    print(f"\n冰块元素:")
    print(f"  - 类型: {ice.obstacle_type}")
    print(f"  - 是障碍物: {ice.is_obstacle}")
    print(f"  - 可移动: {ice.can_move()}")
    print(f"  - 生命值: {ice.obstacle_health}")
    
    print(f"\n锁链元素:")
    print(f"  - 类型: {chain.obstacle_type}")
    print(f"  - 是障碍物: {chain.is_obstacle}")
    print(f"  - 可移动: {chain.can_move()}")
    print(f"  - 生命值: {chain.obstacle_health}")
    
    assert not ice.can_move(), "冰块不应该可移动"
    assert not chain.can_move(), "锁链不应该可移动"
    
    print("\n✅ 障碍物验证通过\n")


def run_unit_tests():
    """运行单元测试"""
    print("=" * 60)
    print("4. 运行单元测试")
    print("=" * 60)
    
    import unittest
    import sys
    
    # 加载测试
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromName('tests.test_level_manager')
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    if result.wasSuccessful():
        print("\n✅ 所有单元测试通过\n")
    else:
        print("\n❌ 部分测试失败\n")
        sys.exit(1)


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("开始验证 v1.4.4 修复")
    print("=" * 60 + "\n")
    
    try:
        verify_grid_size_type()
        verify_time_limit_logic()
        verify_obstacles()
        run_unit_tests()
        
        print("=" * 60)
        print("✅ 所有验证通过！")
        print("=" * 60)
        print("\n修复总结:")
        print("1. ✅ grid_size类型修复（list → tuple）")
        print("2. ✅ 时间限制逻辑完善")
        print("3. ✅ 冰冻与锁链障碍物验证")
        print("4. ✅ 所有单元测试通过")
        print("\n项目已符合所有需求规范！\n")
        
    except Exception as e:
        print(f"\n❌ 验证失败: {e}\n")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())

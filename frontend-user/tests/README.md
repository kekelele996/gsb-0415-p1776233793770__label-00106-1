# 测试文档

## 测试概述

本项目包含完整的测试套件，涵盖单元测试、集成测试、关卡测试和性能测试。

## 测试结构

```
tests/
├── __init__.py              # 测试模块初始化
├── test_elements.py         # 元素类单元测试
├── test_level_manager.py    # 关卡管理器测试
├── test_game_engine.py      # 游戏引擎集成测试
├── test_performance.py      # 性能测试
├── run_all_tests.py         # 运行所有测试的主脚本
└── README.md                # 本文档
```

## 运行测试

### 运行所有测试

```bash
cd frontend-user
python tests/run_all_tests.py
```

### 运行单个测试模块

```bash
# 测试元素类
python -m unittest tests.test_elements

# 测试关卡管理器
python -m unittest tests.test_level_manager

# 测试游戏引擎
python -m unittest tests.test_game_engine

# 测试性能
python -m unittest tests.test_performance
```

### 运行特定测试类

```bash
python -m unittest tests.test_elements.TestBasicElement
```

### 运行特定测试方法

```bash
python -m unittest tests.test_elements.TestBasicElement.test_basic_element_creation
```

## 测试覆盖

### 1. 单元测试 (test_elements.py)

测试所有游戏元素类的功能：

- **BasicElement**: 基础元素创建、移动性
- **BombElement**: 炸弹创建、爆炸范围（3x3）
- **RainbowElement**: 彩虹元素创建
- **RowClearElement**: 横向消除器创建
- **ColumnClearElement**: 纵向消除器创建
- **ObstacleElement**: 
  - 石头障碍物
  - 冰块障碍物
  - **锁链障碍物** (新增)
  - 障碍物受伤机制

### 2. 关卡测试 (test_level_manager.py)

测试关卡配置和管理：

- 关卡加载和配置获取
- 网格大小递增验证
- 难度递增验证（颜色、分数、障碍物）
- **关卡9-10锁链障碍物验证** (新增)
- 特殊元素递增验证
- 时间限制验证（关卡9-10）
- 总关卡数验证

### 3. 集成测试 (test_game_engine.py)

测试游戏核心逻辑：

- 游戏引擎初始化
- 网格初始化和填充
- 相邻位置判断
- 横向/纵向匹配检测
- 障碍物阻止移动
- **锁链障碍物属性验证** (新增)
- 多重匹配检测
- 计分系统和连击倍数

### 4. 性能测试 (test_performance.py)

测试游戏性能指标：

- **网格初始化**: 所有关卡 < 1秒
- **匹配检测**: 100次 < 0.5秒
- **网格遍历**: 100次 < 0.1秒
- **障碍物处理**: 50次 < 0.05秒
- **内存使用**: 峰值 < 50MB
- **连续游戏**: 100步 < 2秒
- **关卡切换**: 50次 < 1秒

## 测试要求验证

根据项目需求文档第8节"测试计划"，本测试套件满足以下要求：

### ✅ 单元测试
- 元素类测试 (test_elements.py)
- 关卡管理器测试 (test_level_manager.py)

### ✅ 集成测试
- 游戏引擎测试 (test_game_engine.py)
- 匹配检测测试
- 计分系统测试

### ✅ 关卡测试
- 所有10个关卡配置验证
- 难度递增验证
- **锁链障碍物验证（关卡9-10）**

### ✅ 性能测试
- 初始化性能
- 匹配检测性能
- 内存使用测试
- 压力测试

## 新增功能测试

### 锁链障碍物 (Chain Obstacle)

锁链是关卡9-10的新障碍物类型，具有以下特性：

1. **限制移动**: 锁链位置的元素无法移动
2. **多层生命值**: 需要多次消除才能破坏
3. **视觉效果**: 金色锁和灰色链条图案

**测试覆盖**:
- `test_elements.py::TestObstacleElement::test_chain_obstacle`
- `test_level_manager.py::TestLevelManager::test_chain_obstacles_in_level_9_10`
- `test_game_engine.py::TestGameEngine::test_chain_obstacle_properties`

## 预期测试结果

运行 `python tests/run_all_tests.py` 应该看到类似输出：

```
✓ 已加载测试模块: test_elements
✓ 已加载测试模块: test_level_manager
✓ 已加载测试模块: test_game_engine
✓ 已加载测试模块: test_performance

======================================================================
开始运行测试...
======================================================================

test_basic_element_can_move (test_elements.TestBasicElement) ... ok
test_basic_element_creation (test_elements.TestBasicElement) ... ok
...
[更多测试输出]
...

======================================================================
测试结果摘要
======================================================================
运行测试数: 35+
成功: 35+
失败: 0
错误: 0
跳过: 0
======================================================================
```

## 持续集成

测试可以集成到CI/CD流程中：

```yaml
# .github/workflows/test.yml 示例
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.8'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python tests/run_all_tests.py
```

## 故障排查

### 导入错误

如果遇到模块导入错误，确保从 `frontend-user` 目录运行测试：

```bash
cd frontend-user
python tests/run_all_tests.py
```

### Pygame 初始化错误

某些测试可能需要 Pygame 环境。如果遇到显示相关错误，可以设置无头模式：

```bash
export SDL_VIDEODRIVER=dummy
python tests/run_all_tests.py
```

### 性能测试失败

性能测试对系统负载敏感。如果测试失败：
1. 关闭其他占用资源的程序
2. 多次运行以获得平均结果
3. 根据硬件调整性能阈值

## 贡献指南

添加新测试时：

1. 遵循现有测试命名规范
2. 每个测试方法应该测试单一功能
3. 使用描述性的测试方法名
4. 添加必要的文档字符串
5. 更新本 README 文档

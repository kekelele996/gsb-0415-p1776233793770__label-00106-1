# Python消消乐游戏 - 项目设计文档

## 1. 系统架构

```mermaid
flowchart TD
    A[main.py 主程序入口] --> B[GameManager 游戏管理器]
    A --> W[UIManager UI管理]
    B --> C[LevelManager 关卡管理]
    B --> D[GameEngine 游戏引擎]
    B --> F[SoundManager 音效管理]
    B --> AM[AnimationManager 动画管理]
    W --> UI1[菜单界面渲染]
    W --> UI2[游戏界面渲染]
    W --> UI3[结算界面渲染]
    
    D --> G[Grid 网格系统]
    D --> H[MatchDetector 匹配检测]
    D --> I[ScoreCalculator 分数计算]
    
    C --> J[LevelConfig 关卡配置]
    
    G --> N[Elements 游戏元素]
    N --> O[BasicElement 基础元素]
    N --> P[BombElement 炸弹]
    N --> Q[RainbowElement 彩虹]
    N --> R[ObstacleElement 障碍物]
```

> **模块分工**：`ui_manager.py` 提供 UIManager（UI 渲染与点击分发），`game_manager.py` 提供 GameManager（状态与流程控制），`main.py` 仅负责入口与主循环。

## 2. 数据模型

```mermaid
erDiagram
    GAME_STATE ||--o{ LEVEL : contains
    GAME_STATE {
        int current_level
        int total_score
        int unlocked_levels
        dict settings
    }
    
    LEVEL ||--o{ GRID : has
    LEVEL {
        int level_number
        int grid_size
        int target_score
        int max_moves
        list obstacles
        list special_elements
    }
    
    GRID ||--o{ ELEMENT : contains
    GRID {
        int rows
        int cols
        array elements
    }
    
    ELEMENT {
        string type
        string color
        bool is_frozen
        int freeze_level
        bool is_obstacle
        int obstacle_health
        tuple chain_partner_pos
        int x
        int y
    }
    
    PLAYER_DATA ||--o{ LEVEL_RECORD : tracks
    PLAYER_DATA {
        int highest_level
        dict level_scores
        dict settings
    }
    
    LEVEL_RECORD {
        int level_number
        int best_score
        int stars
        bool completed
    }
```

## 3. 核心API接口清单

### 3.1 GameEngine 类
| 方法 | 功能 | 参数 | 返回值 |
|------|------|------|--------|
| `initialize_grid()` | 初始化游戏网格 | level_config | None |
| `swap_elements(pos1, pos2)` | 交换两个元素 | (x1,y1), (x2,y2) | bool |
| `find_matches()` | 查找所有匹配项 | None | list[Match] |
| `remove_matches(matches)` | 移除匹配的元素 | list[Match] | int (score) |
| `drop_elements()` | 元素下落填充 | None | bool |
| `generate_new_elements()` | 生成新元素 | None | None |
| `check_special_combos()` | 检查特殊组合 | None | list[Special] |
| `is_valid_move(pos1, pos2)` | 验证移动合法性 | (x1,y1), (x2,y2) | bool |

### 3.2 LevelManager 类
| 方法 | 功能 | 参数 | 返回值 |
|------|------|------|--------|
| `load_levels()` | 加载所有关卡配置 | None | list[LevelConfig] |
| `get_level_config(level)` | 获取指定关卡配置 | int | LevelConfig |
| `unlock_next_level()` | 解锁下一关 | None | bool |
| `get_grid_size(level)` | 获取网格大小 | int | (rows, cols) |
| `get_target_score(level)` | 获取目标分数 | int | int |

### 3.3 UIManager 类（`ui_manager.py`）

| 方法 | 功能 |
|------|------|
| `render_menu(painter)` | 渲染主菜单 |
| `render_game(painter)` | 渲染游戏界面（含网格、元素、锁链连线、动画） |
| `render_result(painter)` | 渲染结算界面（含星级评定） |
| `handle_click(x, y)` | 处理点击事件（转发至 GameManager） |
| `show_animation(type, pos)` | 显示动画效果（预留接口） |

### 3.4 GameManager 类（`game_manager.py`）

| 方法 | 功能 |
|------|------|
| `handle_click(x, y)` | 处理点击事件（按钮/网格分发） |
| `update(dt)` | 游戏逻辑帧更新（驱动动画与消除流程） |

## 4. UI/UX 设计规范

### 4.1 色彩系统
- **主色调**：`#4A90E2` (蓝色)
- **辅助色**：`#50C878` (绿色)
- **警告色**：`#F5A623` (橙色)
- **错误色**：`#E74C3C` (红色)
- **背景色**：`#F5F7FA` (浅灰)
- **卡片背景**：`#FFFFFF` (白色)

### 4.2 元素颜色定义
| 元素 | 颜色代码 | RGB |
|------|----------|-----|
| 红色元素 | `#E74C3C` | (231, 76, 60) |
| 蓝色元素 | `#3498DB` | (52, 152, 219) |
| 绿色元素 | `#2ECC71` | (46, 204, 113) |
| 黄色元素 | `#F1C40F` | (241, 196, 15) |
| 紫色元素 | `#9B59B6` | (155, 89, 182) |
| 橙色元素 | `#E67E22` | (230, 126, 34) |

### 4.3 布局规范
- **网格间距**：8px
- **卡片圆角**：12px
- **按钮圆角**：8px
- **元素大小**：根据网格自适应（最小40px，最大60px）
- **边距标准**：8px / 16px / 24px / 32px

### 4.4 字体规范
- **标题字体**：Arial Bold, 32px
- **副标题**：Arial, 24px
- **正文**：Arial, 18px
- **小字**：Arial, 14px

### 4.5 动画时长
- **元素交换**：200ms
- **元素消除**：300ms
- **元素下落**：150ms/格
- **特效爆炸**：400ms
- **页面过渡**：500ms

## 5. 关卡难度曲线设计

```mermaid
graph LR
    A[关卡1-2<br/>新手引导] --> B[关卡3-4<br/>基础难度]
    B --> C[关卡5-6<br/>中等难度]
    C --> D[关卡7-8<br/>困难难度]
    D --> E[关卡9-10<br/>专家难度]
    
    style A fill:#90EE90
    style B fill:#FFD700
    style C fill:#FFA500
    style D fill:#FF6347
    style E fill:#8B0000,color:#fff
```

### 难度递增要素
1. **网格扩大**：6×6 → 10×10
2. **颜色增加**：3种 → 6种
3. **步数减少**：20步 → 20步（但目标分数大幅提升）
4. **障碍物引入**：无 → 多层冰块+锁链
5. **特殊元素**：无 → 全部特殊元素
6. **时间压力**：无 → 每步10秒限制

## 6. 技术实现要点

### 6.1 匹配算法
- 使用深度优先搜索（DFS）检测连续匹配
- 支持横向、纵向、T型、L型匹配检测
- 时间复杂度：O(n²)，n为网格大小

### 6.2 性能优化
- 使用对象池管理元素实例
- 动画使用插值计算减少重绘
- 事件驱动架构避免轮询
- 资源预加载减少卡顿

### 6.3 数据持久化
```json
{
  "player_data": {
    "highest_level": 5,
    "level_scores": {
      "1": 1200,
      "2": 1500,
      "3": 1800
    },
    "settings": {
      "music_volume": 0.7,
      "sfx_volume": 0.8
    }
  }
}
```

## 7. 文件结构说明

```
match3_game/
├── main.py                 # 游戏入口、主窗口和主循环（约60行）
├── game_manager.py         # GameManager 游戏状态与流程控制
├── ui_manager.py          # UIManager UI 渲染与点击事件
├── game_engine.py          # 核心游戏逻辑：匹配、消除、下落
├── level_manager.py        # 关卡配置和管理
├── elements.py             # 游戏元素类定义（含障碍物冻结/锁链属性）
├── animation_manager.py    # 动画与粒子特效管理
├── sound_manager.py        # 音效和音乐管理
├── config.py               # 全局配置常量
├── data_manager.py         # 数据持久化管理
├── assets/
│   ├── images/             # 图片资源（元素、背景、按钮）
│   ├── sounds/             # 音效文件
│   └── fonts/              # 字体文件
├── levels/
│   └── levels_config.json  # 关卡配置JSON
├── docs/
│   └── project_design.md   # 本文档
└── README.md               # 项目说明和启动指南
```

## 8. 开发里程碑

- [x] 项目架构设计
- [ ] 核心游戏引擎实现
- [ ] UI界面开发
- [ ] 关卡系统实现
- [ ] 特殊元素和障碍物
- [ ] 音效系统集成
- [ ] 数据持久化
- [ ] 测试和优化
- [ ] 打包发布

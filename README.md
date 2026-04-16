# 消消乐 (Match-3 Puzzle Game)

## 1. How to Run

### 一键启动（推荐）

**Linux/macOS:**
```bash
./start.sh
```

**Windows:**
```cmd
start.bat
```

启动脚本会自动完成：检测 Python、创建虚拟环境、安装 PyQt5 依赖、启动游戏。

### 手动运行

1. 进入游戏目录：
```bash
cd frontend-user
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 运行游戏：
```bash
python main.py
```

**环境要求**：Python 3.8+，PyQt5

---

## 2. Services

| 模块 | 职责 |
|------|------|
| `main.py` | Qt 主窗口、60 FPS 游戏主循环、程序入口 |
| `game_manager.py` | 游戏状态机（菜单/游戏/结算）、玩家操作分发、消除→下落→填充→匹配完整流程 |
| `ui_manager.py` | 所有界面渲染（菜单/关卡选择/游戏/结算）、鼠标事件响应 |
| `game_engine.py` | 网格初始化、匹配查找（横/纵/T/L型）、元素消除与分数计算、特殊元素生成与激活 |
| `level_manager.py` | 10个关卡配置的加载与读取（从 `levels_config.json`） |
| `elements.py` | 所有元素类定义：`BasicElement`、`BombElement`、`RainbowElement`、`RowClearElement`、`ColumnClearElement`、`ObstacleElement` |
| `animation_manager.py` | 交换/下落/失败交换动画、粒子特效系统、连击文字弹出 |
| `sound_manager.py` | 背景音乐循环播放、交换/消除/通关/失败音效 |
| `data_manager.py` | 关卡最高分、星级、已解锁关卡、音量设置的 JSON 持久化 |
| `config.py` | 全局常量：屏幕尺寸、格子大小、颜色表、字体、帧率 |

---

## 3. 测试账号

单机游戏，无需登录或测试账号。直接运行即可游玩。

---

## 4. 题目内容

```
# Python消消乐游戏开发需求文档## 1. 项目概述开发一款基于Python的消消乐游戏，包含10个难度递增的关卡。游戏需要实现核心的消除匹配机制、关卡系统、分数计算和逐步增加的游戏难度。## 2. 游戏基本规则### 2.1 核心玩法- 玩家交换相邻的两个元素，使三个或更多相同元素在水平或垂直方向连成一线- 匹配成功后元素被消除，上方元素下落填充空位，新元素从顶部生成- 连续消除形成连击，获得额外分数### 2.2 游戏元素类型1. **基础元素**：6种颜色（红、蓝、绿、黄、紫、橙）2. **特殊元素**（中后期关卡引入）：- 炸弹：消除周围3×3区域- 彩虹：可匹配任意颜色- 横竖消除器：消除整行或整列- 冻结元素：需要匹配两次才能消除## 3. 关卡设计### 关卡1-2：新手引导- **网格大小**：6×6- **元素类型**：3种基础颜色- **目标分数**：500/800- **步数限制**：20/18步- **特殊机制**：无- **教学提示**：展示基本操作和匹配规则### 关卡3-4：基础难度- **网格大小**：7×7- **元素类型**：4种基础颜色- **目标分数**：1200/1500- **步数限制**：15/15步- **特殊机制**：引入连击倍率系统- **障碍物**：无### 关卡5-6：中等难度- **网格大小**：8×8- **元素类型**：5种基础颜色- **目标分数**：1800/2200- **步数限制**：18/16步- **特殊机制**：- 引入炸弹元素（匹配4个产生）- 引入彩虹元素（匹配5个产生）- **障碍物**：不可移动的石头（3-5个）### 关卡7-8：困难难度- **网格大小**：9×9- **元素类型**：6种基础颜色- **目标分数**：2600/3000- **步数限制**：20/18步- **特殊机制**：- 横竖消除器（T型和L型匹配产生）- 元素组合爆炸效果- **障碍物**：- 石头（6-8个）- 冰冻元素（需要匹配两次）### 关卡9-10：专家难度- **网格大小**：10×10- **元素类型**：6种基础颜色+所有特殊元素- **目标分数**：3500/4000- **步数限制**：22/20步- **特殊机制**：- 连锁反应系统- 时间压力（每步限制10秒思考时间）- **障碍物**：- 多层冰块（需要多次匹配）- 锁链元素（限制相邻元素移动）## 4. 技术实现要求### 4.1 开发环境- **编程语言**：Python 3.8+- **图形库**：Pygame 或 PyQt5- **项目结构**：```match3_game/├──main.py# 主程序入口├──game_engine.py# 游戏核心逻辑├──level_manager.py# 关卡管理系统├──ui_manager.py# 用户界面管理├──elements.py# 游戏元素定义├──sound_manager.py# 音效管理├──config.py# 配置文件├── assets/              # 资源文件夹│   ├── images/          # 图片资源│   ├── sounds/          # 音效资源│   └── fonts/           # 字体文件└── levels/              # 关卡配置文件```### 4.2 核心功能模块#### 4.2.1 游戏引擎 (game_engine.py)```pythonclass GameEngine:def __init__(self, level_config):self.grid = []          # 游戏网格self.score = 0          # 当前分数self.moves_left = 0     # 剩余步数self.level_config = level_configdef initialize_grid(self):  # 初始化游戏网格passdef swap_elements(self, pos1, pos2):  # 交换两个元素passdef find_matches(self):     # 查找所有匹配项passdef remove_matches(self):   # 移除匹配的元素passdef drop_elements(self):    # 元素下落填充passdef generate_new_elements(self):  # 生成新元素passdef check_special_combos(self):  # 检查特殊组合passdef update_game_state(self):  # 更新游戏状态pass```#### 4.2.2 关卡管理器 (level_manager.py)```pythonclass LevelManager:def __init__(self):self.current_level = 1self.levels = self.load_levels()def load_levels(self):levels = []# 加载10个关卡的配置for i in range(1, 11):level_config = {'level': i,'grid_size': self.get_grid_size(i),'colors': self.get_color_count(i),'target_score': self.get_target_score(i),'max_moves': self.get_max_moves(i),'obstacles': self.get_obstacles(i),'special_elements': self.get_special_elements(i)}levels.append(level_config)return levelsdef get_grid_size(self, level):# 根据关卡返回网格大小sizes = [(6,6), (6,6), (7,7), (7,7), (8,8),(8,8), (9,9), (9,9), (10,10), (10,10)]return sizes[level-1]# ... 其他配置方法```#### 4.2.3 游戏元素系统 (elements.py)```pythonclass GameElement:def __init__(self, element_type, color):self.type = element_type  # 'basic', 'bomb', 'rainbow', etc.self.color = colorself.is_frozen = Falseself.freeze_level = 0  # 冻结层级class BasicElement(GameElement):def __init__(self, color):super().__init__('basic', color)class BombElement(GameElement):def __init__(self):super().__init__('bomb', None)def explode(self, grid, position):# 爆炸逻辑passclass RainbowElement(GameElement):def __init__(self):super().__init__('rainbow', 'rainbow')def match_any(self, color):# 匹配任意颜色pass```### 4.3 用户界面设计- **主菜单**：开始游戏、选择关卡、游戏设置、退出- **游戏界面**：- 顶部：当前关卡、分数、目标分数、剩余步数- 中部：游戏网格- 底部：特殊道具栏、暂停按钮- **结算界面**：- 关卡完成：显示分数、星级评定、下一步按钮- 关卡失败：显示失败原因、重试按钮### 4.4 视觉效果要求- 元素消除动画（缩放、消失效果）- 元素下落动画（缓动效果）- 连击特效（数字显示、粒子效果）- 特殊元素激活特效- 关卡过渡动画### 4.5 音效系统- 背景音乐（轻松愉快的循环音乐）- 音效：- 元素交换音效- 匹配消除音效- 特殊元素激活音效- 按钮点击音效- 关卡通过/失败音效## 5. 游戏逻辑细节### 5.1 分数计算系统```pythondef calculate_score(match_count, element_type, is_combo):base_scores = {'3_match': 100,'4_match': 200,'5_match': 500,'bomb': 150,'rainbow': 300,'row_clear': 400,'column_clear': 400}base_score = base_scores.get(element_type, 100)combo_multiplier = 1.5 if is_combo else 1.0match_multiplier = 1.0 + (match_count - 3) * 0.2return int(base_score * combo_multiplier * match_multiplier)```### 5.2 特殊元素生成规则1. **炸弹**：匹配4个相同元素时产生2. **彩虹元素**：匹配5个相同元素或T型/L型匹配时产生3. **横竖消除器**：- 横消除器：匹配4个水平排列时产生- 竖消除器：匹配4个垂直排列时产生### 5.3 障碍物系统- **石头**：不可移动，需要相邻匹配3次才能消除- **冰块**：冻结元素，需要匹配两次才能解冻- **锁链**：连接两个元素，限制它们不能单独移动## 6. 数据持久化- 保存游戏进度（最高分、已解锁关卡）- 保存玩家设置（音量、难度偏好）- 使用JSON或SQLite进行数据存储## 7. 性能要求- 游戏帧率：60 FPS- 加载时间：每个关卡加载时间<3秒- 内存占用：<200MB- 响应时间：玩家操作到游戏反馈<100ms## 8. 测试计划1. **单元测试**：测试每个功能模块2. **集成测试**：测试模块间的交互3. **关卡测试**：测试每个关卡的难度曲线4. **性能测试**：测试游戏在不同硬件上的表现5. **用户体验测试**：收集玩家反馈，调整难度和平衡性
```

---

## 5. 项目结构

```
label-00106/
├── frontend-user/              # 游戏主目录
│   ├── main.py                 # 主程序入口
│   ├── game_manager.py         # 游戏状态与流程控制
│   ├── ui_manager.py           # UI 渲染与事件处理
│   ├── game_engine.py          # 游戏核心逻辑
│   ├── level_manager.py        # 关卡管理
│   ├── elements.py             # 游戏元素定义
│   ├── animation_manager.py   # 动画与粒子系统
│   ├── sound_manager.py        # 音效管理
│   ├── data_manager.py        # 数据持久化
│   ├── config.py               # 配置文件
│   ├── requirements.txt       # Python 依赖
│   ├── assets/                 # 资源
│   │   ├── images/
│   │   ├── sounds/
│   │   └── fonts/
│   ├── levels/                 # 关卡 JSON 配置
│   │   └── levels_config.json
│   └── tests/                 # 测试
├── docs/                       # 文档
│   ├── ARCHITECTURE.md
│   ├── project_design.md
│   ├── QUICKSTART.md
│   └── DELIVERY.md
├── start.sh                    # Linux/macOS 启动脚本
├── start.bat                    # Windows 启动脚本
└── README.md
```

---

## 6. 功能清单

### 核心玩法

| 功能 | 说明 | 状态 |
|------|------|------|
| 三消匹配 | 横/纵 3 连及以上同色消除 | ✅ |
| T型/L型匹配 | 识别并生成彩虹元素 | ✅ |
| 连锁反应 | 消除后下落再触发新匹配，自动循环 | ✅ |
| 连击倍率 | 连续连锁额外加分（1.5×） | ✅ |
| 分数计算 | 按匹配数量、元素类型、连击计算 | ✅ |
| 步数限制 | 用完步数判负 | ✅ |

### 元素系统

| 功能 | 说明 | 状态 |
|------|------|------|
| 基础元素 | 6 色圆形元素 | ✅ |
| 炸弹 | 4 连生成，激活消除 3×3 区域 | ✅ |
| 彩虹元素 | 5连/T/L 生成，可匹配任意颜色 | ✅ |
| 横向消除器 | 4 连横向生成，消除整行 | ✅ |
| 纵向消除器 | 4 连纵向生成，消除整列 | ✅ |
| 特殊元素组合 | 两个特殊元素相邻交换触发增强效果 | ✅ |

### 障碍物系统

| 功能 | 说明 | 状态 |
|------|------|------|
| 石头 | 不可移动，相邻消除 3 次摧毁 | ✅ |
| 冰块 | 覆盖元素，相邻消除 2 次解冻 | ✅ |
| 锁链 | 叠加在普通元素上限制其移动；被匹配消除后两端锁链同时解除 | ✅ |

### 填充机制

| 功能 | 说明 | 状态 |
|------|------|------|
| 重力下落 | 元素消除后上方元素垂直下落填空 | ✅ |
| 斜向填充 | 直列无元素可落时从斜上方补入 | ✅ |
| 顶部生成 | 上方无可用元素时从顶部落入新元素 | ✅ |
| 操作前保证满格 | 填充循环完成后才放行玩家操作 | ✅ |

### 关卡与界面

| 功能 | 说明 | 状态 |
|------|------|------|
| 10 个关卡 | 6×6 → 10×10，难度递增 | ✅ |
| 关卡 1–2 教学提示 | 新手引导提示条 | ✅ |
| 关卡 9–10 每步计时 | 10 秒思考限制，填充完成后重置 | ✅ |
| 主菜单 / 关卡选择 / 设置 | 完整界面导航 | ✅ |
| 结算界面 | 分数展示、1–3 星评级 | ✅ |
| 进度持久化 | 最高分、星级、已解锁关卡 JSON 存储 | ✅ |

### 视觉与音效

| 功能 | 说明 | 状态 |
|------|------|------|
| 交换 / 下落 / 失败动画 | 缓动曲线 | ✅ |
| 消除粒子特效 | 按元素颜色发射粒子 | ✅ |
| 连击文字弹出 | 连锁 x2 / x3 浮字 | ✅ |
| 锁链链环叠加显示 | 银色链环+金锁叠加在元素上，不遮挡颜色 | ✅ |
| 背景音乐 + 音效 | 交换/消除/通关/失败 | ✅ |

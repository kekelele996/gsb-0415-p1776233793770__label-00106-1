# 项目结构说明

## 目录结构

本项目采用模块化的目录结构，将游戏客户端代码放在 `frontend-user/` 目录下：

```
match3-game/
├── frontend-user/          # 游戏客户端（主要代码目录）
│   ├── main.py            # 主程序入口
│   ├── game_engine.py     # 游戏引擎核心逻辑
│   ├── level_manager.py   # 关卡管理系统
│   ├── ui_manager.py      # UI管理和渲染
│   ├── animation_manager.py # 动画系统
│   ├── sound_manager.py   # 音效管理
│   ├── data_manager.py    # 数据持久化
│   ├── elements.py        # 游戏元素定义
│   ├── config.py          # 配置文件
│   ├── requirements.txt   # Python依赖
│   ├── Dockerfile         # Docker配置
│   ├── assets/           # 游戏资源
│   │   ├── images/       # 图片资源
│   │   ├── sounds/       # 音效资源
│   │   └── fonts/        # 字体资源
│   ├── levels/           # 关卡配置
│   │   └── levels_config.json  # 关卡配置文件
│   └── tests/            # 测试代码
│       ├── test_elements.py
│       ├── test_level_manager.py
│       ├── test_game_engine.py
│       └── test_performance.py
├── docs/                  # 文档
│   ├── ARCHITECTURE.md   # 架构说明
│   ├── DELIVERY.md       # 交付文档
│   ├── QUICKSTART.md     # 快速开始
│   └── project_design.md # 设计文档
├── docker-compose.yml     # Docker Compose配置
├── .gitignore            # Git忽略文件
└── README.md             # 项目说明
```

## 为什么使用 frontend-user/ 目录？

### 1. 模块化设计
- 将游戏客户端代码集中在一个目录下，便于管理和部署
- 为未来可能的后端服务（如排行榜、用户系统）预留空间
- 符合现代Web应用的前后端分离架构

### 2. Docker 部署
- `frontend-user/` 目录可以独立打包为Docker镜像
- 便于在容器环境中运行和扩展
- 支持多服务架构（通过docker-compose.yml）

### 3. 与需求文档的对应关系

需求文档中的 `match3_game/` 结构对应本项目的 `frontend-user/` 目录：

| 需求文档路径 | 实际项目路径 |
|-------------|-------------|
| `match3_game/main.py` | `frontend-user/main.py` |
| `match3_game/game_engine.py` | `frontend-user/game_engine.py` |
| `match3_game/assets/` | `frontend-user/assets/` |
| `match3_game/levels/` | `frontend-user/levels/` |

## 运行游戏

### 直接运行
```bash
cd frontend-user
python main.py
```

### Docker运行
```bash
# 在项目根目录
docker-compose up --build
```

## 配置文件

### 关卡配置
- **位置**: `frontend-user/levels/levels_config.json`
- **格式**: JSON数组，每个元素代表一个关卡
- **加载优先级**: 
  1. 首先尝试从JSON文件加载
  2. 如果文件不存在或加载失败，使用代码中的默认配置

### 游戏配置
- **位置**: `frontend-user/config.py`
- **内容**: 屏幕尺寸、颜色定义、动画参数等

## 数据文件

### 游戏存档
- **位置**: `frontend-user/game_data.json`
- **内容**: 玩家进度、最高分、已解锁关卡等
- **自动生成**: 首次运行游戏时自动创建

## 资源文件

### 图片资源
- **位置**: `frontend-user/assets/images/`
- **生成**: 运行 `python generate_ui_images.py` 生成UI图标

### 音效资源
- **位置**: `frontend-user/assets/sounds/`
- **生成**: 运行 `python generate_sounds.py` 生成音效文件

### 字体资源
- **位置**: `frontend-user/assets/fonts/`
- **说明**: 游戏使用系统字体，支持自动回退机制

## 测试代码

### 测试目录
- **位置**: `frontend-user/tests/`
- **运行**: `python -m unittest discover tests`
- **覆盖**: 单元测试、集成测试、性能测试

## 总结

本项目的目录结构虽然与需求文档中的示例略有不同，但：
- ✅ 包含了所有需求的功能模块
- ✅ 遵循了模块化和可维护性原则
- ✅ 支持Docker容器化部署
- ✅ 便于未来扩展和维护

实际的 `frontend-user/` 目录完全对应需求文档中的 `match3_game/` 结构，只是在外层增加了项目级别的组织。

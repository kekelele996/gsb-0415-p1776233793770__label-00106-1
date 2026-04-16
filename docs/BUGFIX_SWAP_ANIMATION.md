# 交换动画方向修复

## 问题描述
交换动画的移动方向与实际交换方向相反。

## 根本原因
在创建交换动画时，元素已经在网格中交换了位置：

```python
# main.py 中的代码
self.game_engine.grid[r1][c1], self.game_engine.grid[r2][c2] = elem2, elem1
swap_anim = SwapAnimation(elem1, elem2, orig_pos1, orig_pos2, CELL_SIZE)
```

这意味着：
- `elem1` 现在在网格的 `[r2][c2]` 位置（会在这里绘制）
- `elem2` 现在在网格的 `[r1][c1]` 位置（会在这里绘制）

但我们希望：
- `elem1` 看起来从 `pos1` 移动到 `pos2`
- `elem2` 看起来从 `pos2` 移动到 `pos1`

## 解决方案

动画偏移应该是**反向的**：
- `elem1` 现在在 `pos2`，需要初始偏移 `pos1 - pos2`，然后逐渐变为 0
- `elem2` 现在在 `pos1`，需要初始偏移 `pos2 - pos1`，然后逐渐变为 0

### 修复前的代码
```python
# 错误：从0移动到目标距离
self.elem1_dx = (col2 - col1) * cell_size
self.elem1.animation_offset_x = self.elem1_dx * eased  # 0 -> dx
```

### 修复后的代码
```python
# 正确：从初始偏移移动到0
self.elem1_start_dx = (col1 - col2) * cell_size  # 反向偏移
self.elem1.animation_offset_x = self.elem1_start_dx * (1 - eased)  # start_dx -> 0
```

## 修改的文件
- `frontend-user/animation_manager.py`
  - `SwapAnimation` 类
  - `FailedSwapAnimation` 类

## 验证
运行游戏并进行元素交换，动画方向应该正确。

---
**修复日期**: 2026-01-21  
**版本**: v1.4.2

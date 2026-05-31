# 🎯 Sorting Visualizer

**排序算法终端可视化器** — 在终端中用 ASCII 动画实时展示排序算法的工作过程。

[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## ✨ 这是什么？

你是否曾经好奇过排序算法到底是怎么工作的？为什么快速排序比冒泡排序快？

这个工具用 **ASCII 柱状图动画** 在你的终端里实时展示排序过程。你能亲眼看到：
- 元素如何被**比较**（黄色高亮）
- 元素如何被**交换**（红色高亮）  
- 已排序部分如何**增长**（绿色高亮）
- 每一步的**统计数据**（比较次数、交换次数、耗时）

**不需要安装任何第三方依赖**，只需要 Python 3.7+ 即可运行。

## 🚀 快速开始

```bash
# 克隆项目
git clone https://github.com/52pojie01/sorting-visualizer.git
cd sorting-visualizer

# 运行（交互式）
python3 sorting_visualizer.py

# 直接选择算法
python3 sorting_visualizer.py -a quick -n 40

# 对比所有算法
python3 sorting_visualizer.py --compare

# 依次演示所有算法
python3 sorting_visualizer.py --all
```

## 🎮 使用方法

### 命令行参数

```
用法: python3 sorting_visualizer.py [选项]

选项:
  -a, --algorithm ALGO   选择排序算法 (bubble/selection/insertion/merge/quick/heap)
  -n, --size N           数组大小 (默认: 30)
  -s, --speed S          动画速度，秒/帧 (默认: 0.03)
  --compare              对比模式：并排展示多个算法
  --compare-with ALGOS   指定对比的算法列表
  --all                  依次演示所有算法
  --no-color             禁用颜色输出
  --list                 列出所有可用算法
```

### 示例

```bash
# 快速排序，50个元素，慢速动画
python3 sorting_visualizer.py -a quick -n 50 -s 0.05

# 对比冒泡排序和快速排序
python3 sorting_visualizer.py --compare-with bubble quick

# 无颜色模式（适合终端不支持颜色的情况）
python3 sorting_visualizer.py -a merge --no-color
```

## 📊 支持的算法

| 算法 | 时间复杂度 | 空间复杂度 | 特点 |
|------|-----------|-----------|------|
| 🔵 冒泡排序 (Bubble Sort) | O(n²) | O(1) | 最简单，相邻元素比较交换 |
| 🟡 选择排序 (Selection Sort) | O(n²) | O(1) | 每次选最小元素放到前面 |
| 🟢 插入排序 (Insertion Sort) | O(n²) | O(1) | 像整理扑克牌 |
| 🟣 归并排序 (Merge Sort) | O(n log n) | O(n) | 分治法，稳定排序 |
| 🔴 快速排序 (Quick Sort) | O(n log n) | O(log n) | 实践中最快的排序 |
| ⚪ 堆排序 (Heap Sort) | O(n log n) | O(1) | 利用堆性质，原地排序 |

## 🎨 视觉效果

终端中的效果示意：

```
  🎯 快速排序 (Quick Sort) [O(n log n)]

  ████████████████████████████                            
  ████████████████████████████████                        
  ████████████████████████████████████                    
  ████████████████████████████████████████                
  ████████████████████████████████████████████            
  ████████████████████████████████████████████████        
  ████████████████████████████████████████████████████    
  ████████████████████████████████████████████████████████
  ────────────────────────────────────────────────────────
  1  2  3  4  5  6  7  8  9  10 11 12 13 14 15 16 17 18

  📊 比较:       42  交换:       15  数组访问:       98  耗时: 0.23s
  💡 比较 arr[5]=6 和基准值 10
```

颜色说明：
- 🔵 **青色** - 普通元素
- 🟡 **黄色背景** - 正在比较的元素
- 🔴 **红色背景** - 正在交换的元素
- 🟣 **紫色背景** - 基准值（快速排序）
- 🟢 **绿色背景** - 已排序的元素

## 🧠 学习价值

### 为什么 O(n log n) 比 O(n²) 快？

通过对比模式（`--compare`），你可以直观看到：
- 当 n=25 时，冒泡排序需要约 300 次比较，而快速排序只需约 80 次
- 随着 n 增大，差距会越来越大

### 不同算法的"性格"

- **冒泡排序**：慢但稳，每一步都在把大元素"冒"到顶部
- **选择排序**：冷静地找到最小值，放到该放的位置
- **插入排序**：像打牌一样，把新牌插入到正确位置
- **归并排序**：先把问题拆小，解决后再合并
- **快速排序**：选一个基准，比它小的放左边，大的放右边
- **堆排序**：利用堆这个数据结构的特性

## 📁 项目结构

```
sorting-visualizer/
├── sorting_visualizer.py   # 主程序（唯一需要的文件）
├── README.md               # 项目说明
└── LICENSE                 # MIT 许可证
```

## 🔧 技术说明

- **纯 Python 实现**：不依赖任何第三方库
- **生成器模式**：排序算法使用 Python generator 实现，每一步都可以暂停和恢复
- **ANSI 转义序列**：使用终端控制码实现清屏、光标移动、颜色输出
- **自适应渲染**：根据终端大小自动调整图形尺寸

## 📜 许可证

MIT License - 自由使用、修改和分发。

## 🙏 致谢

灵感来源于 GitHub 上的算法可视化项目：
- [TheAlgorithms/Python](https://github.com/TheAlgorithms/Python) - Python 算法集合
- [illustrated-algorithms](https://github.com/ovidiuch/illustrated-algorithms) - 算法可视化
- [asciimatics](https://github.com/peterbrittain/asciimatics) - 终端动画库

---

*用代码理解算法，用动画感受数学之美。*

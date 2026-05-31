#!/usr/bin/env python3
"""
排序算法终端可视化器 (Sorting Algorithm Terminal Visualizer)

在终端中用 ASCII 动画实时展示排序算法的工作过程。
支持 6 种经典排序算法，带有颜色高亮、速度控制和统计信息。

灵感来源：GitHub 上的算法可视化项目（如 illustrated-algorithms, TheAlgorithms/Python）

作者：AI Project Creator
日期：2026-05-31
"""

import random
import time
import sys
import os
import argparse
import shutil
from typing import List, Callable, Generator, Tuple

# ============================================================
# ANSI 颜色代码
# ============================================================
class Colors:
    """终端 ANSI 颜色常量"""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    # 前景色
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    
    # 背景色（用于高亮正在比较/交换的元素）
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"


def clear_screen():
    """清屏"""
    print("\033[2J\033[H", end="", flush=True)


def move_cursor(row: int, col: int):
    """移动光标到指定位置"""
    print(f"\033[{row};{col}H", end="", flush=True)


def hide_cursor():
    """隐藏光标"""
    print("\033[?25l", end="", flush=True)


def show_cursor():
    """显示光标"""
    print("\033[?25h", end="", flush=True)


# ============================================================
# 统计信息追踪
# ============================================================
class Stats:
    """追踪排序过程中的统计信息"""
    
    def __init__(self):
        self.comparisons = 0      # 比较次数
        self.swaps = 0            # 交换次数
        self.accesses = 0         # 数组访问次数
        self.start_time = 0.0     # 开始时间
    
    def reset(self):
        self.comparisons = 0
        self.swaps = 0
        self.accesses = 0
        self.start_time = time.time()
    
    @property
    def elapsed(self) -> float:
        return time.time() - self.start_time


# ============================================================
# 可视化渲染器
# ============================================================
class Renderer:
    """终端渲染器 - 将数组状态绘制为 ASCII 图形"""
    
    def __init__(self, width: int = 60, height: int = 20, use_color: bool = True):
        self.width = width
        self.height = height
        self.use_color = use_color
    
    def render(self, arr: List[int], highlights: dict = None, 
               algorithm_name: str = "", stats: Stats = None, 
               step_info: str = "") -> str:
        """
        将数组渲染为 ASCII 柱状图
        
        Args:
            arr: 当前数组状态
            highlights: 高亮信息 {'comparing': [i, j], 'swapping': [i, j], 'sorted': [indices]}
            algorithm_name: 算法名称
            stats: 统计信息
            step_info: 当前步骤描述
        
        Returns:
            渲染后的字符串
        """
        if highlights is None:
            highlights = {}
        
        lines = []
        n = len(arr)
        max_val = max(arr) if arr else 1
        
        # 计算每个元素占据的宽度
        bar_width = max(1, (self.width - 2) // n)
        display_width = bar_width * n
        
        # 计算每行对应的高度
        scale = self.height / max_val if max_val > 0 else 1
        
        # 确定每个位置的颜色
        comparing = set(highlights.get('comparing', []))
        swapping = set(highlights.get('swapping', []))
        sorted_set = set(highlights.get('sorted', []))
        pivot = highlights.get('pivot', -1)
        
        # 绘制从上到下的每一行
        for row in range(self.height, 0, -1):
            line = " "
            threshold = row / scale
            for i in range(n):
                val = arr[i]
                
                # 决定颜色
                if self.use_color:
                    if i in swapping:
                        color = Colors.BG_RED + Colors.WHITE
                    elif i in comparing:
                        color = Colors.BG_YELLOW + Colors.WHITE
                    elif i == pivot:
                        color = Colors.BG_MAGENTA + Colors.WHITE
                    elif i in sorted_set:
                        color = Colors.BG_GREEN + Colors.WHITE
                    elif val >= threshold:
                        color = Colors.CYAN
                    else:
                        color = Colors.DIM
                else:
                    color = ""
                
                # 绘制柱状
                if val >= threshold:
                    # 根据宽度选择字符
                    if bar_width >= 3:
                        block = "█" * bar_width
                    elif bar_width >= 2:
                        block = "██"
                    else:
                        block = "█"
                    line += color + block + Colors.RESET
                else:
                    line += " " * bar_width
            
            lines.append(line)
        
        # 底部分隔线
        lines.append(" " + "─" * display_width)
        
        # 数值标签（如果元素不多）
        if n <= 30:
            label_line = " "
            for i in range(n):
                val_str = str(arr[i])
                # 对齐到柱宽
                padded = val_str.center(bar_width)
                if len(padded) > bar_width:
                    padded = val_str[:bar_width]
                label_line += padded
            lines.append(label_line)
        
        # 组装输出
        output = []
        
        # 标题栏
        if algorithm_name:
            title = f" 🎯 {algorithm_name}"
            output.append(Colors.BOLD + Colors.WHITE + title + Colors.RESET)
            output.append("")
        
        # 图形
        output.extend(lines)
        
        # 统计信息
        if stats:
            output.append("")
            stats_line = (
                f"  📊 比较: {Colors.YELLOW}{stats.comparisons:>8}{Colors.RESET}  "
                f"交换: {Colors.RED}{stats.swaps:>8}{Colors.RESET}  "
                f"数组访问: {Colors.CYAN}{stats.accesses:>8}{Colors.RESET}  "
                f"耗时: {Colors.GREEN}{stats.elapsed:.2f}s{Colors.RESET}"
            )
            output.append(stats_line)
        
        # 步骤描述
        if step_info:
            output.append(f"  💡 {Colors.DIM}{step_info}{Colors.RESET}")
        
        return "\n".join(output)


# ============================================================
# 排序算法实现
# ============================================================
# 每个算法都是一个生成器 (generator)，通过 yield 暂停执行，
# 返回当前步骤的状态给可视化器。

def bubble_sort(arr: List[int], stats: Stats) -> Generator:
    """冒泡排序 - 最简单的排序算法，相邻元素两两比较交换"""
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            stats.comparisons += 1
            stats.accesses += 2
            yield {'comparing': [j, j+1], 'sorted': list(range(n-i, n)),
                   'step': f'比较 arr[{j}]={arr[j]} 和 arr[{j+1}]={arr[j+1]}'}
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
                stats.swaps += 1
                stats.accesses += 4
                swapped = True
                yield {'swapping': [j, j+1], 'sorted': list(range(n-i, n)),
                       'step': f'交换 arr[{j}] 和 arr[{j+1}]'}
        if not swapped:
            break
    yield {'sorted': list(range(n)), 'step': '✅ 排序完成！'}


def selection_sort(arr: List[int], stats: Stats) -> Generator:
    """选择排序 - 每次选择最小元素放到前面"""
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            stats.comparisons += 1
            stats.accesses += 2
            yield {'comparing': [min_idx, j], 'sorted': list(range(i)),
                   'step': f'寻找最小值: 比较 arr[{min_idx}]={arr[min_idx]} 和 arr[{j}]={arr[j]}'}
            if arr[j] < arr[min_idx]:
                min_idx = j
        if min_idx != i:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
            stats.swaps += 1
            stats.accesses += 4
            yield {'swapping': [i, min_idx], 'sorted': list(range(i)),
                   'step': f'将最小值 arr[{min_idx}]={arr[i]} 放到位置 {i}'}
    yield {'sorted': list(range(n)), 'step': '✅ 排序完成！'}


def insertion_sort(arr: List[int], stats: Stats) -> Generator:
    """插入排序 - 像整理扑克牌一样，将每个元素插入到正确位置"""
    n = len(arr)
    for i in range(1, n):
        key = arr[i]
        j = i - 1
        stats.accesses += 1
        yield {'comparing': [i], 'sorted': list(range(i)),
               'step': f'取出 arr[{i}]={key}，准备插入到已排序部分'}
        while j >= 0:
            stats.comparisons += 1
            stats.accesses += 1
            if arr[j] > key:
                arr[j + 1] = arr[j]
                stats.accesses += 2
                yield {'swapping': [j, j+1], 'sorted': [],
                       'step': f'arr[{j}]={arr[j]} > {key}，右移'}
                j -= 1
            else:
                break
        arr[j + 1] = key
        stats.accesses += 1
        yield {'comparing': [j+1], 'sorted': list(range(i+1)),
               'step': f'将 {key} 插入到位置 {j+1}'}
    yield {'sorted': list(range(n)), 'step': '✅ 排序完成！'}


def merge_sort(arr: List[int], stats: Stats) -> Generator:
    """归并排序 - 分治法，将数组分成两半分别排序再合并"""
    def _merge_sort(left: int, right: int):
        if left >= right:
            return
        mid = (left + right) // 2
        yield from _merge_sort(left, mid)
        yield from _merge_sort(mid + 1, right)
        yield from _merge(left, mid, right)
    
    def _merge(left: int, mid: int, right: int):
        left_arr = arr[left:mid+1]
        right_arr = arr[mid+1:right+1]
        i = j = 0
        k = left
        
        while i < len(left_arr) and j < len(right_arr):
            stats.comparisons += 1
            stats.accesses += 4
            yield {'comparing': [left+i, mid+1+j], 
                   'step': f'合并: 比较 {left_arr[i]} 和 {right_arr[j]}'}
            if left_arr[i] <= right_arr[j]:
                arr[k] = left_arr[i]
                i += 1
            else:
                arr[k] = right_arr[j]
                j += 1
            stats.accesses += 1
            k += 1
        
        while i < len(left_arr):
            arr[k] = left_arr[i]
            stats.accesses += 2
            i += 1
            k += 1
        
        while j < len(right_arr):
            arr[k] = right_arr[j]
            stats.accesses += 2
            j += 1
            k += 1
        
        yield {'comparing': list(range(left, right+1)),
               'step': f'合并完成: 区间 [{left}, {right}]'}
    
    yield from _merge_sort(0, len(arr) - 1)
    yield {'sorted': list(range(len(arr))), 'step': '✅ 排序完成！'}


def quick_sort(arr: List[int], stats: Stats) -> Generator:
    """快速排序 - 选择基准值，将小于基准的放左边，大于基准的放右边"""
    def _quick_sort(low: int, high: int):
        if low >= high:
            if low == high:
                yield {'sorted': [low], 'step': f'区间 [{low}] 只有一个元素，已有序'}
            return
        
        # 选择基准值（取中间元素）
        mid = (low + high) // 2
        pivot_val = arr[mid]
        stats.accesses += 1
        
        # 将基准值移到末尾
        arr[mid], arr[high] = arr[high], arr[mid]
        stats.accesses += 4
        
        yield {'pivot': high, 'step': f'选择基准值 arr[{mid}]={pivot_val}，移到末尾'}
        
        # 分区操作
        i = low
        for j in range(low, high):
            stats.comparisons += 1
            stats.accesses += 1
            yield {'comparing': [j, high], 'pivot': high,
                   'step': f'比较 arr[{j}]={arr[j]} 和基准值 {pivot_val}'}
            if arr[j] < pivot_val:
                arr[i], arr[j] = arr[j], arr[i]
                stats.swaps += 1
                stats.accesses += 4
                yield {'swapping': [i, j], 'pivot': high,
                       'step': f'arr[{j}] < {pivot_val}，交换到位置 {i}'}
                i += 1
        
        # 将基准值放到正确位置
        arr[i], arr[high] = arr[high], arr[i]
        stats.swaps += 1
        stats.accesses += 4
        yield {'swapping': [i, high], 'sorted': [i],
               'step': f'基准值 {pivot_val} 放到最终位置 {i}'}
        
        yield from _quick_sort(low, i - 1)
        yield from _quick_sort(i + 1, high)
    
    yield from _quick_sort(0, len(arr) - 1)
    yield {'sorted': list(range(len(arr))), 'step': '✅ 排序完成！'}


def heap_sort(arr: List[int], stats: Stats) -> Generator:
    """堆排序 - 利用最大堆性质进行排序"""
    n = len(arr)
    
    def sift_down(size: int, root: int):
        """下沉操作，维护最大堆性质"""
        largest = root
        left = 2 * root + 1
        right = 2 * root + 2
        
        if left < size:
            stats.comparisons += 1
            stats.accesses += 2
            yield {'comparing': [largest, left],
                   'step': f'堆调整: 比较 arr[{largest}]={arr[largest]} 和左子 arr[{left}]={arr[left]}'}
            if arr[left] > arr[largest]:
                largest = left
        
        if right < size:
            stats.comparisons += 1
            stats.accesses += 2
            yield {'comparing': [largest, right],
                   'step': f'堆调整: 比较 arr[{largest}]={arr[largest]} 和右子 arr[{right}]={arr[right]}'}
            if arr[right] > arr[largest]:
                largest = right
        
        if largest != root:
            arr[root], arr[largest] = arr[largest], arr[root]
            stats.swaps += 1
            stats.accesses += 4
            yield {'swapping': [root, largest],
                   'step': f'交换 arr[{root}] 和 arr[{largest}] 以维护堆性质'}
            yield from sift_down(size, largest)
    
    # 建堆阶段
    yield {'step': '🔨 开始建最大堆...'}
    for i in range(n // 2 - 1, -1, -1):
        yield from sift_down(n, i)
    
    # 排序阶段
    yield {'step': '📊 开始堆排序...'}
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        stats.swaps += 1
        stats.accesses += 4
        yield {'swapping': [0, i], 'sorted': list(range(i, n)),
               'step': f'将堆顶 arr[0]={arr[i]} 放到位置 {i}'}
        yield from sift_down(i, 0)
    
    yield {'sorted': list(range(n)), 'step': '✅ 排序完成！'}


# ============================================================
# 算法注册表
# ============================================================
ALGORITHMS = {
    'bubble': {
        'name': '冒泡排序 (Bubble Sort)',
        'func': bubble_sort,
        'complexity': 'O(n²)',
        'desc': '最简单的排序算法，相邻元素两两比较交换'
    },
    'selection': {
        'name': '选择排序 (Selection Sort)',
        'func': selection_sort,
        'complexity': 'O(n²)',
        'desc': '每次选择最小元素放到已排序部分末尾'
    },
    'insertion': {
        'name': '插入排序 (Insertion Sort)',
        'func': insertion_sort,
        'complexity': 'O(n²)',
        'desc': '像整理扑克牌，将每个元素插入到正确位置'
    },
    'merge': {
        'name': '归并排序 (Merge Sort)',
        'func': merge_sort,
        'complexity': 'O(n log n)',
        'desc': '分治法：分成两半分别排序再合并'
    },
    'quick': {
        'name': '快速排序 (Quick Sort)',
        'func': quick_sort,
        'complexity': 'O(n log n)',
        'desc': '选择基准值分区，递归排序两边'
    },
    'heap': {
        'name': '堆排序 (Heap Sort)',
        'func': heap_sort,
        'complexity': 'O(n log n)',
        'desc': '利用最大堆性质，逐步取出最大值'
    },
}


# ============================================================
# 比较模式 - 同时展示多个算法
# ============================================================
def compare_algorithms(arr_size: int = 20, speed: float = 0.05, 
                       algos: List[str] = None, use_color: bool = True):
    """
    比较模式：并排展示多个算法的排序过程
    
    Args:
        arr_size: 数组大小
        speed: 动画速度（秒/帧）
        algos: 要比较的算法列表
        use_color: 是否使用颜色
    """
    if algos is None:
        algos = ['bubble', 'selection', 'insertion', 'merge', 'quick', 'heap']
    
    # 生成相同的初始数组供所有算法使用
    original = random.sample(range(1, arr_size + 1), arr_size)
    
    # 准备每个算法的数据
    instances = {}
    for algo_key in algos:
        if algo_key not in ALGORITHMS:
            continue
        arr = original.copy()
        stats = Stats()
        stats.reset()
        gen = ALGORITHMS[algo_key]['func'](arr, stats)
        instances[algo_key] = {
            'arr': arr,
            'stats': stats,
            'gen': gen,
            'done': False,
            'highlights': {},
            'step': ''
        }
    
    renderer = Renderer(width=max(30, 50 // len(instances)), height=12, use_color=use_color)
    
    clear_screen()
    hide_cursor()
    
    try:
        all_done = False
        while not all_done:
            all_done = True
            clear_screen()
            
            # 标题
            print(Colors.BOLD + Colors.WHITE + "  🎯 排序算法对比 (Sorting Algorithm Comparison)" + Colors.RESET)
            print(Colors.DIM + f"  数组大小: {arr_size}  |  初始数组: {original}" + Colors.RESET)
            print()
            
            for algo_key in algos:
                if algo_key not in instances:
                    continue
                inst = instances[algo_key]
                
                if not inst['done']:
                    try:
                        result = next(inst['gen'])
                        inst['highlights'] = result
                        inst['step'] = result.get('step', '')
                        all_done = False
                    except StopIteration:
                        inst['done'] = True
                        inst['highlights'] = {'sorted': list(range(arr_size))}
                        inst['step'] = '✅ 完成！'
                
                # 渲染该算法的当前状态
                algo_info = ALGORITHMS[algo_key]
                title = f"  {algo_info['name']} [{algo_info['complexity']}]"
                if use_color:
                    print(Colors.CYAN + title + Colors.RESET)
                else:
                    print(title)
                
                rendered = renderer.render(
                    inst['arr'], 
                    inst['highlights'],
                    stats=inst['stats']
                )
                # 缩进渲染结果
                for line in rendered.split('\n'):
                    print("  " + line)
                print()
            
            time.sleep(speed)
        
        # 最终统计
        print()
        print(Colors.BOLD + "  📊 最终统计对比:" + Colors.RESET)
        print("  " + "─" * 70)
        print(f"  {'算法':<25} {'比较次数':>10} {'交换次数':>10} {'耗时':>10}")
        print("  " + "─" * 70)
        for algo_key in algos:
            if algo_key not in instances:
                continue
            inst = instances[algo_key]
            name = ALGORITHMS[algo_key]['name']
            s = inst['stats']
            print(f"  {name:<25} {s.comparisons:>10} {s.swaps:>10} {s.elapsed:>9.3f}s")
        print("  " + "─" * 70)
        print()
        print(Colors.DIM + "  按 Enter 键退出..." + Colors.RESET)
        input()
    
    finally:
        show_cursor()


# ============================================================
# 单算法演示模式
# ============================================================
def demo_algorithm(algo_key: str, arr_size: int = 30, speed: float = 0.03,
                   use_color: bool = True):
    """
    单算法演示模式：全屏展示一个算法的排序过程
    
    Args:
        algo_key: 算法键名
        arr_size: 数组大小
        speed: 动画速度（秒/帧）
        use_color: 是否使用颜色
    """
    if algo_key not in ALGORITHMS:
        print(f"未知算法: {algo_key}")
        print(f"可用算法: {', '.join(ALGORITHMS.keys())}")
        return
    
    algo_info = ALGORITHMS[algo_key]
    
    # 生成随机数组
    arr = random.sample(range(1, arr_size + 1), arr_size)
    
    # 初始化统计和生成器
    stats = Stats()
    stats.reset()
    gen = algo_info['func'](arr, stats)
    
    # 获取终端大小
    term_size = shutil.get_terminal_size((80, 24))
    renderer = Renderer(
        width=min(arr_size * 2, term_size.columns - 4),
        height=min(20, term_size.lines - 10),
        use_color=use_color
    )
    
    clear_screen()
    hide_cursor()
    
    try:
        step_count = 0
        highlights = {}
        step_info = ''
        
        for result in gen:
            highlights = result
            step_info = result.get('step', '')
            step_count += 1
            
            # 渲染
            clear_screen()
            output = renderer.render(
                arr, highlights,
                algorithm_name=algo_info['name'] + f" [{algo_info['complexity']}]",
                stats=stats,
                step_info=step_info
            )
            print(output)
            print(Colors.DIM + f"  步骤 #{step_count}  |  按 Ctrl+C 退出" + Colors.RESET)
            
            time.sleep(speed)
        
        # 最终状态展示
        clear_screen()
        final_output = renderer.render(
            arr, {'sorted': list(range(arr_size))},
            algorithm_name=algo_info['name'] + f" [{algo_info['complexity']}]",
            stats=stats,
            step_info='✅ 排序完成！'
        )
        print(final_output)
        print()
        print(Colors.GREEN + Colors.BOLD + "  🎉 排序完成！" + Colors.RESET)
        print(f"  总步骤数: {step_count}")
        print(f"  比较次数: {stats.comparisons}")
        print(f"  交换次数: {stats.swaps}")
        print(f"  总耗时: {stats.elapsed:.3f} 秒")
        print()
        print(Colors.DIM + "  按 Enter 键退出..." + Colors.RESET)
        input()
    
    except KeyboardInterrupt:
        pass
    finally:
        show_cursor()


# ============================================================
# 全部算法演示
# ============================================================
def demo_all(arr_size: int = 25, speed: float = 0.04, use_color: bool = True):
    """依次演示所有算法"""
    for algo_key in ALGORITHMS:
        print(f"\n  即将演示: {ALGORITHMS[algo_key]['name']}")
        print(Colors.DIM + "  按 Enter 开始，Ctrl+C 退出..." + Colors.RESET)
        try:
            input()
        except KeyboardInterrupt:
            return
        demo_algorithm(algo_key, arr_size, speed, use_color)


# ============================================================
# 命令行入口
# ============================================================
def main():
    parser = argparse.ArgumentParser(
        description='🎯 排序算法终端可视化器 - 在终端中用 ASCII 动画展示排序过程',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                          # 交互式选择算法
  %(prog)s -a quick -n 40           # 快速排序，40个元素
  %(prog)s -a bubble --speed 0.02   # 冒泡排序，快速动画
  %(prog)s --compare                # 对比所有算法
  %(prog)s --all                    # 依次演示所有算法
  %(prog)s --no-color               # 无颜色模式

可用算法:
  bubble    - 冒泡排序 O(n²)    最简单，适合教学
  selection - 选择排序 O(n²)    每次选最小
  insertion - 插入排序 O(n²)    像整理扑克牌
  merge     - 归并排序 O(nlogn) 分治法
  quick     - 快速排序 O(nlogn) 实践中最快
  heap      - 堆排序 O(nlogn)   原地排序
        """
    )
    
    parser.add_argument('-a', '--algorithm', 
                        choices=list(ALGORITHMS.keys()),
                        help='选择排序算法')
    parser.add_argument('-n', '--size', type=int, default=30,
                        help='数组大小 (默认: 30)')
    parser.add_argument('-s', '--speed', type=float, default=0.03,
                        help='动画速度，秒/帧 (默认: 0.03)')
    parser.add_argument('--compare', action='store_true',
                        help='对比模式：并排展示多个算法')
    parser.add_argument('--compare-with', nargs='+',
                        choices=list(ALGORITHMS.keys()),
                        help='指定对比的算法列表')
    parser.add_argument('--all', action='store_true',
                        help='依次演示所有算法')
    parser.add_argument('--no-color', action='store_true',
                        help='禁用颜色输出')
    parser.add_argument('--list', action='store_true',
                        help='列出所有可用算法')
    
    args = parser.parse_args()
    
    # 列出算法
    if args.list:
        print("\n🎯 可用排序算法:\n")
        for key, info in ALGORITHMS.items():
            print(f"  {key:<12} {info['name']:<30} {info['complexity']:<12} {info['desc']}")
        print()
        return
    
    use_color = not args.no_color and sys.stdout.isatty()
    
    # 对比模式
    if args.compare or args.compare_with:
        algos = args.compare_with or list(ALGORITHMS.keys())
        compare_algorithms(
            arr_size=min(args.size, 25),
            speed=args.speed,
            algos=algos,
            use_color=use_color
        )
        return
    
    # 全部演示
    if args.all:
        demo_all(arr_size=args.size, speed=args.speed, use_color=use_color)
        return
    
    # 单算法模式
    if args.algorithm:
        demo_algorithm(args.algorithm, args.size, args.speed, use_color)
        return
    
    # 交互式选择
    print()
    print(Colors.BOLD + Colors.CYAN + "  🎯 排序算法终端可视化器" + Colors.RESET)
    print(Colors.DIM + "  在终端中用 ASCII 动画展示排序算法的工作过程" + Colors.RESET)
    print()
    print("  可用算法:")
    print("  " + "─" * 50)
    for i, (key, info) in enumerate(ALGORITHMS.items(), 1):
        print(f"  {Colors.CYAN}{i}{Colors.RESET}. {key:<12} "
              f"{info['name']:<30} [{info['complexity']}]")
    print("  " + "─" * 50)
    print(f"  {Colors.YELLOW}c{Colors.RESET}. 对比所有算法")
    print(f"  {Colors.YELLOW}a{Colors.RESET}. 依次演示所有算法")
    print(f"  {Colors.YELLOW}q{Colors.RESET}. 退出")
    print()
    
    try:
        choice = input(f"  请选择 [1-{len(ALGORITHMS)}/c/a/q]: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return
    
    if choice == 'q':
        return
    elif choice == 'c':
        compare_algorithms(arr_size=20, speed=0.05, use_color=use_color)
    elif choice == 'a':
        demo_all(arr_size=25, speed=0.04, use_color=use_color)
    elif choice.isdigit() and 1 <= int(choice) <= len(ALGORITHMS):
        algo_key = list(ALGORITHMS.keys())[int(choice) - 1]
        demo_algorithm(algo_key, 30, 0.03, use_color)
    else:
        print("  无效选择")


if __name__ == '__main__':
    main()

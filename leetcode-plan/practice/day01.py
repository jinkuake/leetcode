"""Day 1（2026-12-15）：第 1、26 题。

使用方式
--------
1. 先只看题面与下面的示例，不打开 solution/ 里的题解。
2. 按 45 分钟时间盒：0–10 分钟写暴力思路，10–25 分钟优化，
   25–40 分钟写代码并跑边界，40–45 分钟记录。
3. 把两个方法里的 raise NotImplementedError 替换成你的实现。
4. 运行：python3 day01.py
   全部显示 PASS 后，再到 LeetCode 提交一次（本地用例不等于全部用例）。

卡点提示：先向我要“第 1 级提示”；仍然卡住再要第 2 级。
不要一次把三级提示都看完。
"""

from typing import List


class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        """1. 两数之和（简单，数组 / 哈希表）

        返回和为 target 的两个元素的下标，答案顺序不限。
        每种输入只会有一个有效答案；同一元素不能使用两次。

        示例：
            nums = [2, 7, 11, 15], target = 9  -> [0, 1]
            nums = [3, 2, 4], target = 6       -> [1, 2]
            nums = [3, 3], target = 6          -> [0, 1]

        边界自测：负数、target 为负、重复元素、答案在下标末尾。
        """
        # 先在这里写一句自然语言思路：
        # 暴力怎么做？优化时需要快速查到“哪个数”？
        raise NotImplementedError("先自己写；卡住了再要第 1 级提示")

    def removeDuplicates(self, nums: List[int]) -> int:
        """26. 删除有序数组中的重复项（简单，数组 / 双指针）

        nums 已按升序排列。原地删除重复项，使每个元素只出现一次，
        返回去重后的长度 k；nums 的前 k 个元素必须是去重后的结果。
        不要求考虑 k 之后的元素，也不能使用额外数组。

        示例：
            nums = [1, 1, 2]                    -> k=2, 前 2 项 [1, 2]
            nums = [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]
                                                -> k=5, 前 5 项 [0, 1, 2, 3, 4]

        边界自测：[]、[1]、[1,1,1]、全部不同、负数。
        """
        # 先想清楚：哪个指针表示“下一个应写入的位置”？
        raise NotImplementedError("先自己写；卡住了再要第 1 级提示")


# ── 本地自测：不需要修改下面的代码 ──────────────────────────
def _check_two_sum() -> None:
    cases = [
        ([2, 7, 11, 15], 9, [0, 1]),
        ([3, 2, 4], 6, [1, 2]),
        ([3, 3], 6, [0, 1]),
        ([-1, -2, -3, -4, -5], -8, [2, 4]),
        ([1, 5, 9, 13], 22, [2, 3]),
    ]
    for nums, target, expected in cases:
        got = Solution().twoSum(list(nums), target)
        assert got is not None and len(got) == 2, f"应返回两个下标，实际 {got}"
        assert got[0] != got[1], "同一个元素不能使用两次"
        assert nums[got[0]] + nums[got[1]] == target, (
            f"nums={nums}, target={target}, 返回={got}"
        )
        assert set(got) == set(expected), (
            f"nums={nums}, target={target}: 应返回下标 {expected}（顺序不限），实际 {got}"
        )
    print("PASS  1. 两数之和：5 组本地用例")


def _check_remove_duplicates() -> None:
    cases = [
        ([1, 1, 2], [1, 2]),
        ([0, 0, 1, 1, 1, 2, 2, 3, 3, 4], [0, 1, 2, 3, 4]),
        ([], []),
        ([1], [1]),
        ([1, 1, 1], [1]),
        ([-3, -3, -2, 0, 0], [-3, -2, 0]),
        ([1, 2, 3], [1, 2, 3]),
    ]
    for nums, expected in cases:
        arr = list(nums)
        k = Solution().removeDuplicates(arr)
        assert k == len(expected), f"nums={nums}: k 应为 {len(expected)}，实际 {k}"
        assert arr[:k] == expected, f"nums={nums}: 前 k 项应为 {expected}，实际 {arr[:k]}"
    print("PASS  26. 删除有序数组中的重复项：7 组本地用例")


def main() -> None:
    for name, checker in [
        ("1. 两数之和", _check_two_sum),
        ("26. 删除有序数组中的重复项", _check_remove_duplicates),
    ]:
        try:
            checker()
        except NotImplementedError:
            print(f"TODO  {name}：还没写实现（先自己动手，别急着看题解）")
        except AssertionError as exc:
            print(f"FAIL  {name}：{exc}")
        except Exception as exc:  # 让初学者看到完整异常，而不是被测试器吞掉
            print(f"ERROR {name}：{type(exc).__name__}: {exc}")
            raise


if __name__ == "__main__":
    main()

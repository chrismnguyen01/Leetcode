# Binary Search

## Description

Binary Search is an efficient searching algorithm used to find a target value in a **sorted array** by repeatedly dividing the search space in half.

The algorithm maintains two pointers, `left` and `right`, representing the current search boundaries. It calculates the middle index and compares the middle element with the target.

- If the middle element equals the target, return its index.
- If the middle element is greater than the target, search the left half.
- If the middle element is smaller than the target, search the right half.

This process continues until the target is found or the search space becomes empty.

Binary Search reduces the search space by half with each iteration, making it significantly faster than linear search.

## Time & Space Complexity

- **Time Complexity:** O(log n)
- **Space Complexity:** O(1) for iterative implementation.

## Shell Code

```python
class Solution:
    def search(self, nums: list[int], target: int) -> int:
        left = 0
        right = len(nums) - 1

        while left <= right:
            mid = (left + right) // 2

            if nums[mid] == target:
                return mid
            elif nums[mid] > target:
                right = mid - 1
            else:
                left = mid + 1

        return -1
// @lc app=leetcode.cn id=34 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 34. 在排序数组中查找元素的第一个和最后一个位置
// https://leetcode.cn/problems/find-first-and-last-position-of-element-in-sorted-array/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(log n)，空间 O(1)（equal_range = lower_bound + upper_bound；最后一个位置是 upper_bound - 1）

class Solution {
public:
    vector<int> searchRange(vector<int>& nums, int target) {
        // 使用库函数
        auto range = equal_range(nums.begin(), nums.end(), target);
        if (range.first == range.second) {
            return {-1, -1};
        }
        return {int(range.first - nums.begin()), int(range.second - nums.begin() - 1)};


        // // 手搓
        // int n = nums.size();
        // // 先找第一个大于等于target的数
        // int l = 0, r = n - 1;
        // while (l <= r) {
        //     int mid = (l + r) / 2;
        //     if (nums[mid] >= target) {
        //         r = mid - 1;
        //     }
        //     else {
        //         l = mid + 1;
        //     }
        // }
        // if (l >= n || nums[l] != target) return {-1, -1};
        // int first = l;
        // // 再找第一个大于target的数
        // l = 0, r = n - 1;
        // while (l <= r) {
        //     int mid = (l + r) / 2;
        //     if (nums[mid] <= target) {
        //         l = mid + 1;
        //     }
        //     else {
        //         r = mid - 1;
        //     }
        // }
        // return {first, r};

        
    }
};

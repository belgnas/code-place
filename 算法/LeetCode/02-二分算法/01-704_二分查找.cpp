// @lc app=leetcode.cn id=704 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 704. 二分查找
// https://leetcode.cn/problems/binary-search/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(log n)，空间 O(1)（闭区间二分；lower_bound 版需校验 it != end 且 *it == target）

class Solution {
public:
    int search(vector<int>& nums, int target) {
        // 使用库函数
        // 核心就是：lower_bound 找到第一个 >= target 的位置后，还必须确认这个位置上的值真的等于 target。
        auto it = lower_bound(nums.begin(), nums.end(), target);
        return (it != nums.end() && *it == target) ? it - nums.begin() : -1;
        
        // 手搓
        // int l = 0, r = nums.size() - 1;
        // while(l <= r){
        //     int mid = (l + r) / 2;
        //     if(nums[mid] == target) return mid;
        //     else if(nums[mid] < target) l = mid + 1;
        //     else r = mid - 1;
        // }
        // return -1;
    }
};

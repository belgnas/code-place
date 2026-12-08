// @lc app=leetcode.cn id=2529 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 2529. 正整数和负整数的最大计数
// https://leetcode.cn/problems/maximum-count-of-positive-integer-and-negative-integer/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(log n)，空间 O(1)（负数个数 = lower_bound(0)；正数个数 = end - upper_bound(0)）

class Solution {
public:
    int maximumCount(vector<int>& nums) {
        // 使用库函数
        // 第一个 >= 0 的位置，下标就是负数个数
        int neg = lower_bound(nums.begin(), nums.end(), 0) - nums.begin();
        // 第一个 > 0 的位置，n - 该下标 就是正数个数
        int pos = nums.end() - upper_bound(nums.begin(), nums.end(), 0);
        return max(neg, pos);

        // // 手搓
        // int n = nums.size();

        // // 找第一个 >= 0 的位置，该位置之前都是负数
        // int l = 0, r = n;
        // while (l < r) {
        //     int mid = l + (r - l) / 2;
        //     if (nums[mid] >= 0) r = mid;
        //     else l = mid + 1;
        // }
        // int neg = l;  // 负数个数

        // // 找第一个 > 0 的位置，该位置及之后都是正数
        // l = 0, r = n;
        // while (l < r) {
        //     int mid = l + (r - l) / 2;
        //     if (nums[mid] > 0) r = mid;
        //     else l = mid + 1;
        // }
        // int pos = n - l;  // 正数个数

        // return max(neg, pos);
    }
};

// @lc app=leetcode.cn id=2563 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 2563. 统计公平数对的数目
// https://leetcode.cn/problems/count-the-number-of-fair-pairs/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n log n)，空间 O(1) 额外（排序 + 区间计数 upper_bound(R) - lower_bound(L)）

class Solution {
public:
    long long countFairPairs(vector<int>& nums, int lower, int upper) {
        int n = nums.size();
        sort(nums.begin(), nums.end());
        long long ans = 0;
        for (int i = 0; i < n; ++i) {
            // 共有两种情况：
            // 左点i为nums[i]：这个时候右点j为要小于等于upper - nums[i]的数
            // 右点j为nums[i]：这个时候左点i为要大于等于lower - nums[i]的数
            // l指向第一个大于等于lower - nums[i]的数
            // r指向第一个大于upper - nums[i]的数
            // 注：查找范围为i+1到n-1，以避免i和j相等的情况
            int l = lower_bound(nums.begin() + i + 1, nums.end(), lower - nums[i]) - nums.begin();
            int r = upper_bound(nums.begin() + i + 1, nums.end(), upper - nums[i]) - nums.begin();
            
            ans += r - l;
        }
        return ans;
    }
};

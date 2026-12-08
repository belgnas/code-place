// @lc app=leetcode.cn id=713 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 713. 乘积小于 K 的子数组
// https://leetcode.cn/problems/subarray-product-less-than-k/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n)，空间 O(1)（求个数·越短越合法：ans += r-l+1）

class Solution {
public:
    int numSubarrayProductLessThanK(vector<int>& nums, int k) {
        int n = nums.size();
        int ans = 0;
        int sum = 1;
        int l = 0, r = 0;
        while (r < n) {
            sum *= nums[r];
            while (sum >= k && l <= r) {
                sum /= nums[l];
                l++;
            }
            // 如果当前窗口内处于于k以下，那么窗口内的所有子数组都满足乘积小于k
            // 这里加的相当于是右端点为r的所有子数组
            ans += r - l + 1;
            r++;
        }
        
        return ans;
    }
};

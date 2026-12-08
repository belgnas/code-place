// @lc app=leetcode.cn id=643 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 643. 子数组最大平均数 I
// https://leetcode.cn/problems/maximum-average-subarray-i/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n)，空间 O(1)

class Solution {
public:
    double findMaxAverage(vector<int>& nums, int k) {
        int sum = 0;
        for(int i = 0; i < k; ++i) {
            sum += nums[i];
        }
        int max_sum = sum;
        int max_start = 0;
        int max_end = k - 1;
        for (int i = k; i < nums.size(); ++i) {
            sum += nums[i] - nums[i - k];
            if (sum > max_sum) {
                max_sum = sum;
                max_start = i - k + 1;
                max_end = i;
            }
        }

        return (double)max_sum / k;
    }
};
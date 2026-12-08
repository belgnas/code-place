// @lc app=leetcode.cn id=1658 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 1658. 将 x 减到 0 的最小操作数
// https://leetcode.cn/problems/minimum-operations-to-reduce-x-to-zero/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n)，空间 O(1)（正难则反：转化为求「和为 total-x 的最长子数组」）

class Solution {
public:
    int minOperations(vector<int>& nums, int x) {
        int n = nums.size();
        int total = 0;
        for (int num : nums) total += num;
        
        int target = total - x;
        if (target < 0) return -1;
        if (target == 0) return n; // 需要移除所有元素
        
        int left = 0, sum = 0, maxLen = -1;
        for (int right = 0; right < n; ++right) {
            sum += nums[right];
            while (sum > target && left <= right) {
                sum -= nums[left];
                left++;
            }
            if (sum == target) {
                maxLen = max(maxLen, right - left + 1);
            }
        }
        
        return maxLen == -1 ? -1 : n - maxLen;
    }
};

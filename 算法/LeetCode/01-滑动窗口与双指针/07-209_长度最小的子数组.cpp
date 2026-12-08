// @lc app=leetcode.cn id=209 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 209. 长度最小的子数组
// https://leetcode.cn/problems/minimum-size-subarray-sum/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n)，空间 O(1)（求最短：缩窗条件 sum >= target）

class Solution {
public:
    int minSubArrayLen(int target, vector<int>& nums) {
        int l = 0, r = 0;
        int sum = 0;
        int ans = INT_MAX;
        while (r < nums.size()) {
            sum += nums[r];
            while (sum >= target) {
                ans = min(ans, r - l + 1);
                sum -= nums[l];
                l++;
            }
            r++;
        }

        return ans == INT_MAX ? 0 : ans;
    }
};

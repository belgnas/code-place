// @lc app=leetcode.cn id=2302 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 2302. 统计得分小于 K 的子数组数目
// https://leetcode.cn/problems/count-subarrays-with-score-less-than-k/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n)，空间 O(1)（注意得分要用 long long：和×长度可达 1e10）

class Solution {
public:
    long long countSubarrays(vector<int>& nums, long long k) {
        int n = nums.size();

        long long ans = 0;
        int l = 0, r = 0;
        long long window = 0;
        while (r < n) {
            window += nums[r];
            // 这里l永远指向窗口的第一个元素
            // r指向窗口的最后一个元素的后一个位置
            r++;
            while (l <= r && window * (r - l) >= k) {
                window -= nums[l];
                l++;
            }

            if (l <= r) {
                ans += r - l;
            }
        }

        return ans;
    }
};

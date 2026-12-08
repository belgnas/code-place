// @lc app=leetcode.cn id=1004 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 1004. 最大连续 1 的个数 III
// https://leetcode.cn/problems/max-consecutive-ones-iii/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n)，空间 O(1)（只用 now_len/k 两个量表达窗口）

class Solution {
public:
    int longestOnes(vector<int>& nums, int k) {
        int n = nums.size();
        int ans = 0;
        int now_len = 0;
        for (int i = 0; i < n; i++) {
            if (nums[i] == 1) {
                now_len++;
            }
            if (nums[i] == 0) {
                if (k > 0) {
                    k--;
                    now_len++;
                }
                else {
                    while (nums[i - now_len] != 0) {
                        now_len--;
                    }
                }
            }

            ans = max(ans, now_len);
        }

        return ans;
    }
};

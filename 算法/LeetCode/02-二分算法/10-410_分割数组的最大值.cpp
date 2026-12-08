// @lc app=leetcode.cn id=410 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 410. 分割数组的最大值
// https://leetcode.cn/problems/split-array-largest-sum/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n log(sum))，空间 O(1)（二分答案 + 贪心 check；下界 max(nums)，上界 sum(nums)）

class Solution {
public:
    int splitArray(vector<int>& nums, int k) {
        // 二分
        int n = nums.size();
        int l = 0, r = 0;
        for(int i = 0; i < n; ++i){
            l = max(l, nums[i]);
            r += nums[i];
        }
        while(l < r){
            int mid = (l + r) >> 1;
            int cnt = 1, sum = 0; // 记录当前子数组个数和当前子数组和

            // 给你一个数字 X,你能否判断"这个数组能不能切成 ≤ k 段,使得每段的和都 ≤ X"
            for(int i = 0; i < n; ++i){
                if(sum + nums[i] > mid){
                    ++cnt;
                    sum = nums[i];
                }
                else{
                    sum += nums[i];
                }
            }

            if(cnt > k){
                l = mid + 1;
            }
            else{
                r = mid;
            }
        }
        return l;

        // 动态规划
        // int n = nums.size();
        // vector<vector<int>> dp(n+1, vector<int>(k+1, INT_MAX));
        // dp[0][0] = 0;
        // for(int i = 1; i <= n; ++i){
        //     for(int j = 1; j <= k; ++j){
        //         int sum = 0;
        //         for(int m = i; m >= 1; --m){
        //             sum += nums[m-1];
        //             dp[i][j] = min(dp[i][j], max(dp[m-1][j-1], sum));
        //         }
        //     }
        // }
        // return dp[n][k];
    }
};

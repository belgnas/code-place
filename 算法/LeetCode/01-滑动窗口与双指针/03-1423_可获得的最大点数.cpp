// @lc app=leetcode.cn id=1423 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 1423. 可获得的最大点数
// https://leetcode.cn/problems/maximum-points-you-can-obtain-from-cards/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n)（算首窗 O(k) + 滑 k 步，k ≤ n），空间 O(1)

class Solution {
public:
    int maxScore(vector<int>& cardPoints, int k) {
        int n = cardPoints.size();
        int sum = 0;
        int l = 0, r = k;
        for (int i = l; i < r; ++i) {
            sum += cardPoints[i];
        }
        int max_sum = sum;
        for (int i = 0; i < k; ++i) {
            // ######&&&&&&
            sum -= cardPoints[k - 1 - i];
            sum += cardPoints[n - 1 - i];
            max_sum = max(sum, max_sum);
        }
        
        return max_sum;
    }
};

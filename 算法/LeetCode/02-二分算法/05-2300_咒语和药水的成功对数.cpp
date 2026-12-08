// @lc app=leetcode.cn id=2300 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 2300. 咒语和药水的成功对数
// https://leetcode.cn/problems/successful-pairs-of-spells-and-potions/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O((n+m) log m)，空间 O(n)（排序 + 对每个咒语二分第一个满足的位置；1LL 防乘法溢出）

class Solution {
public:
    vector<int> successfulPairs(vector<int>& spells, vector<int>& potions, long long success) {
        int n = spells.size(), m = potions.size();
        vector<int> res(n, 0);
        // 给药水排序
        sort(potions.begin(), potions.end());
        for (int i = 0; i < n; ++i) {
            int l = 0, r = m;
            while (l < r) {
                int mid = (l + r) >> 1;
                if (1LL * spells[i] * potions[mid] >= success) {
                    r = mid;
                }
                else {
                    l = mid + 1;
                }
            }
            res[i] = m - l;
        }

        return res;
    }
};

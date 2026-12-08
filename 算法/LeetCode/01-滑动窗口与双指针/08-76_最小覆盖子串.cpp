// @lc app=leetcode.cn id=76 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 76. 最小覆盖子串
// https://leetcode.cn/problems/minimum-window-substring/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n)，空间 O(|Σ|)（|Σ| 为字符集大小，本题 52）

class Solution {
public:
    string minWindow(string s, string t) {
        int l = 0, r = 0;
        int ans_l = 0, ans_r = INT_MAX;
        unordered_map<char, int> need, window;
        for(auto c : t) {
            need[c]++;
        }
        int valid = 0; // valid表示窗口中满足need条件的字符个数
        while(r < s.size()) {
            char c = s[r];
            r++;
            if (need.count(c)) {
                window[c]++;
                if (window[c] == need[c]) {
                    // 一个字符达到要求
                    valid++;
                }
            }
            while (valid == need.size()) {
                // 如果找到了一个更小的覆盖子串，就更新它
                if (r - l < ans_r - ans_l) {
                    ans_l = l;
                    ans_r = r;
                }

                // 左端点开始收缩窗口
                char d = s[l];
                l++;
                // 如果收缩前左端点的字符在need中，收缩窗口后，valid需要减一
                if (need.count(d)) {
                    if (window[d] == need[d]) {
                        valid--;
                    }
                    window[d]--;
                }
            }
        }

        return ans_r == INT_MAX ? "" : s.substr(ans_l, ans_r - ans_l);
    }
};

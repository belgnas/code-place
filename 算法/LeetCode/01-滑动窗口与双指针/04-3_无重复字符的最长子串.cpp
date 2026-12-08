// @lc app=leetcode.cn id=3 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 3. 无重复字符的最长子串
// https://leetcode.cn/problems/longest-substring-without-repeating-characters/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n)，空间 O(min(n, 128))（哈希表最多存字符集大小个键）

class Solution {
public:
    int lengthOfLongestSubstring(string s) {
        int n = s.size();
        unordered_map<char, int> m; // 字符 -> 最近一次出现的下标
        int res = 0, left = 0;
        for (int i = 0; i < n; ++i) {
            // 如果当前字符出现过，且上次出现的位置在窗口内
            if (m.find(s[i]) != m.end() && m[s[i]] >= left) {
                left = m[s[i]] + 1;
            }
            m[s[i]] = i; // 更新当前字符的最新位置
            res = max(res, i - left + 1); // 更新最大长度
        }
        return res;
    }
};

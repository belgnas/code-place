// @lc app=leetcode.cn id=1456 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 1456. 定长子串中元音的最大数目
// 链接：https://leetcode.cn/problems/maximum-number-of-vowels-in-a-substring-of-given-length/
// 题单：灵神题单-滑动窗口与双指针 §1.1 基础（难度分 1263）
// 复杂度：时间 O(n)，空间 O(1)
//
// 本文件保存的是**我自己的第一版写法**（2026-09-16 一刷），只修正了两个问题：
//   1. 越界：`i <= s.size()` 改成 `i < n`（原写法 i == s.size() 时 s[i] 越界）
//   2. 删除了三处调试用的 cout（提交/面试前必须删）
// 结构、变量名（temp/ans）、加减顺序都保留原样。改进版见同目录的 .md 题解。
class Solution
{
public:
    int maxVowels(string s, int k)
    {

        int temp = 0;
        for (int i = 0; i < k; i++)
        {
            if (s[i] == 'a' || s[i] == 'e' || s[i] == 'i' || s[i] == 'o' || s[i] == 'u')
            {
                temp++;
            }
        }
        int ans = temp;
        for (int i = k; i < (int)s.size(); i++)
        {
            if (s[i] == 'a' || s[i] == 'e' || s[i] == 'i' || s[i] == 'o' || s[i] == 'u')
            {
                temp++;
            }
            if (s[i - k] == 'a' || s[i - k] == 'e' || s[i - k] == 'i' || s[i - k] == 'o' || s[i - k] == 'u')
            {
                temp--;
            }
            ans = max(temp, ans);
        }

        return ans;
    }
};

// ============================================================================
// 改进版（仅供对照，二刷时以这个为标准写法）
// 改动：元音判断抽成 lambda；加减顺序改成「先移出、再移入」；先取 n 避免
//       int 与 size_t 的有符号/无符号比较。
// ============================================================================
/*
class Solution
{
public:
    int maxVowels(string s, int k)
    {
        auto isVowel = [](char c)
        {
            return c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u';
        };

        const int n = s.size();

        int window = 0;
        for (int i = 0; i < k; i++)
        {
            window += isVowel(s[i]);
        }

        int ans = window;
        for (int i = k; i < n; i++)
        {
            window -= isVowel(s[i - k]); // 先移出左端点
            window += isVowel(s[i]);     // 再移入右端点
            ans = max(ans, window);
        }
        return ans;
    }
};
*/

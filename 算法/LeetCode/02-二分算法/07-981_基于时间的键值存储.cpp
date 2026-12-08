// @lc app=leetcode.cn id=981 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 981. 基于时间的键值存储
// https://leetcode.cn/problems/time-based-key-value-store/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：set O(1) 均摊，get O(log n)，空间 O(总 set 次数)（只比 first 的手写二分，避开 pair 字典序）

class TimeMap {
private:
    unordered_map<string, vector<pair<int, string>>> data;

public:
    TimeMap() {
        
    }
    
    void set(string key, string value, int timestamp) {
        data[key].push_back({timestamp, value});
    }
    
    string get(string key, int timestamp) {
        auto it = data.find(key);
        if (it == data.end()) {
            return "";
        }

        // it->second = (*it).second → map 的值,也就是那个 vector
        const vector<pair<int, string>>& vec = it->second;
        
        int lo = 0, hi = (int)vec.size() - 1, ans = -1;
        while (lo <= hi) {
            int mid = lo + (hi - lo) / 2;
            if (vec[mid].first <= timestamp) {   // 满足 → 记录并往右找更大的
                ans = mid;
                lo = mid + 1;
            }
            else {
                hi = mid - 1;
            }
        }
        return ans == -1 ? "" : vec[ans].second;
    }
};

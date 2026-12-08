// @lc app=leetcode.cn id=2187 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 2187. 完成旅途的最少时间
// https://leetcode.cn/problems/minimum-time-to-complete-trips/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n log(min(time)*totalTrips))，空间 O(1)（二分答案；上界用 1LL 防乘法溢出）

class Solution {
public:
    bool check(vector<int>& time, int totalTrips, long long mid){
        long long cnt = 0;
        for(auto t : time){
            cnt += mid / t;
        }
        return cnt >= totalTrips;
    }

    long long minimumTime(vector<int>& time, int totalTrips) {
        int n = time.size();
        long long l = 1;
        // 这里必须用1LL，将乘法强制在long long里面运算，否则默认int会溢出
        long long r = 1LL * (*min_element(time.begin(), time.end())) * totalTrips;
        while(l < r){
            long long mid = (l + r) >> 1;
            if(check(time, totalTrips, mid)){
                r = mid;
            }
            else{ 
                l = mid + 1;
            }
        }

        return l;
    }
};

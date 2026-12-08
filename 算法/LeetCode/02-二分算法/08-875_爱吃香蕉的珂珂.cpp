// @lc app=leetcode.cn id=875 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 875. 爱吃香蕉的珂珂
// https://leetcode.cn/problems/koko-eating-bananas/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(n log(max(piles)))，空间 O(1)（二分答案求最小；check 用上取整 (x+k-1)/k）

class Solution {
public:
    bool check(vector<int>& piles, int mid, int h){
        int time = 0;
        for(int i = 0; i < piles.size(); i++){
            time += (piles[i] + mid - 1) / mid;
        }
        return time <= h;
    }

    int minEatingSpeed(vector<int>& piles, int h) {
        int n = piles.size();
        int left = 1, right = *max_element(piles.begin(), piles.end());
        while(left < right){
            int mid = left + (right - left) / 2;
            if(check(piles, mid, h)){
                right = mid;
            }
            else{
                left = mid + 1;
            }
        }
        return left;
    }
};

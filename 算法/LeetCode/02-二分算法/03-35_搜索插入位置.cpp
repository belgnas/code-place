// @lc app=leetcode.cn id=35 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 35. 搜索插入位置
// https://leetcode.cn/problems/search-insert-position/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O(log n)，空间 O(1)（循环结束时 l 即第一个 >= target 的位置 = 插入点）

class Solution {
public:
    int searchInsert(vector<int>& nums, int target) {
        // // 使用库函数
        // auto it = lower_bound(nums.begin(), nums.end(), target);
        // return it - nums.begin();

        // 手搓
        int n = nums.size();
        int l = 0, r = n - 1;
        while(l <= r){
            int mid = l + (r - l) / 2;
            if(nums[mid] == target) return mid;
            else if(nums[mid] < target) l = mid + 1;
            else r = mid - 1;
        }
        return l;
    }
};

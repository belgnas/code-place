// @lc app=leetcode.cn id=206 lang=cpp
// @lcpr-template-start
// @lcpr-template-end
// 206. 反转链表
// https://leetcode.cn/problems/reverse-linked-list/
// 题单：灵神题单（复健路线，见 算法/LeetCode/刷题顺序清单.md）
// 复杂度：时间 O( )，空间 O( )

class Solution {
public:
/**
 * 反转单链表
 * @param head 链表的头节点指针
 * @return 反转后的链表头节点指针
 */
    ListNode* reverseList(ListNode* head) {
        
    // 递归终止条件：当前节点为空或只有一个节点（即没有下一个节点）
        if(!head || !head->next) return head;
    // 递归反转链表，并获取反转后的新头节点
        ListNode* p = reverseList(head->next);
    // 将当前节点的下一个节点的next指针指向当前节点，实现反转
        head->next->next = head;
    // 将当前节点的next指针置为nullptr，断开原链表连接
        head->next = nullptr;
    // 返回反转后的链表头节点
        return p;
    }
};

class Solution {
public:
/**
 * 反转单链表
 * @param head 链表的头节点指针
 * @return 反转后的链表头节点指针
 */
    ListNode* reverseList(ListNode* head) {
        if ()
    }
};

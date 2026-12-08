// 力扣（LeetCode）专用 C++ 模板
// 说明：以仓库根目录 c++/template.cpp 的竞赛模板为底，去掉输入输出部分，
//       只保留力扣需要的头文件、常用宏与工具函数（力扣提交时用 class Solution 补全即可）。
//       注意：力扣提交框里不需要 using namespace std; 也可以保留（力扣支持）。
#include <bits/stdc++.h> // 力扣支持万能头，本地 VS Code 用 g++ 也能编译
using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
// #define int long long
#define endl '\n'
typedef pair<int, int> PII;
typedef long long ll;

const int INF = INT_MAX;
const long long LLNF = LLONG_MAX;
const int MOD = 1e9 + 7;

// 常用小工具：取模快速幂
ll fast_pow(ll a, ll b, ll mod) // a ^ b % mod
{
    ll res = 1 % mod;
    while (b)
    {
        if (b & 1)
            res = res * a % mod;
        a = a * a % mod;
        b >>= 1;
    }
    return res;
}

// 常用小工具：gcd / lcm（C++17 起 std::gcd/std::lcm 可直接用，这里保留手写版）
int gcd(int a, int b)
{
    while (b != 0)
    {
        int temp = b;
        b = a % b;
        a = temp;
    }
    return a;
}

int lcm(int a, int b)
{
    if (a == 0 || b == 0)
        return 0;
    return a / gcd(a, b) * b; // 先除后乘防止溢出
}

// ============================ 从这里开始写题解 ============================
class Solution
{
public:
    
};

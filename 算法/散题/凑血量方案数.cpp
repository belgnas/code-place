#include <iostream> // cin, cout, cerr - 标准输入输出流

using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
#define endl '\n'

const int MOD = 1e9 + 7;
const int N = 100010;

int dp[N]; // dp[j] 表示凑出恰好 j 点伤害的方案数

signed main()
{
    IOS;

    int n;
    cin >> n;

    int v[3] = {3, 4, 7}; // 三种攻击牌的伤害

    dp[0] = 1; // 凑 0 点：什么都不出，算 1 种方案

    // 完全背包求方案数：物品在外层、容量在内层，得到的是组合数（顺序不同算同一种）
    for (int k = 0; k < 3; k++)
    {
        for (int j = v[k]; j <= n; j++)
        {
            dp[j] = (dp[j] + dp[j - v[k]]) % MOD;
        }
    }

    cout << dp[n] << endl;

    return 0;
}

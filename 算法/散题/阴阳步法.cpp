#include <iostream> // cin, cout, cerr - 标准输入输出流
#include <vector>   // vector - 动态数组（向量）

using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
#define int long long
#define endl '\n'

const int mod = 1e9 + 7;

signed main()
{
    IOS;

    int n;
    cin >> n;

    // dp[i][1] 末尾是阳步，dp[i][2] 末尾是阴步
    // sum 是 dp 的隔项前缀和：sum[i] = dp[i] + sum[i - 2]
    vector<vector<int>> dp(n + 3, vector<int>(3, 0));
    vector<vector<int>> sum(n + 3, vector<int>(3, 0));

    dp[0][2] = 1;
    dp[1][2] = 2;
    dp[2][2] = 3;
    dp[1][1] = 2;
    dp[2][1] = 2;

    for (int i = 1; i <= 2; i++)
    {
        sum[i][1] = dp[i][1];
        sum[i][2] = dp[i][2];
    }

    for (int i = 3; i <= n; i++)
    {
        dp[i][1] = sum[i - 1][2];
        if (i % 2 == 0)
        {
            dp[i][2]++;
        }
        else
        {
            dp[i][1] += 2;
        }
        dp[i][2] = dp[i][2] + sum[i - 2][1] + dp[i][1];

        sum[i][1] = dp[i][1] + sum[i - 2][1];
        sum[i][2] = dp[i][2] + sum[i - 2][2];

        dp[i][1] %= mod;
        dp[i][2] %= mod;
        sum[i][1] %= mod;
        sum[i][2] %= mod;
    }

    cout << dp[n][2] % mod << endl;

    return 0;
}

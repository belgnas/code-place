#include <bits/stdc++.h>
using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
#define endl '\n'

const int MOD = 998244353;

signed main()
{
    IOS;

    int T;
    cin >> T;
    while (T -- )
    {
        int n;
        string s;
        cin >> n >> s;

        // dp[匹配 ")((" 的进度][括号余额][子序列长度]
        vector<vector<vector<int>>> dp(
            4, vector<vector<int>>(n + 1, vector<int>(n + 1, 0))
        );
        dp[0][0][0] = 1;
        for (int i = 0; i < n; i ++ )
        {
            auto ndp = dp;
            int add = s[i] == '(' ? 1 : -1;
            for (int bal = 0; bal < n; bal ++ )
            {
                for (int len = 0; len < n; len ++ )
                {
                    if (bal + add < 0)
                    {
                        continue;
                    }
                    for (int ii = 0; ii < 4; ii ++ )
                    {
                        int ni = ii;
                        if (ii == 0 and s[i] == ')')
                        {
                            ni ++ ;
                        }
                        if ((ii == 1 or ii == 2) and s[i] == '(')
                        {
                            ni ++ ;
                        }

                        int &value = ndp[ni][bal + add][len + 1];
                        value += dp[ii][bal][len];
                        if (value >= MOD)
                        {
                            value -= MOD;
                        }
                    }
                }
            }
            swap(dp, ndp);
        }

        long long ans = 0;
        for (int i = 2; i <= n; i ++ )
        {
            ans = (ans + 1LL * dp[3][0][i] * (i - 2)) % MOD;
        }

        cout << ans << endl;
    }

    return 0;
}

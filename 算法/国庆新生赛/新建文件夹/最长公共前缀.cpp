#include <bits/stdc++.h>
using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
#define endl '\n'

const int N = 5e5 + 5;

int son[N][26], cnt[N], dep[N], f[N];

signed main()
{
    IOS;

    int n;
    cin >> n;

    int tot = 0;
    long long ans = 0;
    for (int i = 1; i <= n; i ++ )
    {
        string s;
        cin >> s;

        int u = 0;
        ans += i;
        for (char c : s)
        {
            int &v = son[u][c - 'a'];
            if (!v)
            {
                v = ++ tot;
                dep[v] = dep[u] + 1;
            }
            u = v;
            cnt[u] ++ ;
            if (u and dep[u] > f[cnt[u]])
            {
                ans -= (f[cnt[u]] ^ cnt[u]);
                ans += (dep[u] ^ cnt[u]);
                f[cnt[u]] = dep[u];
            }
        }

        cout << ans << endl;
    }

    return 0;
}

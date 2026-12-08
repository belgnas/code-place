#include <bits/stdc++.h>
using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
#define endl '\n'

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

        vector<int> nx(n + 1, n + 1), suf(n + 1, 0);
        for (int i = n - 1; i >= 0; i -- )
        {
            if (s[i] == '(')
            {
                nx[i] = i;
            }
            else
            {
                nx[i] = nx[i + 1];
            }
            if (s[i] == '(')
            {
                suf[i] ++ ;
            }
            suf[i] += suf[i + 1];
        }

        int ans = -1;
        for (int i = 0; i < n; i ++ )
        {
            if (s[i] == ')' and nx[i] <= n)
            {
                int ig = nx[i] - i;
                if (suf[nx[i] + 1] >= ig)
                {
                    ans = max(ans, n - 2 * ig);
                }
            }
        }

        cout << ans << endl;
    }

    return 0;
}

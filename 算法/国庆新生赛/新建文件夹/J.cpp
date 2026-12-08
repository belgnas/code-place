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
        long long n, m, k;
        cin >> n >> m >> k;

        // 利用对称性，让左侧不短于右侧。
        if (k - 1 < n - k)
        {
            k = n + 1 - k;
        }

        long long a = 0, b = 0;
        while (true)
        {
            bool changed = false;
            // 优先扩展较短的右侧，再扩展左侧。
            if (b < n - k and a + (b + 1) + max(a, b + 1) - 1 <= m)
            {
                b ++ ;
                changed = true;
            }
            if (a < k - 1 and (a + 1) + b + max(a + 1, b) - 1 <= m)
            {
                a ++ ;
                changed = true;
            }
            if (!changed)
            {
                break;
            }
        }

        cout << a + b + 1 << endl;
    }

    return 0;
}

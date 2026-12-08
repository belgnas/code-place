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
        cin >> n;

        int ones = 0;
        bool has_large = false;
        for (int i = 0; i < n; i ++ )
        {
            int a;
            cin >> a;
            if (a == 1)
            {
                ones ++ ;
            }
            else
            {
                has_large = true;
            }
        }

        // 先消耗单颗子弹的弹夹；若还存在其他弹夹，下一个操作的玩家必胜。
        int moves = ones + (has_large ? 1 : 0);
        cout << (moves % 2 == 1 ? "Deepseek" : "Doubao") << endl;
    }

    return 0;
}

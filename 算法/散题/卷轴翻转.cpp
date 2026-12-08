#include <iostream> // cin, cout, cerr - 标准输入输出流
#include <algorithm>// sort, min, max, reverse - 常用算法

using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
#define endl '\n'

int a[2005];

signed main()
{
    IOS;

    int n, k;
    cin >> n >> k;

    for (int i = 1; i <= n; i++)
    {
        a[i] = i;
    }

    // 每次咒语翻转区间 [l, r]（闭区间，1-based）
    // n, k <= 2000，总复杂度 O(nk) <= 4e6，直接模拟即可
    while (k--)
    {
        int l, r;
        cin >> l >> r;
        reverse(a + l, a + r + 1);
    }

    for (int i = 1; i <= n; i++)
    {
        cout << a[i] << " \n"[i == n];
    }

    return 0;
}

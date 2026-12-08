#include <iostream> // cin, cout, cerr - 标准输入输出流
#include <algorithm>// sort, min, max, reverse - 常用算法

using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
#define endl '\n'

signed main()
{
    IOS;

    long long h, u, d;
    cin >> h >> u >> d;

    if (h <= u) // 第 1 天白天就能爬出去
    {
        cout << 1 << endl;
        return 0;
    }

    long long p = u - d;                  // 每天净上升
    long long days = (h - u + p - 1) / p + 1; // (n - 1) * p + u >= h，向上取整再加第 1 天

    cout << days << endl;

    return 0;
}

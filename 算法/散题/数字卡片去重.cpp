#include <iostream> // cin, cout, cerr - 标准输入输出流
#include <set>      // set, multiset - 集合

using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
#define endl '\n'

signed main()
{
    IOS;

    int n;
    cin >> n;

    set<int> s; // set 自动去重 + 升序排列
    for (int i = 0; i < n; i++)
    {
        int x;
        cin >> x;
        s.insert(x);
    }

    cout << s.size() << endl;

    for (auto it = s.begin(); it != s.end(); it++)
    {
        cout << *it << " ";
    }
    cout << endl;

    return 0;
}

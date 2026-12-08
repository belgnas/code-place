#include <iostream> // cin, cout, cerr - 标准输入输出流
#include <algorithm>// sort, min, max, reverse - 常用算法
#include <utility>  // pair, make_pair - 对（序偶）
#include <vector>   // vector - 动态数组（向量）

using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
#define endl '\n'
typedef pair<int, int> PII;

// 区间调度：按右端点排序，能接上就选（端点相接不算冲突）
bool cmp(PII a, PII b)
{
    return a.second < b.second;
}

signed main()
{
    IOS;

    int n;
    cin >> n;

    vector<PII> a(n);
    for (int i = 0; i < n; i++)
    {
        cin >> a[i].first >> a[i].second;
    }

    sort(a.begin(), a.end(), cmp);

    int ans = 0, last = 0; // last 是上一个选中活动的结束时刻，S_i >= 1 所以初值 0 即可
    for (int i = 0; i < n; i++)
    {
        if (a[i].first >= last) // 端点相接可以安排
        {
            ans++;
            last = a[i].second;
        }
    }

    cout << ans << endl;

    return 0;
}

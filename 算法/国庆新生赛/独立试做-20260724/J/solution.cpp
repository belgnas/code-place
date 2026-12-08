#include <bits/stdc++.h>
using namespace std;

long long maximum_nonempty(long long n, long long m, long long k) {
    const long long a = min(k - 1, n - k);
    long long outside;
    if (m + 1 >= 3 * a) {
        // 已能占满较短一侧，之后每多一个位置需要两轮。
        outside = (m + a + 1) / 2;
    } else {
        // 两侧尽量平衡：q + ceil(q / 2) <= m + 1。
        outside = 2 * (m + 1) / 3;
    }
    return min(n - 1, outside) + 1;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    cin >> T;
    while (T--) {
        long long n, m, k;
        cin >> n >> m >> k;
        cout << maximum_nonempty(n, m, k) << '\n';
    }
    return 0;
}

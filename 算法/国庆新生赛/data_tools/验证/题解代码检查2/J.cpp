#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        long long n, m, k;
        cin >> n >> m >> k;

        // 左右对称，统一成「左边不短于右边」
        if (k - 1 < n - k) k = n + 1 - k;

        long long a = 0, b = 0;   // 左边占了 a 格，右边占了 b 格
        while (true) {
            bool moved = false;
            // 先扩短的一侧（右边）
            if (b < n - k && a + (b + 1) + max(a, b + 1) - 1 <= m) {
                b++;
                moved = true;
            }
            // 再扩左边
            if (a < k - 1 && (a + 1) + b + max(a + 1, b) - 1 <= m) {
                a++;
                moved = true;
            }
            if (!moved) break;
        }
        cout << a + b + 1 << '\n';   // 别忘了主炉本身
    }
    return 0;
}

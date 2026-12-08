#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    cin >> T;
    while (T--) {
        int n;
        string s;
        cin >> n >> s;

        // nx[i]：位置 i 及之后第一个左括号的下标
        // suf[i]：位置 i 及之后的左括号个数
        vector<int> nx(n + 1, n + 1), suf(n + 1, 0);
        for (int i = n - 1; i >= 0; i--) {
            nx[i] = (s[i] == '(') ? i : nx[i + 1];
            suf[i] = suf[i + 1] + (s[i] == '(');
        }

        int ans = -1;
        for (int i = 0; i < n; i++) {
            if (s[i] == ')' && nx[i] < n) {   // 右边还有左括号可以往前挪
                int k = nx[i] - i;            // 要跳过的右括号个数
                if (suf[nx[i] + 1] >= k) {    // 后面还够 k 个左括号来删
                    ans = max(ans, n - 2 * k);
                }
            }
        }
        cout << ans << '\n';
    }
    return 0;
}

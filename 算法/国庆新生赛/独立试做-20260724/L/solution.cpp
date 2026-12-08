#include <bits/stdc++.h>
using namespace std;

constexpr int MOD = 998244353;
struct State {
    int ways = 0;
    int lengthSum = 0;
};

void addmod(int &x, int y) {
    x += y;
    if (x >= MOD) x -= MOD;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    cin >> T;
    while (T--) {
        int n;
        string s;
        cin >> n >> s;
        vector<array<State, 4>> dp(n + 1), next(n + 1);
        dp[0][0].ways = 1;
        for (int i = 0; i < n; ++i) {
            next = dp; // 不选当前字符。
            for (int balance = 0; balance <= i; ++balance) {
                for (int phase = 0; phase < 4; ++phase) {
                    int nb = balance, np = phase;
                    if (s[i] == '(') {
                        ++nb;
                        if (phase > 0) np = min(3, phase + 1);
                    } else {
                        if (balance == 0) continue;
                        --nb;
                        if (phase == 0) np = 1;
                    }
                    const auto &from = dp[balance][phase];
                    auto &to = next[nb][np];
                    addmod(to.ways, from.ways);
                    int added = from.lengthSum;
                    addmod(added, from.ways);
                    addmod(to.lengthSum, added);
                }
            }
            dp.swap(next);
        }
        // phase=3：第一个右括号之后至少又选了两个左括号。
        long long answer = dp[0][3].lengthSum - 2LL * dp[0][3].ways;
        answer %= MOD;
        if (answer < 0) answer += MOD;
        cout << answer << '\n';
    }
    return 0;
}

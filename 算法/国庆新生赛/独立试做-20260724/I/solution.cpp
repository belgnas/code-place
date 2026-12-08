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
        int initial_open = 0;
        while (initial_open < n && s[initial_open] == '(') {
            ++initial_open;
        }
        // 首个右括号之后至少还要有两个左括号。
        cout << (n / 2 - initial_open >= 2 ? n - 2 : -1) << '\n';
    }
    return 0;
}

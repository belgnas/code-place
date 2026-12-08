#include <iostream>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    cin >> T;
    while (T--) {
        int n, ones = 0;
        cin >> n;
        for (int i = 0; i < n; ++i) {
            int a;
            cin >> a;
            ones += (a == 1);
        }
        bool alice = (ones == n) ? (n % 2 == 1) : (ones % 2 == 0);
        cout << (alice ? "Alice" : "Bob") << '\n';
    }
    return 0;
}

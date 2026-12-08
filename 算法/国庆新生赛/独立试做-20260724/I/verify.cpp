#include <bits/stdc++.h>
using namespace std;

bool better(const string& a, const string& b) {
    size_t p = 0;
    while (p < a.size() && p < b.size() && a[p] == b[p]) ++p;
    if (p == b.size()) return a.size() > b.size();
    if (p == a.size()) return false;
    return a[p] == '(' && b[p] == ')';
}

// 与公式无关的暴力：枚举删除/保留每一位，检查合法性和题目定义。
int brute(const string& s) {
    int n = (int)s.size(), ans = -1;
    for (unsigned mask = 1; mask < (1u << n); ++mask) {
        int length = __builtin_popcount(mask);
        if ((length & 1) || length <= ans) continue;
        int balance = 0;
        string r;
        bool legal = true;
        for (int i = 0; i < n; ++i) if ((mask >> i) & 1u) {
            r += s[i];
            balance += s[i] == '(' ? 1 : -1;
            if (balance < 0) { legal = false; break; }
        }
        if (legal && balance == 0 && better(r, s)) ans = length;
    }
    return ans;
}

int fast(const string& s) {
    int a = 0;
    while (a < (int)s.size() && s[a] == '(') ++a;
    return (int)s.size() / 2 - a >= 2 ? (int)s.size() - 2 : -1;
}

int main() {
    vector<string> cases;
    int exhaustive = 0;
    for (int pairs = 1; pairs <= 8; ++pairs) {
        int before = (int)cases.size();
        string s;
        function<void(int,int)> dfs = [&](int l, int r) {
            if (l == pairs && r == pairs) { cases.push_back(s); return; }
            if (l < pairs) { s += '('; dfs(l + 1, r); s.pop_back(); }
            if (r < l) { s += ')'; dfs(l, r + 1); s.pop_back(); }
        };
        dfs(0, 0);
        cout << "exhaustive n=" << pairs * 2 << " count=" << cases.size() - before << '\n';
    }
    exhaustive = (int)cases.size();
    mt19937 rng(20260724);
    for (int test = 0; test < 5000; ++test) {
        int pairs = 1 + (int)(rng() % 9), l = 0, r = 0;
        string s;
        while (r < pairs) {
            bool open = l < pairs && (l == r || (rng() & 1));
            if (open) { s += '('; ++l; }
            else { s += ')'; ++r; }
        }
        cases.push_back(s);
    }
    ofstream input("small_cases.in"), expected("small_expected.out");
    input << cases.size() << '\n';
    long long total_n = 0;
    for (const string& s : cases) {
        int actual = fast(s), want = brute(s);
        if (actual != want) {
            cerr << "FAIL s=" << s << " fast=" << actual << " brute=" << want << '\n';
            return 1;
        }
        // 对存在答案的情形，额外检查证明中的具体删除构造。
        if (actual != -1) {
            size_t close = s.find(')'), last_open = s.rfind('(');
            string witness;
            int balance = 0;
            for (size_t i = 0; i < s.size(); ++i) {
                if (i == close || i == last_open) continue;
                witness += s[i];
                balance += s[i] == '(' ? 1 : -1;
                if (balance < 0) { cerr << "invalid witness prefix\n"; return 1; }
            }
            if (balance || (int)witness.size() != actual || !better(witness, s)) {
                cerr << "invalid witness s=" << s << '\n'; return 1;
            }
        }
        input << s.size() << '\n' << s << '\n';
        expected << want << '\n';
        total_n += s.size();
    }
    cout << "PASS exhaustive=" << exhaustive << " random=5000 seed=20260724"
         << " total_cases=" << cases.size() << " total_n=" << total_n << '\n';
    cout << "Brute enumerates every nonempty index subset; max random n=18.\n";
    return 0;
}

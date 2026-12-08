#include <bits/stdc++.h>
using namespace std;
#define main submission_main
#include "solution.cpp"
#undef main

// 独立暴力：保存每轮所有可达的完整单位分布，枚举位置、方向、移动数量。
// 每格用 6 位；本验证最多 15 轮、9 格，因此不会溢出编码。
int main() {
    ofstream log("verification.log");
    ofstream input("exhaustive.in"), expected("exhaustive.expected");
    input << 675 << '\n';
    uint64_t total_states = 0, total_transitions = 0, tail_checks = 0;
    int cases = 0;
    const auto started = chrono::steady_clock::now();
    for (int n = 1; n <= 9; ++n) {
        for (int k = 0; k < n; ++k) {
            unordered_set<uint64_t> cur{1ULL << (6 * k)};
            for (int m = 0; m <= 15; ++m) {
                int best = 0;
                unordered_set<uint64_t> nxt;
                if (m < 15) nxt.reserve(cur.size() * 2 + 16);
                for (uint64_t state : cur) {
                    ++total_states;
                    int a[9] = {}, nonempty = 0;
                    for (int i = 0; i < n; ++i) {
                        a[i] = (state >> (6 * i)) & 63;
                        nonempty += (a[i] != 0);
                    }
                    best = max(best, nonempty);
                    if (a[k] <= 0) { log << "FAIL root invariant\n"; return 1; }
                    // 对所有非空尾区检查推导所用的更强不变量。
                    for (int direction : {-1, 1}) {
                        int maxd = direction == -1 ? k : n - 1 - k;
                        for (int d = 1; d <= maxd; ++d) {
                            int tokens = 0, occupied_tail = 0;
                            for (int e = d; e <= maxd; ++e) {
                                int v = a[k + direction * e];
                                tokens += v;
                                occupied_tail += (v > 0);
                            }
                            if (tokens > 0) {
                                ++tail_checks;
                                int bound = tokens + (nonempty - 1 - occupied_tail) + d - 1;
                                if (bound > m) {
                                    log << "FAIL tail invariant n=" << n << " k=" << k+1 << " m=" << m << " state=" << state << '\n';
                                    return 1;
                                }
                            }
                        }
                    }
                    if (m == 15) continue;
                    const uint64_t born = 1ULL << (6 * k);
                    nxt.insert(state + born); // 选取 0 个单位。
                    ++total_transitions;
                    for (int i = 0; i < n; ++i) {
                        for (int j : {i - 1, i + 1}) {
                            if (j < 0 || j >= n) continue;
                            for (int amount = 1; amount <= a[i]; ++amount) {
                                uint64_t ns = state - amount * (1ULL << (6 * i))
                                    + amount * (1ULL << (6 * j)) + born;
                                nxt.insert(ns);
                                ++total_transitions;
                            }
                        }
                    }
                }
                const long long got = maximum_nonempty(n, m, k + 1);
                if (got != best) {
                    log << "FAIL formula n=" << n << " m=" << m << " k=" << k+1 << " brute=" << best << " optimized=" << got << '\n';
                    return 1;
                }
                if (m >= 1) {
                    ++cases;
                    input << n << ' ' << m << ' ' << k+1 << '\n';
                    expected << best << '\n';
                }
                if (m == 15) log << "PASS BFS n=" << n << " k=" << k+1 << " rounds=0..15 final_states=" << cur.size() << '\n';
                cur.swap(nxt);
            }
            log.flush();
        }
    }
    // 另外逐轮模拟上界构造，不使用暴力状态集合或答案公式来生成动作。
    uint64_t construction_cases = 0;
    for (int L = 0; L <= 120; ++L) {
        for (int R = 0; R <= 120; ++R) {
            int n = L + R + 1, root = L;
            vector<int> a(n); a[root] = 1;
            int rounds = 0;
            auto idle = [&]() { ++a[root]; ++rounds; };
            auto move_units = [&](int from, int to, int amount) {
                if (from < 0 || from >= n || to < 0 || to >= n || abs(from-to) != 1 || amount < 0 || a[from] < amount) {
                    log << "FAIL illegal construction\n"; exit(1);
                }
                a[from] -= amount; a[to] += amount;
                ++a[root]; ++rounds;
            };
            int s = min(L, R), D = max(L, R), short_dir = (L <= R ? -1 : 1), long_dir = -short_dir;
            if (s > 0) {
                for (int i = 0; i < s-1; ++i) idle();
                move_units(root, root + short_dir, s);
                for (int d = 1; d < s; ++d) move_units(root + short_dir*d, root + short_dir*(d+1), s-d);
                for (int i = 0; i < D-s; ++i) idle();
            } else if (D > 0) {
                for (int i = 0; i < D-1; ++i) idle();
            }
            if (D > 0) {
                move_units(root, root + long_dir, D);
                for (int d = 1; d < D; ++d) move_units(root + long_dir*d, root + long_dir*(d+1), D-d);
            }
            int target = L+R == 0 ? 0 : L+R+D-1;
            if (rounds != target || count_if(a.begin(), a.end(), [](int x){return x>0;}) != n) {
                log << "FAIL construction L=" << L << " R=" << R << '\n'; return 1;
            }
            ++construction_cases;
        }
    }
    log << "PASS exhaustive differential cases=" << cases << " plus_zero_round_cases=45\n";
    log << "reachable_states_visited=" << total_states << '\n';
    log << "legal_transitions_enumerated=" << total_transitions << '\n';
    log << "nonempty_tail_invariant_checks=" << tail_checks << '\n';
    log << "PASS construction L,R=0..120 cases=" << construction_cases << '\n';
    log << "elapsed_seconds=" << chrono::duration<double>(chrono::steady_clock::now()-started).count() << '\n';
    log << "All tests PASS. Local verification only, not official AC.\n";
    cout << "All exhaustive and construction tests PASS. Details: verification.log\n";
    return 0;
}

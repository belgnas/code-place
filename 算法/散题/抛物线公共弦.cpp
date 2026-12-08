// 抛物线公共弦 —— 求两条抛物线交点所连直线的方程
//
// 输入：
//   T
//   接下来 T 组，每组 12 个数：
//     A1 B1 C1 D1 E1 F1   A2 B2 C2 D2 E2 F2
//   表示两条二次曲线 A x^2 + B xy + C y^2 + D x + E y + F = 0，且要求 B^2 - 4AC = 0（是抛物线）。
//
// 常见写法的转换（可以直接照抄进输入）：
//   y = a x^2 + b x + c   ->   A=a, B=0, C=0, D=b, E=-1, F=c
//   x = a y^2 + b y + c   ->   A=0, B=0, C=a, D=-1, E=b, F=c
//
// 原理（核心就一句：交点同时满足两条曲线，任何线性组合都过全部交点）：
//   1) 抛物线的二次部分是"完全平方" (αx+βy)^2，所以它只在一个方向上跑到无穷远；
//      两条轴平行的抛物线共享同一个无穷远点，于是两个二次曲线最多只有 2 个有限交点，
//      "交点连线"才有唯一答案（轴不平行时最多 4 个交点，一般不共线）。
//   2) 取 u = αx+βy（就是那个平方项里的线性式）, v = -βx+αy 做线性换元。
//      在此坐标下，每条抛物线都变成 "u 的二次 + v 的一次"：k u^2 + p u + q v + r = 0。
//   3) 把第一条解成 v = -(k1 u^2 + p1 u + r1) / q1 代进第二条，得到关于 u 的二次方程，
//      韦达定理拿到 S = u1+u2, P = u1*u2，不用真的解出交点。
//   4) 两个交点的连线 v = k u + m 中
//        k = (v1-v2)/(u1-u2) = -(k1 S + p1) / q1        （只含对称量 S）
//        m = (v1 u2 - v2 u1)/(u2-u1) = (k1 P - r1) / q1 （只含对称量 P）
//      全是关于输入系数的有理运算 —— 有理系数的抛物线，公共弦系数一定是有理数。
//   5) 轴不平行时退化为：把第一条抛物线有理参数化（v 是 u 的二次），代入第二条得四次方程，
//      数值求根 -> 实交点个数；恰好 2 个才连线，4 个就说明题目本身无唯一答案。
//
// 复杂度：每组 O(1)（轴平行时纯公式；轴不平行时解一个 4 次方程）。
#include <bits/stdc++.h>
using namespace std;
using ld = long double;

struct Conic { ld A, B, C, D, E, F; };   // A x^2 + B xy + C y^2 + D x + E y + F = 0

struct Mat3 {
    ld m[3][3];
    Mat3() { memset(m, 0, sizeof(m)); }
};

// 二次曲线 -> 3x3 对称矩阵
Mat3 toMat(const Conic& c) {
    Mat3 M;
    M.m[0][0] = c.A;  M.m[1][1] = c.C;  M.m[2][2] = c.F;
    M.m[0][1] = M.m[1][0] = c.B / 2;
    M.m[0][2] = M.m[2][0] = c.D / 2;
    M.m[1][2] = M.m[2][1] = c.E / 2;
    return M;
}
Mat3 mul(const Mat3& X, const Mat3& Y) {
    Mat3 R;
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) {
            ld s = 0;
            for (int k = 0; k < 3; k++) s += X.m[i][k] * Y.m[k][j];
            R.m[i][j] = s;
        }
    return R;
}
Mat3 T(const Mat3& X) {
    Mat3 R;
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) R.m[i][j] = X.m[j][i];
    return R;
}

// 取出二次部分 (αx+βy)^2 里的 (α,β)：不满足 B^2 = 4AC 就不是抛物线
bool shape(const Conic& c, ld& al, ld& be) {
    ld s = max({fabsl(c.A), fabsl(c.B), fabsl(c.C)});
    if (s < 1e-300L) return false;
    if (fabsl(c.B * c.B - 4 * c.A * c.C) > 1e-9L * s * s) return false;
    if (fabsl(c.A) >= fabsl(c.C)) { al = 2 * c.A; be = c.B; }   // (2Ax+By)^2 = 4A * 二次部分
    else                          { al = c.B;     be = 2 * c.C; }
    return fabsl(al) + fabsl(be) > 0;
}

// ---------------- 复系数多项式求根（Durand-Kerner），coef 按 u^n .. u^0 存放 ----------------
vector<complex<ld>> durandKerner(vector<complex<ld>> a) {
    while (a.size() > 1 && abs(a.front()) < 1e-18L) a.erase(a.begin());
    int n = (int)a.size() - 1;
    if (n < 1) return {};
    auto eval = [&](complex<ld> z) {
        complex<ld> s(0, 0);
        for (auto& c : a) s = s * z + c;
        return s;
    };
    vector<complex<ld>> r(n);
    complex<ld> seed(0.4L, 0.9L), cur(1, 0);
    for (int i = 0; i < n; i++) { cur *= seed; r[i] = cur; }
    for (int it = 0; it < 500; it++) {
        ld mx = 0;
        for (int i = 0; i < n; i++) {
            complex<ld> num = eval(r[i]), den(1, 0);
            for (int j = 0; j < n; j++) if (j != i) den *= (r[i] - r[j]);
            if (abs(den) < 1e-30L) continue;
            complex<ld> d = num / den;
            r[i] -= d;
            mx = max(mx, abs(d));
        }
        if (mx < 1e-18L) break;
    }
    return r;
}

// ---------------- 求解主函数 ----------------
// 返回 0 表示成功给出直线 (Lx,Ly,Lz)；1 无实交点；2 两曲线重合；3 输入不是抛物线
int solvePair(const Conic& c1, const Conic& c2, ld& Lx, ld& Ly, ld& Lz, string& msg) {
    ld al1, be1, al2, be2;
    if (!shape(c1, al1, be1)) { msg = "第一条曲线不是抛物线"; return 3; }
    if (!shape(c2, al2, be2)) { msg = "第二条曲线不是抛物线"; return 3; }

    // 轴是否平行 <=> 二次部分是否成比例 <=> (α1,β1) 与 (α2,β2) 共线
    ld n1 = hypotl(al1, be1), n2 = hypotl(al2, be2);
    bool parallel = fabsl(al1 * be2 - al2 * be1) <= 1e-9L * n1 * n2;

    // 换元：u = αx + βy, v = -βx + αy（用第一条抛物线的轴方向）
    ld al = al1, be = be1, D = al * al + be * be;
    Mat3 R;
    R.m[0][0] =  al / D;  R.m[0][1] = -be / D;     // x = (αu - βv)/D
    R.m[1][0] =  be / D;  R.m[1][1] =  al / D;     // y = (βu + αv)/D
    R.m[2][2] = 1;
    Mat3 Q1 = mul(T(R), mul(toMat(c1), R));
    Mat3 Q2 = mul(T(R), mul(toMat(c2), R));

    // (u,v) 坐标下：k u^2 + 2b uv + c v^2 + p u + q v + r = 0
    ld k1 = Q1.m[0][0], b1 = Q1.m[0][1], c1v = Q1.m[1][1];
    ld p1 = 2 * Q1.m[0][2], q1 = 2 * Q1.m[1][2], r1 = Q1.m[2][2];
    ld k2 = Q2.m[0][0], b2 = Q2.m[0][1], c2v = Q2.m[1][1];
    ld p2 = 2 * Q2.m[0][2], q2 = 2 * Q2.m[1][2], r2 = Q2.m[2][2];

    ld s1 = max({fabsl(k1), fabsl(b1), fabsl(c1v), fabsl(p1), fabsl(q1), fabsl(r1), 1e-30L});
    if (fabsl(q1) <= 1e-12L * s1) { msg = "第一条曲线退化（不是真抛物线）"; return 3; }

    // ================= 情形一：轴平行（有唯一公共弦，用韦达定理精确求解） =================
    if (parallel) {
        // 把 v = -(k1 u^2 + p1 u + r1)/q1 代入第二条，得 A2 u^2 + B2 u + C2 = 0
        ld A2 = k2 - q2 * k1 / q1;
        ld B2 = p2 - q2 * p1 / q1;
        ld C2 = r2 - q2 * r1 / q1;
        ld sB = max({fabsl(A2), fabsl(B2), fabsl(C2), 1e-30L});
        bool az = fabsl(A2) <= 1e-9L * sB;
        bool bz = fabsl(B2) <= 1e-9L * sB;
        bool cz = fabsl(C2) <= 1e-9L * sB;

        if (az && bz) {
            if (cz) { msg = "两条抛物线重合，有无穷多交点"; return 2; }
            msg = "两条抛物线没有实交点";
            return 1;
        }
        if (az) {
            // 消元后变成一次：二次部分完全相同，两抛物线只交于 1 点（相减得到的直线，平行于对称轴）
            Lx = al;  Ly = be;  Lz = -(-C2 / B2);            // u = -C2/B2  =>  αx+βy = const
            msg = "两抛物线二次部分完全相同、只有 1 个交点，公共弦退化（给出两式相减得到的直线，平行于对称轴）";
            return 0;
        }
        ld disc = B2 * B2 - 4 * A2 * C2;
        if (disc < 0) { msg = "两条抛物线没有实交点"; return 1; }

        ld S = -B2 / A2, P = C2 / A2;                        // u1+u2, u1*u2
        ld kk = -(k1 * S + p1) / q1;                          // 弦在 (u,v) 下的斜率
        ld mm =  (k1 * P - r1) / q1;                          // 弦在 (u,v) 下的截距
        Lx = -kk * al - be;                                   // v - k u - m = 0 换回 (x,y)
        Ly =  al - kk * be;
        Lz = -mm;

        bool tangent = disc <= 1e-9L * (B2 * B2 + fabsl(4 * A2 * C2) + 1e-30L);
        msg = tangent ? "两抛物线相切（给出的是公切线）"
                      : "两条抛物线交于两点，公共弦为";
        return 0;
    }

    // ================= 情形二：轴不平行（最多 4 个交点，数值求根后判断） =================
    // 第一条抛物线有理参数化：v = e2 u^2 + e1 u + e0
    ld e2 = -k1 / q1, e1 = -p1 / q1, e0 = -r1 / q1;
    // 代入第二条：f(u) = k2 u^2 + 2 b2 u v + c2 v^2 + p2 u + q2 v + r2
    vector<complex<ld>> coef(5);
    coef[0] = c2v * e2 * e2;                                        // u^4
    coef[1] = 2 * b2 * e2 + 2 * c2v * e2 * e1;                      // u^3
    coef[2] = k2 + 2 * b2 * e1 + c2v * (e1 * e1 + 2 * e2 * e0) + q2 * e2;  // u^2
    coef[3] = 2 * b2 * e0 + 2 * c2v * e1 * e0 + p2 + q2 * e1;       // u^1
    coef[4] = c2v * e0 * e0 + q2 * e0 + r2;                         // u^0

    vector<pair<ld, ld>> pts;
    for (auto& root : durandKerner(coef)) {
        if (fabsl(imag(root)) > 1e-6L * (1 + fabsl(real(root)))) continue;   // 只取实根
        ld u = real(root), v = e2 * u * u + e1 * u + e0;
        ld x = (al * u - be * v) / D, y = (be * u + al * v) / D;
        bool dup = false;
        for (auto& p : pts)
            if (hypotl(x - p.first, y - p.second) <= 1e-6L * (1 + fabsl(x) + fabsl(y))) dup = true;
        if (!dup) pts.push_back({x, y});
    }
    if (pts.size() == 2) {                                   // 恰好 2 个实交点 -> 连线
        ld x1 = pts[0].first, y1 = pts[0].second, x2 = pts[1].first, y2 = pts[1].second;
        Lx = y1 - y2;  Ly = x2 - x1;  Lz = x1 * y2 - x2 * y1;
        msg = "两抛物线轴不平行，但恰好只有 2 个实交点，连线为";
        return 0;
    }
    {
        ostringstream os;
        os << "两抛物线轴不平行，实交点个数 = " << pts.size()
           << "（一般有 4 个，不共线，故不存在唯一的 \"交点连线\"）";
        if (!pts.empty()) {
            auto f = [](ld v) {
                if (fabsl(v) < 1e-9L) v = 0;
                ostringstream o;
                o << fixed << setprecision(6) << (double)v;
                return o.str();
            };
            os << "；交点：";
            for (auto& p : pts) os << "(" << f(p.first) << ", " << f(p.second) << ") ";
        }
        msg = os.str();
    }
    return 4;
}

// ---------------- 数值自检：直线与第一条抛物线的交点，是否也在第二条抛物线上 ----------------
ld verifyLine(const Conic& c1, const Conic& c2, ld Lx, ld Ly, ld Lz) {
    ld mx = 0;
    auto check = [&](ld x, ld y) {
        ld v = c2.A * x * x + c2.B * x * y + c2.C * y * y + c2.D * x + c2.E * y + c2.F;
        mx = max(mx, fabsl(v));
    };
    if (fabsl(Ly) >= fabsl(Lx)) {                 // y = s x + t
        ld s = -Lx / Ly, t = -Lz / Ly;
        ld a = c1.A + c1.B * s + c1.C * s * s;
        ld b = c1.B * t + 2 * c1.C * s * t + c1.D + c1.E * s;
        ld c = c1.C * t * t + c1.E * t + c1.F;
        if (fabsl(a) < 1e-30L) return -1;
        ld disc = b * b - 4 * a * c;
        if (disc < 0) return -1;
        ld sq = sqrtl(disc);
        check((-b + sq) / (2 * a), s * (-b + sq) / (2 * a) + t);
        check((-b - sq) / (2 * a), s * (-b - sq) / (2 * a) + t);
    } else {                                      // x = s y + t
        ld s = -Ly / Lx, t = -Lz / Lx;
        ld a = c1.C + c1.B * s + c1.A * s * s;
        ld b = c1.B * t + 2 * c1.A * s * t + c1.E + c1.D * s;
        ld c = c1.A * t * t + c1.D * t + c1.F;
        if (fabsl(a) < 1e-30L) return -1;
        ld disc = b * b - 4 * a * c;
        if (disc < 0) return -1;
        ld sq = sqrtl(disc);
        check(s * (-b + sq) / (2 * a) + t, (-b + sq) / (2 * a));
        check(s * (-b - sq) / (2 * a) + t, (-b - sq) / (2 * a));
    }
    return mx;
}

// ---------------- 输出格式化 ----------------
string fmtNum(ld v) {
    if (fabsl(v) < 1e-15L) v = 0;
    ostringstream os;
    os << fixed << setprecision(10) << (double)v;
    string s = os.str();
    if (s.find('.') != string::npos) {
        while (!s.empty() && s.back() == '0') s.pop_back();
        if (!s.empty() && s.back() == '.') s.pop_back();
    }
    if (s == "-0") s = "0";
    return s;
}
long long gcdll(long long a, long long b) {
    a = llabs(a); b = llabs(b);
    while (b) { long long t = a % b; a = b; b = t; }
    return a;
}
// 直线 Lx*x + Ly*y + Lz = 0：有理数系数时还原成整数形式，否则打印小数
string fmtLine(ld Lx, ld Ly, ld Lz) {
    ld mx0 = max({fabsl(Lx), fabsl(Ly), fabsl(Lz)});
    if (mx0 < 1e-300L) return "(退化直线)";
    if (Lx < -1e-12L * mx0 || (fabsl(Lx) <= 1e-12L * mx0 && Ly < -1e-12L * mx0)) { Lx = -Lx; Ly = -Ly; Lz = -Lz; }

    long long ia = 0, ib = 0, ic = 0;
    bool ok = false;
    ld mx = max({fabsl(Lx), fabsl(Ly), fabsl(Lz)});
    for (long long d = 1; d <= 100000 && !ok; d++) {
        ld sa = Lx * d, sb = Ly * d, sc = Lz * d;
        ld tol = 1e-11L * d * mx + 1e-13L;
        if (fabsl(sa - roundl(sa)) < tol && fabsl(sb - roundl(sb)) < tol && fabsl(sc - roundl(sc)) < tol) {
            long long g = gcdll(gcdll(llroundl(sa), llroundl(sb)), llroundl(sc));
            if (!g) g = 1;
            ia = llroundl(sa) / g; ib = llroundl(sb) / g; ic = llroundl(sc) / g;
            ok = true;
        }
    }
    if (!ok) return fmtNum(Lx) + "x + " + fmtNum(Ly) + "y + " + fmtNum(Lz) + " = 0";

    auto term = [&](long long v, const char* sym) -> string {
        if (!v) return "";
        string r = (v > 0 ? " + " : " - ");
        long long a = llabs(v);
        if (a != 1 || !sym[0]) r += to_string(a);
        r += sym;
        return r;
    };
    string body = term(ia, "x") + term(ib, "y") + term(ic, "");
    body = (body[1] == '+') ? body.substr(3) : ("-" + body.substr(3));
    string res = body + " = 0";
    auto rat = [](long long p, long long q) -> string {          // p/q 最简分数
        if (q < 0) { p = -p; q = -q; }
        long long g = gcdll(p, q);
        if (!g) g = 1;
        p /= g; q /= g;
        return q == 1 ? to_string(p) : to_string(p) + "/" + to_string(q);
    };
    if (ib) {                                                    // y = k x + m
        string s = rat(-ia, ib), m = rat(-ic, ib), rhs;
        if (s == "0") rhs = m;
        else {
            rhs = (s == "1") ? "x" : (s == "-1") ? "-x" : s + "x";
            if (m != "0") rhs += (m[0] == '-') ? (" - " + m.substr(1)) : (" + " + m);
        }
        res += "    [y = " + rhs + "]";
    } else if (ia) {                                             // x = const
        res += "    [x = " + rat(-ic, ia) + "]";
    }
    return res;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;
    if (!(cin >> T)) return 0;
    for (int tc = 1; tc <= T; tc++) {
        Conic c1, c2;
        cin >> c1.A >> c1.B >> c1.C >> c1.D >> c1.E >> c1.F;
        cin >> c2.A >> c2.B >> c2.C >> c2.D >> c2.E >> c2.F;
        ld Lx = 0, Ly = 0, Lz = 0;
        string msg;
        int st = solvePair(c1, c2, Lx, Ly, Lz, msg);
        cout << "Case " << tc << "：" << msg << "\n";
        if (st == 0) {
            cout << "    公共弦：" << fmtLine(Lx, Ly, Lz) << "\n";
            ld res = verifyLine(c1, c2, Lx, Ly, Lz);
            if (res >= 0) cout << "    自检：把该直线与第一条抛物线的交点代回第二条抛物线，最大残差 = " << (double)res << "\n";
        }
    }
    return 0;
}

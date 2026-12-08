#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(nullptr), cout.tie(nullptr)

int a[9][9];
// lh[r][c]: (r,c-1) 与 (r,c) 的左右关系，'<' 左<右，'>' 左>右（仅 c%3!=0 有效）
// uv[r][c]: (r-1,c) 与 (r,c) 的上下关系，'^' 上<下，'v' 上>下（仅 r%3!=0 有效）
char lh[9][9], uv[9][9];

// 每个宫（九宫格）的一个候选排列：
//   vals: 宫内 9 格的值（局部编号 0..8，行优先）
//   rowsig: 27 位签名，第 (3*(局部行)+v) 位 = 1 表示局部行用了数字 v
//   colsig: 27 位签名，第 (3*(局部列)+v) 位 = 1 表示局部列用了数字 v
// 同宫行的两个排列相容 <=> rowsig 按位与为 0（共享的网格行内值不重复）
// 同宫列的两个排列相容 <=> colsig 按位与为 0
struct Cand {
    array<int, 9> vals;
    int rowsig, colsig;
};

vector<Cand> cand[9];  // 每个宫的全部合法排列
array<int, 9> cur;     // 枚举用临时排列

// 枚举第 bid 个宫的所有满足 12 个不等式的排列（填一格查一格，早期剪枝）
void enum_box(int bid, int k, int used) {
    if (k == 9) {
        Cand c;
        c.vals = cur;
        c.rowsig = c.colsig = 0;
        for (int t = 0; t < 9; t++) {
            c.rowsig |= 1 << ((t / 3) * 9 + cur[t]);  // 局部行 * 9 + 值
            c.colsig |= 1 << ((t % 3) * 9 + cur[t]);  // 局部列 * 9 + 值
        }
        cand[bid].push_back(c);
        return;
    }
    int bi = bid / 3, bj = bid % 3;
    int r = bi * 3 + k / 3, c = bj * 3 + k % 3;
    for (int v = 1; v <= 9; v++) {
        if ((used >> v) & 1) continue;  // 宫内排列，数字不重复
        if (k % 3 != 0) {               // 与左邻（同宫）比较
            int u = cur[k - 1];
            if (lh[r][c] == '<' ? v <= u : v >= u) continue;  // '<': u<v
        }
        if (k >= 3) {                   // 与上邻（同宫）比较
            int u = cur[k - 3];
            if (uv[r][c] == '^' ? v <= u : v >= u) continue;  // '^': u<v
        }
        cur[k] = v;
        enum_box(bid, k + 1, used | (1 << v));
    }
}

int usedRowSig[3], usedColSig[3];  // 宫行/宫列的已放排列签名累积（OR）
int sz[9];                         // cand[b] 前 sz[b] 个是当前"活跃"排列
bool placed[9];

// 动态 MRV + 签名约束传播的按宫 DFS
bool dfs(int depth) {
    if (depth == 9) return true;

    // 选活跃排列最少的未放宫；有宫活跃数为 0 即死局
    int idx = -1, bestCnt = 1000000;
    for (int b = 0; b < 9; b++) {
        if (placed[b]) continue;
        if (sz[b] < bestCnt) { bestCnt = sz[b]; idx = b; }
        if (sz[b] == 0) return false;
    }

    int bi = idx / 3, bj = idx % 3;
    int savedSz[9];                        // 本层各宫活跃数快照
    for (int b = 0; b < 9; b++) savedSz[b] = sz[b];

    for (int i = 0; i < savedSz[idx]; i++) {
        Cand &arr = cand[idx][i];          // 活跃排列，必与已放宫相容

        // 放置：更新占用、签名累积、盘面
        int svRow = usedRowSig[bi], svCol = usedColSig[bj];
        usedRowSig[bi] |= arr.rowsig;
        usedColSig[bj] |= arr.colsig;
        placed[idx] = true;
        for (int t = 0; t < 9; t++) a[bi * 3 + t / 3][bj * 3 + t % 3] = arr.vals[t];

        // 约束传播：只需过滤同宫行的 2 个 + 同宫列的 2 个未放宫
        // 活性 <=> (rowsig & usedRowSig[bi'])==0 && (colsig & usedColSig[bj'])==0
        for (int jj = 0; jj < 3; jj++) {   // 同宫行 (bi, jj)
            int b = bi * 3 + jj;
            if (placed[b]) continue;
            int w = 0;
            for (int j = 0; j < sz[b]; j++)
                if ((cand[b][j].rowsig & usedRowSig[bi]) == 0 &&
                    (cand[b][j].colsig & usedColSig[jj]) == 0)
                    swap(cand[b][w++], cand[b][j]);
            sz[b] = w;
        }
        for (int ii = 0; ii < 3; ii++) {   // 同宫列 (ii, bj)
            int b = ii * 3 + bj;
            if (placed[b]) continue;
            int w = 0;
            for (int j = 0; j < sz[b]; j++)
                if ((cand[b][j].rowsig & usedRowSig[ii]) == 0 &&
                    (cand[b][j].colsig & usedColSig[bj]) == 0)
                    swap(cand[b][w++], cand[b][j]);
            sz[b] = w;
        }

        if (dfs(depth + 1)) return true;

        // 回溯：还原活跃数（swap 只重排不删除，[0,快照) 元素集合不变）
        for (int b = 0; b < 9; b++) sz[b] = savedSz[b];
        placed[idx] = false;
        usedRowSig[bi] = svRow;
        usedColSig[bj] = svCol;
    }
    return false;
}

int main() {
    IOS;

    // 输入 15 行：每个网格行一行 6 个左右符号（列 1,2,4,5,7,8，跳过跨宫边界）；
    // 仅宫内行间隙（(i+1)%3 != 0）后面跟一行 9 个上下符号
    for (int i = 0; i < 9; i++) {
        for (int j = 1; j <= 8; j++) {
            if (j % 3 == 0) continue;
            cin >> lh[i][j];
        }
        if (i < 8 && (i + 1) % 3 != 0) {
            for (int j = 0; j < 9; j++) cin >> uv[i + 1][j];
        }
    }

    for (int b = 0; b < 9; b++) enum_box(b, 0, 0);  // 预处理每个宫的合法排列
    for (int b = 0; b < 9; b++) sz[b] = (int)cand[b].size();

    dfs(0);

    for (int i = 0; i < 9; i++) {
        for (int j = 0; j < 9; j++) {
            cout << a[i][j] << " ";
        }
        cout << "\n";
    }


    return 0;
}

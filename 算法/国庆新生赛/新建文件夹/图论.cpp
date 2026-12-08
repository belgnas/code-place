#include <bits/stdc++.h>
using namespace std;

#define IOS ios::sync_with_stdio(0), cin.tie(0), cout.tie(0)
#define endl '\n'
typedef pair<int, int> PII;

const int INF = 1e9;

int n;
vector<vector<int>> d;
vector<vector<PII>> g;

void dijkstra(int s, vector<int> &dist)
{
    dist.assign(n, INF);
    dist[s] = 0;

    set<PII> st;
    st.insert({0, s});
    while (!st.empty())
    {
        int u = st.begin()->second;
        st.erase(st.begin());

        for (auto [v, w] : g[u])
        {
            if (dist[v] > dist[u] + w)
            {
                auto it = st.find({dist[v], v});
                if (it != st.end())
                {
                    st.erase(it);
                }

                dist[v] = dist[u] + w;
                st.insert({dist[v], v});
            }
        }
    }
}

signed main()
{
    IOS;

    int m, k;
    cin >> n >> m >> k;
    g.resize(n);
    for (int i = 0; i < m; i ++ )
    {
        int a, b, w;
        cin >> a >> b >> w;
        a -- , b -- ;
        g[a].push_back({b, w});
        g[b].push_back({a, w});
    }

    vector<PII> routes(k);
    for (auto &[a, b] : routes)
    {
        cin >> a >> b;
        a -- , b -- ;
    }

    d.resize(n);
    for (int i = 0; i < n; i ++ )
    {
        dijkstra(i, d[i]);
    }

    int ans = INF;
    for (int u = 0; u < n; u ++ )
    {
        for (auto [v, w] : g[u])
        {
            int res = 0;
            for (auto [a, b] : routes)
            {
                res += min({d[a][b], d[a][u] + d[v][b], d[a][v] + d[u][b]});
            }
            ans = min(ans, res);
        }
    }

    cout << ans << endl;

    return 0;
}

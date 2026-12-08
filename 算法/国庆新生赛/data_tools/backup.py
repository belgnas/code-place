"""最长公共前缀 / 降低配送费用：标准库 Python 单测生成与标准答案。

无命令行入口。generate 的每个 Case 都是原题的一份独立输入。
"""
from array import array
from collections import Counter
import heapq
import itertools
import random
import re

from data_tools.common import Case


_PREFIX_SAMPLES = (
    ("4\na\nab\nabc\nabcd\n", "0\n6\n4\n12\n"),
    ("8\nab\nb\nba\nab\naa\nba\na\nbb\n", "3\n5\n9\n10\n14\n20\n28\n36\n"),
)
_GRAPH_SAMPLES = (
    ("6 5 2\n1 2 5\n2 3 7\n2 4 4\n4 5 2\n4 6 8\n1 6\n5 3\n", "22\n"),
    ("5 5 4\n1 2 5\n2 3 4\n1 4 3\n4 3 7\n3 5 2\n1 5\n1 3\n3 3\n1 5\n", "13\n"),
)
_INTEGER = re.compile(r"[+-]?[0-9]+\Z")
_LOWER = re.compile(r"[a-z]+\Z")


def _problem(problem: str) -> None:
    if problem not in ("PREFIX", "GRAPH"):
        raise ValueError("problem 必须为 PREFIX 或 GRAPH")


def _integer(token: str) -> int:
    if not _INTEGER.fullmatch(token):
        raise ValueError("非法整数 token")
    try:
        return int(token)
    except ValueError as exc:
        raise ValueError("整数过长") from exc


def _parse_prefix(input_text: str) -> list[str]:
    tokens = input_text.split()
    if not tokens:
        raise ValueError("缺少 n")
    n = _integer(tokens[0])
    if not 1 <= n <= 500_000 or len(tokens) != n + 1:
        raise ValueError("n 范围或字符串 token 数量错误")
    strings = tokens[1:]
    total = 0
    for s in strings:
        if not _LOWER.fullmatch(s):
            raise ValueError("字符串必须为非空小写英文字母")
        total += len(s)
    if total > 500_000:
        raise ValueError("字符串总长超过 500000")
    return strings


def _parse_graph(input_text: str):
    tokens = input_text.split()
    if len(tokens) < 3:
        raise ValueError("缺少 n m k")
    n, m, k = map(_integer, tokens[:3])
    if not (2 <= n <= 1000 and n - 1 <= m <= min(1000, n * (n - 1) // 2)
            and 1 <= k <= 1000):
        raise ValueError("n/m/k 范围错误")
    if len(tokens) != 3 + 3 * m + 2 * k:
        raise ValueError("图输入 token 数量错误")
    parent = list(range(n))

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    edges = []
    seen = set()
    pos = 3
    for _ in range(m):
        u, v, w = map(_integer, tokens[pos:pos + 3])
        pos += 3
        if not (1 <= u <= n and 1 <= v <= n and u != v and 1 <= w <= 1000):
            raise ValueError("边端点/权值范围错误或自环")
        u -= 1
        v -= 1
        pair = (min(u, v), max(u, v))
        if pair in seen:
            raise ValueError("存在无向重边")
        seen.add(pair)
        parent[root(u)] = root(v)
        edges.append((u, v, w))
    if any(root(u) != root(0) for u in range(n)):
        raise ValueError("图不连通")
    routes = []
    for _ in range(k):
        a, b = map(_integer, tokens[pos:pos + 2])
        pos += 2
        if not (1 <= a <= n and 1 <= b <= n):
            raise ValueError("路线端点范围错误")
        routes.append((a - 1, b - 1))
    return n, edges, routes


def validate(problem: str, input_text: str) -> None:
    """严格检查 token 数量及原题限制；无效输入抛出 ValueError。"""
    _problem(problem)
    if not isinstance(input_text, str):
        raise ValueError("input_text 必须是字符串")
    if problem == "PREFIX":
        _parse_prefix(input_text)
    else:
        _parse_graph(input_text)


def _solve_prefix(strings: list[str]) -> str:
    # 唯一边键 = 父节点编号 * 26 + 字母。只存实际出现的边，
    # 不为叶子创建 dict，更不创建 26 * 节点数个 Python 整数。
    edges = {}
    counts = array("I", [0])
    maxdepth = array("I", [0]) * (len(strings) + 1)
    answer = 0
    lines = []
    for i, s in enumerate(strings, 1):
        answer += i  # 新阈值 j=i 的初始深度为 0。
        u = 0
        for depth, ch in enumerate(s, 1):
            key = u * 26 + ord(ch) - 97
            v = edges.get(key)
            if v is None:
                v = len(counts)
                edges[key] = v
                counts.append(0)
            u = v
            counts[u] += 1
            threshold = counts[u]
            previous = maxdepth[threshold]
            # 该节点由 c-1 变成 c，只会新影响阈值 j=c。
            # 更小阈值此前已经见过同样深度；更大阈值仍不可用。
            if depth > previous:
                answer += (depth ^ threshold) - (previous ^ threshold)
                maxdepth[threshold] = depth
        lines.append(str(answer))
    return "\n".join(lines) + "\n"


def _solve_graph(n, edges, routes) -> str:
    graph = [[] for _ in range(n)]
    for u, v, w in edges:
        graph[u].append((v, w))
        graph[v].append((u, w))
    # 无向需求合并反向/重复路线；同点需求恒为 0。
    weights = Counter((min(a, b), max(a, b)) for a, b in routes if a != b)
    if not weights:
        return "0\n"
    sources = {x for pair in weights for x in pair}
    distances = {}
    infinity = 1_000_001  # 正权简单路径至多 999000。
    for source in sorted(sources):
        dist = array("I", [infinity]) * n
        dist[source] = 0
        queue = [(0, source)]
        while queue:
            value, u = heapq.heappop(queue)
            if value != dist[u]:
                continue
            for v, w in graph[u]:
                candidate = value + w
                if candidate < dist[v]:
                    dist[v] = candidate
                    heapq.heappush(queue, (candidate, v))
        distances[source] = dist
    demands = [(distances[a], distances[b], distances[a][b], weight)
               for (a, b), weight in weights.items()]
    best = sum(base * weight for _, _, base, weight in demands)
    for u, v, _ in edges:
        total = 0
        for da, db, base, weight in demands:
            value = da[u] + db[v]
            reverse = da[v] + db[u]
            if reverse < value:
                value = reverse
            if base < value:
                value = base
            total += value * weight
            if total >= best:  # 剩余贡献非负，可安全剪枝。
                break
        if total < best:
            best = total
            if best == 0:
                break
    return str(best) + "\n"


def solve(problem: str, input_text: str) -> str:
    """独立纯 Python 标准答案（同时验证输入），输出总以换行结束。"""
    _problem(problem)
    if not isinstance(input_text, str):
        raise ValueError("input_text 必须是字符串")
    if problem == "PREFIX":
        return _solve_prefix(_parse_prefix(input_text))
    return _solve_graph(*_parse_graph(input_text))


def _prefix_text(strings) -> str:
    return str(len(strings)) + "\n" + "\n".join(strings) + "\n"


def _graph_text(n, edges, routes) -> str:
    lines = [f"{n} {len(edges)} {len(routes)}"]
    lines.extend(f"{u} {v} {w}" for u, v, w in edges)
    lines.extend(f"{a} {b}" for a, b in routes)
    return "\n".join(lines) + "\n"


def _shuffle_graph(n, edges, routes, rng):
    labels = list(range(1, n + 1))
    rng.shuffle(labels)
    edges = [(labels[u - 1], labels[v - 1], w) for u, v, w in edges]
    rng.shuffle(edges)
    routes = [(labels[a - 1], labels[b - 1]) for a, b in routes]
    rng.shuffle(routes)
    return _graph_text(n, edges, routes)


def _random_graph(n, m, k, rng):
    # 先树后补边，保证连通且计数不会超出要求。
    edges = [(v, rng.randrange(1, v), rng.randint(1, 1000)) for v in range(2, n + 1)]
    seen = {(min(u, v), max(u, v)) for u, v, _ in edges}
    while len(edges) < m:
        u, v = rng.sample(range(1, n + 1), 2)
        pair = (min(u, v), max(u, v))
        if pair not in seen:
            seen.add(pair)
            edges.append((u, v, rng.randint(1, 1000)))
    routes = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(k)]
    return _shuffle_graph(n, edges, routes, rng)


def _prefix_spec(index, rng, full):
    # 按索引惰性构造；count 较小时不生成未请求的上限输入。
    if index < 2:
        return _PREFIX_SAMPLES[index][0], f"sample-{index + 1}", ("sample",)
    if index == 2:
        strings, label, tags = ["a"], "singleton", ("minimum",)
    elif index == 3:
        strings, label, tags = ["identical"] * 32, "identical", ("duplicates",)
    elif index == 4:
        strings = ["a" * i for i in range(40, 0, -1)]
        label, tags = "descending-prefix-chain", ("prefix-chain", "order")
    elif index == 5:
        stem = "abcdefghij" * (100 if full else 5)
        strings = [stem + rng.choice("abc") * rng.randint(1, 8) for _ in range(80)]
        label, tags = "long-common-prefix", ("long-lcp",)
    elif index == 6:
        strings = [chr(97 + i) for i in range(26)] * 8
        label, tags = "different-first-letters", ("zero-lcp", "duplicates")
    elif index == 7:
        strings = [s for _ in range(15) for s in ("aa", "ab", "aba", "abb", "ba", "bb", "bbc")]
        rng.shuffle(strings)
        label, tags = "repeated-branches", ("branching", "duplicates")
    elif index == 8:
        strings = ["z" * 80, "a", "a" * 70, "b", "z", "b" * 90, "a" * 70]
        label, tags = "max-depth-thresholds", ("threshold-updates", "order")
    elif index == 9:
        strings = ["ab" * i for i in range(1, 101)]
        rng.shuffle(strings)
        label, tags = "shuffled-prefix-chain", ("prefix-chain", "order")
    elif index == 10:
        n = 500_000 if full else 1000
        strings = [chr(97 + i % 26) for i in range(n)]
        label, tags = "max-n-short-strings", ("max-n" if full else "small-n", "duplicates")
    elif index == 11:
        strings = ["a" * (500_000 if full else 2000)]
        label, tags = "max-single-length", ("max-total-length" if full else "small-length", "deep-trie")
    elif index == 12:
        length = 250_000 if full else 1000
        strings = ["b" * length, "b" * (length - 1) + "c"]
        label, tags = "max-shared-depth", ("max-total-length" if full else "small-length", "long-lcp")
    elif index == 13:
        n, length = (5000, 100) if full else (150, 12)
        strings = ["".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=length)) for _ in range(n)]
        label, tags = "wide-trie-total-limit", ("max-total-length" if full else "small-length", "branching")
    else:
        n = rng.randint(40, 500 if full else 100)
        alphabet = rng.choice(("ab", "abcde", "abcdefghijklmnopqrstuvwxyz"))
        pool = ["".join(rng.choices(alphabet, k=rng.randint(1, 80 if full else 15)))
                for _ in range(max(5, n // 4))]
        strings = [rng.choice(pool) if rng.random() < .7 else
                   "".join(rng.choices(alphabet, k=rng.randint(1, 100 if full else 20)))
                   for _ in range(n)]
        label, tags = f"random-{index - 13}", ("random", "duplicates")
    return _prefix_text(strings), label, tags


def _graph_spec(index, rng, full):
    if index < 2:
        return _GRAPH_SAMPLES[index][0], f"sample-{index + 1}", ("sample",)
    if index == 2:
        n, edges, routes = 2, [(1, 2, 1000)], [(1, 2)]
        label, tags = "minimum-farthest", ("minimum", "farthest", "max-weight")
    elif index == 3:
        n = 9
        edges = [(i, i + 1, i * 10) for i in range(1, n)]
        routes = [(1, n)] * 12 + [(n, 1)] * 7 + [(4, 4)] * 5
        label, tags = "chain-repeated-farthest", ("chain", "farthest", "duplicates", "same-point")
    elif index == 4:
        n = 9
        edges = [(1, i, i * 7) for i in range(2, n + 1)]
        routes = [(i, j) for i in range(2, n + 1) for j in range(i + 1, n + 1)]
        label, tags = "star-tree", ("tree", "global-choice")
    elif index == 5:
        n = 8
        edges = [(i, i % n + 1, 1 + i % 3) for i in range(1, n + 1)]
        routes = [(i, (i + 3) % n + 1) for i in range(1, n + 1)]
        label, tags = "cycle-alternative-paths", ("cycle", "alternative-paths")
    elif index == 6:
        n = 7
        edges = [(i, j, rng.randint(1, 20)) for i in range(1, n + 1) for j in range(i + 1, n + 1)]
        routes = [(i, j) for i in range(1, n + 1) for j in range(1, n + 1)]
        label, tags = "complete-small", ("clique", "same-point")
    elif index == 7:
        n, edges = 4, [(1, 2, 4), (2, 3, 1000), (2, 4, 3)]
        routes = [(1, 2)] * 10 + [(2, 4)] * 5
        label, tags = "optimal-not-heaviest", ("nonmax-optimal", "duplicates")
    elif index == 8:
        n, edges = 5, [(1, 2, 8), (2, 3, 9), (3, 4, 10), (4, 5, 1000)]
        routes = [(i, i) for i in range(1, n + 1)] * 4
        label, tags = "all-same-point-no-effect", ("same-point", "no-effect")
    elif index == 9:
        n, edges = 4, [(1, 2, 5), (2, 3, 5), (3, 4, 5)]
        routes = [(1, 2), (3, 4)] * 10
        label, tags = "one-global-change", ("global-choice", "duplicates")
    elif index == 10:
        n = 1000 if full else 35
        edges = [(i, i + 1, 1000) for i in range(1, n)]
        routes = [(1, n)] + [(i % n + 1, (i * 37 + n // 2) % n + 1) for i in range(n - 1)]
        label, tags = "max-tree-distances", ("max-n" if full else "small-n", "chain", "large-answer")
    elif index == 11:
        n = 1000 if full else 40
        edges = [(i, i % n + 1, rng.randint(1, 1000)) for i in range(1, n + 1)]
        routes = [(i, (i + n // 2 - 1) % n + 1) for i in range(1, n + 1)]
        label, tags = "n-m-k-limit-cycle", ("n=m=k", "max-limits" if full else "small-limits", "cycle")
    elif index == 12:
        n = 45 if full else 12
        edges = [(i, j, rng.randint(1, 1000)) for i in range(1, n + 1) for j in range(i + 1, n + 1)]
        routes = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(1000 if full else 60)]
        label, tags = "dense-many-routes", ("clique", "max-k" if full else "small-k")
    elif index == 13:
        n = 120 if full else 20
        edges = [(i, i + 1, rng.randint(1, 1000)) for i in range(1, n)]
        routes = [(1, n)] * (1000 if full else 80)
        label, tags = "route-multiplicity-limit", ("duplicates", "max-k" if full else "small-k")
    else:
        n = rng.randint(10, 140 if full else 25)
        m = rng.randint(n - 1, min(1000, n * (n - 1) // 2, n * 3))
        k = rng.randint(20, 250 if full else 60)
        return _random_graph(n, m, k, rng), f"random-{index - 13}", ("random", "connected")
    return _shuffle_graph(n, edges, routes, rng), label, tags


def generate(problem: str, count: int, rng: random.Random, full: bool = True) -> list[Case]:
    """恰好 count 案；通常父入口传 20。full=False 降低大案参数。"""
    _problem(problem)
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError("count 必须是非负整数")
    cases = []
    spec = _prefix_spec if problem == "PREFIX" else _graph_spec
    for index in range(count):
        input_text, label, tags = spec(index, rng, full)
        cases.append(Case(input_text, solve(problem, input_text), label, tags))
    return cases


def _brute_prefix(strings):
    # 仅 self_check 的小规模独立子集 oracle，不参与标准求解。
    lines = []
    for i in range(1, len(strings) + 1):
        answer = 0
        for j in range(1, i + 1):
            best = 0
            for selected in itertools.combinations(strings[:i], j):
                length = min(map(len, selected))
                depth = 0
                while depth < length and len({s[depth] for s in selected}) == 1:
                    depth += 1
                best = max(best, depth)
            answer += best ^ j
        lines.append(str(answer))
    return "\n".join(lines) + "\n"


def _brute_graph(n, edges, routes):
    # 小图逐条改边 + Floyd；结构上独立于生产 Dijkstra/三候选公式。
    best = 10 ** 30
    for zero in range(-1, len(edges)):
        distances = [[10 ** 9] * n for _ in range(n)]
        for i in range(n):
            distances[i][i] = 0
        for index, (u, v, w) in enumerate(edges):
            distances[u][v] = distances[v][u] = 0 if index == zero else w
        for middle in range(n):
            for a in range(n):
                for b in range(n):
                    distances[a][b] = min(distances[a][b], distances[a][middle] + distances[middle][b])
        best = min(best, sum(distances[a][b] for a, b in routes))
    return str(best) + "\n"


def self_check() -> None:
    """样例 + 确定性小规模独立暴力对照；失败时抛出 AssertionError。"""
    for problem, samples in (("PREFIX", _PREFIX_SAMPLES), ("GRAPH", _GRAPH_SAMPLES)):
        for text, expected in samples:
            assert solve(problem, text) == expected
    rng = random.Random(1433)
    for _ in range(120):
        strings = ["".join(rng.choices("abc", k=rng.randint(1, 7)))
                   for _ in range(rng.randint(1, 8))]
        assert solve("PREFIX", _prefix_text(strings)) == _brute_prefix(strings)
    for _ in range(100):
        n = rng.randint(2, 7)
        text = _random_graph(n, rng.randint(n - 1, n * (n - 1) // 2), rng.randint(1, 10), rng)
        parsed = _parse_graph(text)
        assert solve("GRAPH", text) == _brute_graph(*parsed)
    invalid = {
        "PREFIX": ("", "0\n", "2\na\n", "1\nA\n", "1\na a\n", "1\na_\n", "1\né\n"),
        "GRAPH": ("2 1 1\n1 1 1\n1 2\n", "2 1 1\n1 2 0\n1 2\n",
                  "2 1 1\n1 2 1\n1 3\n", "2 1 1\n1 2 1\n1 2\n9\n",
                  "4 3 1\n1 2 1\n2 3 1\n1 3 1\n1 2\n",
                  "3 2 1\n1 2 1\n2 1 2\n1 2\n"),
    }
    for problem, texts in invalid.items():
        for text in texts:
            try:
                validate(problem, text)
            except ValueError:
                pass
            else:
                raise AssertionError(f"未拒绝非法输入: {problem} {text!r}")
    for problem in ("PREFIX", "GRAPH"):
        assert generate(problem, 0, random.Random(1)) == []
        for count in (1, 2, 5, 20, 23):
            cases = generate(problem, count, random.Random(23), full=False)
            assert len(cases) == count
            for case in cases:
                validate(problem, case.input_text)
                assert case.input_text.endswith("\n") and case.output_text.endswith("\n")
                assert isinstance(case.tags, tuple)
                assert solve(problem, case.input_text) == case.output_text
                if problem == "GRAPH":
                    n, edges, routes = _parse_graph(case.input_text)
                    if n <= 9:
                        assert case.output_text == _brute_graph(n, edges, routes)
                else:
                    strings = _parse_prefix(case.input_text)
                    if len(strings) <= 8:
                        assert case.output_text == _brute_prefix(strings)
                assert case.output_text.strip()
    # count=2 后的 RNG 状态不应被未请求的随机/大规模案消耗。
    for problem in ("PREFIX", "GRAPH"):
        left, right = random.Random(99), random.Random(99)
        generate(problem, 2, left)
        assert left.getstate() == right.getstate()
    for problem, text in (("PREFIX", "1\n" + "a" * 500001 + "\n"),
                          ("PREFIX", "500001\n")):
        try:
            validate(problem, text)
        except ValueError:
            pass
        else:
            raise AssertionError("未拒绝上限越界")
    # 这个树的最优改边不是权值最大的边，答案应为 15。
    assert solve("GRAPH", "4 3 15\n1 2 4\n2 3 1000\n2 4 3\n" +
                 "1 2\n" * 10 + "2 4\n" * 5) == "15\n"
    assert solve("GRAPH", "4 3 20\n1 2 5\n2 3 5\n3 4 5\n" +
                 "1 2\n3 4\n" * 10) == "50\n"
    assert solve("GRAPH", "2 1 2\n1 2 1000\n1 1\n2 2\n") == "0\n"
    assert _solve_prefix(["a"] * 1000) == "\n".join(
        str(i * (i + 1) // 2 - (1 if i % 2 else 0))
        for i in range(1, 1001)) + "\n"
    assert _solve_prefix(["a" * 1000]) == str(1000 ^ 1) + "\n"
    # 如需上限性能实测，由父入口/验证脚本显式调用 generate(..., 20, ..., True)。


__all__ = ["generate", "validate", "solve", "self_check"]

"""I/J/K/L 的纯 Python 标准答案和评测数据（Python 3.10+）。

每个 Case 是完整输入文件。固定案例按需构造，随后使用调用者的 RNG
补足；full=False 仅缩小生成规模，validate 始终检查原题完整约束。
"""
from __future__ import annotations

import random
from functools import lru_cache
from itertools import combinations_with_replacement, product

from data_tools.common import Case

MOD = 998244353
PROBLEMS = ("I", "J", "K", "L")


def _problem(problem: str) -> str:
    if problem not in PROBLEMS:
        raise ValueError("problem must be I, J, K or L")
    return problem


def _integer(token: str) -> int:
    # 不接受 Python int 可识别但非比赛十进制整数的下划线等写法。
    digits = token[1:] if token.startswith(("+", "-")) else token
    if not digits or any(c < "0" or c > "9" for c in digits):
        raise ValueError("invalid integer token")
    try:
        return int(token)
    except ValueError as exc:
        raise ValueError("invalid integer token") from exc


def _legal(s: str) -> bool:
    balance = 0
    for c in s:
        balance += 1 if c == "(" else -1
        if balance < 0:
            return False
    return balance == 0


def _parse(problem: str, input_text: str) -> list:
    _problem(problem)
    if not isinstance(input_text, str):
        raise ValueError("input_text must be a string")
    tokens = input_text.split()
    if not tokens:
        raise ValueError("empty input")
    t = _integer(tokens[0])
    if not 1 <= t <= (30 if problem == "L" else 10000):
        raise ValueError("test count out of range")
    pos, total, tests = 1, 0, []

    def take() -> str:
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError("missing input token")
        result = tokens[pos]
        pos += 1
        return result

    for _ in range(t):
        n = _integer(take())
        upper = 100 if problem == "L" else 100000 if problem == "J" else 200000
        lower = 2 if problem == "I" else 1
        if not lower <= n <= upper:
            raise ValueError("n out of range")
        total += n
        if total > (100 if problem == "L" else 200000):
            raise ValueError("sum n out of range")
        if problem in ("I", "L"):
            s = take()
            if len(s) != n or any(c not in "()" for c in s):
                raise ValueError("invalid bracket string or length")
            if problem == "I" and (n % 2 or not _legal(s)):
                raise ValueError("I requires an even-length regular bracket sequence")
            tests.append(s)
        elif problem == "J":
            m, k = _integer(take()), _integer(take())
            if not 1 <= m <= 10**9 or not 1 <= k <= n:
                raise ValueError("m or k out of range")
            tests.append((n, m, k))
        else:
            a = [_integer(take()) for _ in range(n)]
            if any(not 1 <= x <= 10**9 for x in a):
                raise ValueError("pile size out of range")
            tests.append(a)
    if pos != len(tokens):
        raise ValueError("extra input tokens")
    return tests


def validate(problem: str, input_text: str) -> None:
    """检查原题所有范围、token 数量及字符串约束；错误抛 ValueError。"""
    _parse(problem, input_text)


def _answer_i(s: str) -> int:
    q = s.index(")")
    return len(s) - 2 if len(s) // 2 - q >= 2 else -1


def _answer_j(n: int, m: int, k: int) -> int:
    a, budget = min(k - 1, n - k), m + 1
    q = (budget + a) // 2 if budget >= 3 * a else 2 * budget // 3
    return 1 + min(n - 1, q)


def _answer_k(a: list[int]) -> str:
    ones = a.count(1)
    win = ones % 2 == 1 if ones == len(a) else ones % 2 == 0
    return "Deepseek" if win else "Doubao"


def _answer_l(s: str) -> int:
    """余额 x 四阶段的计数/长度和滚动 DP，O(n²) 时间、O(n) 空间。

    phase 0: 尚无右括号；1/2/3: 首个右括号后有0/1/>=2个左括号。
    仅 phase=3 的合法子序列得分为 length-2，其余均为零。
    """
    n = len(s)
    ways = [[0] * (n + 1) for _ in range(4)]
    lengths = [[0] * (n + 1) for _ in range(4)]
    ways[0][0] = 1
    for i, c in enumerate(s):
        nw = [row[:] for row in ways]  # 不选当前位置
        nl = [row[:] for row in lengths]
        for phase in range(4):
            if c == "(":
                target_phase = 0 if phase == 0 else min(3, phase + 1)
                balances, delta = range(i + 1), 1
            else:
                target_phase = max(1, phase)
                balances, delta = range(1, i + 1), -1
            src_w, src_l = ways[phase], lengths[phase]
            dst_w, dst_l = nw[target_phase], nl[target_phase]
            for balance in balances:
                count, length = src_w[balance], src_l[balance]
                if count == 0 and length == 0:
                    continue
                target = balance + delta
                dst_w[target] = (dst_w[target] + count) % MOD
                dst_l[target] = (dst_l[target] + length + count) % MOD
        ways, lengths = nw, nl
    return (lengths[3][0] - 2 * ways[3][0]) % MOD


def solve(problem: str, input_text: str) -> str:
    """返回每个 testcase 一行答案，始终带末尾换行。"""
    tests = _parse(problem, input_text)
    if problem == "I":
        answers = [_answer_i(s) for s in tests]
    elif problem == "J":
        answers = [_answer_j(*test) for test in tests]
    elif problem == "K":
        answers = [_answer_k(a) for a in tests]
    else:
        answers = [_answer_l(s) for s in tests]
    return "\n".join(map(str, answers)) + "\n"


def _input(problem: str, tests: list) -> str:
    lines = [str(len(tests))]
    for test in tests:
        if problem in ("I", "L"):
            lines.extend((str(len(test)), test))
        elif problem == "J":
            lines.append(" ".join(map(str, test)))
        else:
            lines.extend((str(len(test)), " ".join(map(str, test))))
    return "\n".join(lines) + "\n"


def _random_rbs(pairs: int, rng: random.Random) -> str:
    left = right = pairs
    balance = 0
    result = []
    while left or right:
        if left and (balance == 0 or rng.randrange(left + right) < left):
            result.append("(")
            left -= 1
            balance += 1
        else:
            result.append(")")
            right -= 1
            balance -= 1
    return "".join(result)


def _mirror(s: str) -> str:
    return s[::-1].translate(str.maketrans("()", ")("))


def _fixed(problem: str, full: bool):
    """yield 保证小 count 不创建未请求的满尺寸数据。"""
    big = 200000 if full else 200
    many = 10000 if full else 30
    if problem == "I":
        yield ["()", "(()(()))", "(())()"], "sample", ("sample",)
        yield ["()", "(())", "()()", "(()())", "()(())", "()()()"], "tiny", ("tiny", "counterexample")
        yield ["(" * q + ")" * q + "()" * r for q in range(1, 8) for r in range(3)], "threshold", ("threshold",)
        yield ["()"] * many, "max-T", ("max-T", "repeated", "short")
        yield ["(" * (big // 2) + ")" * (big // 2)], "nested", ("max-sum", "nested", "no-solution")
        yield ["()" * (big // 2)], "alternating", ("max-sum", "alternating")
        # 固定首段 q，使 q 与 n/2 的差恰为 1 或 2。
        for r in (1, 2):
            q = big // 2 - r
            yield ["(" * q + ")" * q + "()" * r], f"threshold-{r}", ("max-sum", "threshold")
        yield ["()" * 10] * many, "T-and-sum", ("max-T", "max-sum", "repeated")
        s = "(()())()(()(()))"
        yield [s, _mirror(s), s, _mirror(s)], "reflection", ("symmetry", "repeated")
    elif problem == "J":
        sample_limit = 100000 if full else 100
        yield [(3, 1, 3), (3, 3, 2), (4, 2, 2), (3, 2, 1), (4, 3, 3), (7, 7, 4), (sample_limit, 10**9, sample_limit)], "sample", ("sample", "large-m")
        yield [(1, m, 1) for m in (1, 2, 10**9)], "single-base", ("tiny", "large-m")
        tests = []
        for n in (3, 4, 7, 12, 17):
            for k in (1, 2, (n + 1) // 2):
                a = min(k - 1, n - k)
                filled = n - 2 + max(k - 1, n - k)
                for m in sorted({1, max(1, 3 * a - 2), max(1, 3 * a - 1), max(1, 3 * a), max(1, filled - 1), max(1, filled), filled + 1}):
                    tests.extend(((n, m, k), (n, m, n + 1 - k)))
        yield tests, "threshold-reflection", ("threshold", "symmetry", "counterexample")
        yield [(1, 1, 1)] * many, "max-T", ("max-T", "short", "repeated")
        limit = 100000 if full else 100
        yield [(limit, 10**9, 1), (limit, 10**9, limit)], "large-m-full", ("max-sum", "max-n", "large-m", "symmetry")
        yield [(limit, limit // 2, 1), (limit, limit // 2, (limit + 1) // 2)], "endpoint-center", ("max-sum", "counterexample")
        yield [(20, (i % 40) + 1, (i % 20) + 1) for i in range(many)], "T-and-sum", ("max-T", "max-sum", "threshold")
    elif problem == "K":
        yield [[1, 2, 3], [1], [10, 3, 4, 7, 4]], "sample", ("sample",)
        yield [[1], [2], [10**9], [1, 1], [2, 2], [1, 2], [1, 1, 2], [1, 1, 1, 2], [1, 2, 3]], "tiny-classification", ("tiny", "threshold", "counterexample")
        yield [[1] * n for n in range(1, 13)], "all-ones-parity", ("all-special", "parity")
        yield [[1] * q + [2] * r for q in range(6) for r in (1, 2, 3)], "ones-threshold", ("threshold", "counterexample")
        yield [[1]] * many, "max-T", ("max-T", "repeated", "short")
        yield [[1] * big], "all-ones-full", ("max-sum", "all-special", "parity")
        yield [[10**9] * big], "all-large-full", ("max-sum", "all-special", "large-value")
        yield [[1] * (big - 1) + [10**9]], "one-large-odd-ones", ("max-sum", "threshold")
        yield [[1] * (big - 2) + [2, 10**9]], "two-large-even-ones", ("max-sum", "threshold")
        yield [[1] * 19 + [2] if i % 2 else [1] * 18 + [2, 10**9] for i in range(many)], "T-and-sum", ("max-T", "max-sum", "parity", "repeated")
        a = [1, 2, 1, 10**9, 3, 1]
        yield [a, a[::-1], sorted(a)], "permutation", ("symmetry",)
    else:
        yield ["(", "()()()", "(())()", "(())()()", "()()())()()(()()()((()"], "sample", ("sample", "illegal", "odd")
        yield ["(", ")", "((", "))", ")(", "()", "(()", "())", "()()", "(())", "()()()", "()(())"], "tiny", ("tiny", "illegal", "odd", "counterexample")
        yield ["(" if i % 2 else ")" for i in range(30)], "max-T-short", ("max-T", "short", "repeated", "illegal")
        limit = 100 if full else 30
        yield ["(" * limit], "all-open", ("max-sum", "all-special", "illegal")
        yield [")" * limit], "all-close", ("max-sum", "all-special", "illegal")
        yield ["(" * (limit // 2) + ")" * (limit // 2)], "nested", ("max-sum", "nested")
        yield ["()" * (limit // 2)], "alternating", ("max-sum", "alternating", "modulo")
        yield [")(" * (limit // 2)], "reverse-alternating", ("max-sum", "illegal", "modulo")
        yield ["(" * q + ")" * q + "()" * r for q in range(1, 4) for r in range(3)], "phase-threshold", ("threshold",)
        yield ["()()()"] * 16 + ["()", "()"] if full else ["()()()"] * 5, "repeated-score", ("max-sum", "repeated")
        s = "(()())()(()(()))"
        yield [s, _mirror(s), ")" + s, s + "("], "reflection-padding", ("symmetry", "illegal", "odd")
        yield ["()("] * 29 + ["(" * 13] if full else ["()("] * 10, "T-and-sum", ("max-T", "max-sum", "odd", "illegal")
        yield ["()" * ((limit - 1) // 2) + "("], "odd-near-limit", ("odd", "illegal", "modulo")


def _random_tests(problem: str, rng: random.Random, full: bool) -> list:
    # 补充案刻意不取满总长度：默认 20 案生成/求答案都很轻。
    if problem == "I":
        return [_random_rbs(rng.randint(1, 500 if full else 20), rng)
                for _ in range(rng.randint(1, 20 if full else 8))]
    if problem == "J":
        tests = []
        for _ in range(rng.randint(1, 30 if full else 8)):
            n = rng.randint(1, 3000 if full else 30)
            k = rng.choice((1, n, (n + 1) // 2, rng.randint(1, n)))
            a = min(k - 1, n - k)
            m = rng.choice((1, 10**9, rng.randint(1, 3 * n), max(1, 3 * a + rng.randint(-2, 2))))
            tests.append((n, m, k))
        return tests
    if problem == "K":
        tests = []
        for _ in range(rng.randint(1, 20 if full else 8)):
            n = rng.randint(1, 500 if full else 25)
            mode = rng.randrange(4)
            if mode == 0:
                a = [1] * n
            elif mode == 1:
                a = [rng.choice((2, 3, 10**9)) for _ in range(n)]
            else:
                a = [1 if rng.randrange(3) else rng.randint(2, 10**9) for _ in range(n)]
            rng.shuffle(a)
            tests.append(a)
        return tests
    budget = rng.randint(10, 100 if full else 30)
    tests = []
    while budget and len(tests) < 30:
        n = rng.randint(1, budget)
        mode = rng.randrange(5)
        if mode == 0 and n >= 2:
            s = _random_rbs(n // 2, rng) + ("(" if n % 2 else "")
        elif mode == 1:
            s = rng.choice("()") * n
        else:
            s = "".join(rng.choice("()") for _ in range(n))
        tests.append(s)
        budget -= n
    return tests


def generate(problem: str, count: int, rng: random.Random, full: bool = True) -> list[Case]:
    """生成恰好 count 份完整合法原题输入；推荐默认调用 count=20。"""
    _problem(problem)
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError("count must be a nonnegative integer")
    result = []
    fixed = iter(_fixed(problem, full))
    for i in range(count):
        try:
            tests, label, tags = next(fixed)
        except StopIteration:
            tests = _random_tests(problem, rng, full)
            label, tags = f"random-{i + 1:02d}", ("random",)
        text = _input(problem, tests)
        # solve 共用严格解析，以免生成约束错误的文件。
        result.append(Case(text, solve(problem, text), f"{problem}-{label}",
                           tags + (("full",) if full else ("small",))))
    return result


def self_check() -> None:
    """样例、严格校验与真正按题意的小规模独立暴力；不写文件。"""
    samples = {
        "I": (["()", "(()(()))", "(())()"], "-1\n6\n-1\n"),
        "J": ([(3, 1, 3), (3, 3, 2), (4, 2, 2), (3, 2, 1), (4, 3, 3), (7, 7, 4), (100000, 10**9, 100000)], "2\n3\n3\n2\n3\n6\n100000\n"),
        "K": ([[1, 2, 3], [1], [10, 3, 4, 7, 4]], "Doubao\nDeepseek\nDeepseek\n"),
        "L": (["(", "()()()", "(())()", "(())()()", "()()())()()(()()()((()"], "0\n4\n0\n22\n563070\n"),
    }
    for p, (tests, expected) in samples.items():
        assert solve(p, _input(p, tests)) == expected, (p, "sample")

    def subsequences(s):
        for mask in range(1, 1 << len(s)):
            yield "".join(c for i, c in enumerate(s) if mask >> i & 1)

    @lru_cache(None)
    def score(s):
        original = s.translate(str.maketrans("()", "10"))
        best = 0
        for t in subsequences(s):
            if _legal(t) and t.translate(str.maketrans("()", "10")) > original:
                best = max(best, len(t))
        return best

    for n in range(1, 9):
        for chars in product("()", repeat=n):
            s = "".join(chars)
            if _legal(s):
                assert _answer_i(s) == (score(s) or -1), ("I", s)
            expected = sum(score(t) for t in subsequences(s) if _legal(t))
            assert _answer_l(s) == expected % MOD, ("L", s)

    @lru_cache(None)
    def nim(state):
        if not state:
            return False
        # 对手选堆：每一堆都必须有一个取法能令后继为败态。
        for i, size in enumerate(state):
            if not any(not nim(tuple(sorted(state[:i] + state[i + 1:] + ((remain,) if remain else ()))))
                       for remain in range(size)):
                return False
        return True

    for n in range(1, 7):
        for state in combinations_with_replacement(range(1, 5), n):
            assert (_answer_k(list(state)) == "Deepseek") == nim(state), ("K", state)

    # J 真正模拟全部合法移动（含0名），不使用答案公式作参考。
    for n in range(1, 6):
        for k in range(1, n + 1):
            initial = tuple(int(i == k - 1) for i in range(n))
            states = {initial}
            for m in range(1, 7):
                following = set()
                for state in states:
                    idle = list(state)
                    idle[k - 1] += 1
                    following.add(tuple(idle))
                    for i, units in enumerate(state):
                        for j in (i - 1, i + 1):
                            if not 0 <= j < n:
                                continue
                            for moved in range(1, units + 1):
                                after = list(state)
                                after[i] -= moved
                                after[j] += moved
                                after[k - 1] += 1
                                following.add(tuple(after))
                states = following
                expected = max(sum(x > 0 for x in state) for state in states)
                assert _answer_j(n, m, k) == expected, ("J", n, m, k)

    invalid = {
        "I": ["0\n", "1\n3\n(()\n", "1\n2\n)(\n", "1\n2\n(a\n", "1\n4\n()\n", "1\n2\n()\nextra", "1\n2\n", "10001\n"],
        "J": ["1\n0 1 1\n", "1\n2 0 1\n", "1\n2 1000000001 1\n", "1\n2 1 3\n", "1\n2 1 1 0\n", "1\n100001 1 1\n", "3\n100000 1 1\n100000 1 1\n1 1 1\n"],
        "K": ["1\n1\n0\n", "1\n1\n1000000001\n", "1\n2\n1\n", "1\n1\n1 2\n", "1\n200001\n"],
        "L": ["31\n", "1\n0\n", "1\n101\n", "1\n2\n(a\n", "1\n3\n()\n", "2\n100\n" + "(" * 100 + "\n1\n(\n"],
    }
    for p, texts in invalid.items():
        for text in texts:
            try:
                validate(p, text)
            except ValueError:
                pass
            else:
                raise AssertionError((p, "accepted invalid input", text))
    validate("L", "3\n1\n)\n3\n(((\n3\n)(|\n".replace("|", ")"))
    for p in PROBLEMS:
        for full in (False, True):
            assert generate(p, 0, random.Random(42), full) == []
            for count in (1, 3, 20):
                cases = generate(p, count, random.Random(42), full)
                assert len(cases) == count
                assert cases == generate(p, count, random.Random(42), full)
                for case in cases:
                    validate(p, case.input_text)
                    assert case.output_text == solve(p, case.input_text)
                    assert case.input_text.endswith("\n") and case.output_text.endswith("\n")
                    assert isinstance(case.tags, tuple)
    score.cache_clear()
    nim.cache_clear()

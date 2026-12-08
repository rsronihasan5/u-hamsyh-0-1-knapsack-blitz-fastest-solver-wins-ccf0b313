# 0/1 Knapsack Blitz: Fastest Solver Wins
#
# Exact solver, written from scratch. Standard library only (os, bisect).
# Reads the batch from /input/<id>.in, writes one answer per case to
# /output/<id>.out. Deterministic: same input -> byte-identical output.
#
# Method picked per case (n = usable items, i.e. weight <= W and value > 0):
#   * total usable weight <= W            -> answer is the total value
#   * n <= 30 and MITM cheapest          -> meet in the middle
#   * n*W small                           -> DP over capacities
#   * n*total-value small                 -> DP over values (min weight)
#   * otherwise (cannot happen per the rules) -> Pareto-frontier fallback
# Before dispatch, items are pruned exactly: per weight w, an optimal
# solution holds at most W//w items of that weight and they must be the
# highest-valued ones, so only the top W//w per weight class are kept.
# This collapses the big structured cases (e.g. 20,000 items over W=60
# collapse to at most ~281 survivors).

import os
from bisect import bisect_right

INF = 1 << 62


def cap_dp(items, W):
    """DP over capacities. dp[c] = best value with weight exactly <= c."""
    dp = [0] * (W + 1)
    for wi, vi in items:
        dp[wi:] = [a if a >= b + vi else b + vi
                   for a, b in zip(dp[wi:], dp)]
    return dp[W]


def val_dp(items, W, tv):
    """DP over values. dp[v] = least weight achieving value v."""
    dp = [INF] * (tv + 1)
    dp[0] = 0
    for wi, vi in items:
        dp[vi:] = [a if a <= b + wi else b + wi
                   for a, b in zip(dp[vi:], dp)]
    for v in range(tv, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def mitm(items, W):
    """Meet in the middle: split, enumerate subsets, prefix-max + bisect."""
    n = len(items)
    h = n // 2
    left = [(0, 0)]
    for wi, vi in items[:h]:
        left += [(w + wi, v + vi) for w, v in left if w + wi <= W]
    right = [(0, 0)]
    for wi, vi in items[h:]:
        right += [(w + wi, v + vi) for w, v in right if w + wi <= W]
    # Pareto-prune the left list: sort by weight, keep one max value per
    # weight, then keep only pairs whose value beats every lighter pair.
    left.sort()
    ws = []
    best = []
    mv = -1
    pw = -1
    cv = -1
    for w, v in left:
        if w != pw:
            if pw != -1 and cv > mv:
                ws.append(pw)
                best.append(cv)
                mv = cv
            pw = w
            cv = v
        elif v > cv:
            cv = v
    if pw != -1 and cv > mv:
        ws.append(pw)
        best.append(cv)
    ans = 0
    for w, v in right:
        k = bisect_right(ws, W - w) - 1
        if k >= 0:
            s = v + best[k]
            if s > ans:
                ans = s
    return ans


def frontier(items, W):
    """Pareto-frontier solver (fallback): list of non-dominated pairs."""
    fr = [(0, 0)]
    for wi, vi in items:
        cand = [(w + wi, v + vi) for w, v in fr if w + wi <= W]
        merged = fr + cand
        merged.sort()
        new = []
        mv = -1
        pw = -1
        cv = -1
        for w, v in merged:
            if w != pw:
                if pw != -1 and cv > mv:
                    new.append((pw, cv))
                    mv = cv
                pw = w
                cv = v
            elif v > cv:
                cv = v
        if pw != -1 and cv > mv:
            new.append((pw, cv))
        fr = new
    return fr[-1][1]


def solve_case(nums, idx, n_items, W):
    """Solve one case; nums is the flat int list, idx the read position.
    Returns (answer, new_idx)."""
    items = []
    ap = items.append
    tw = 0
    tv = 0
    for _ in range(n_items):
        w = nums[idx]
        v = nums[idx + 1]
        idx += 2
        if w <= W and v:
            ap((w, v))
            tw += w
            tv += v
    if not items:
        return 0, idx
    if tw <= W:
        return tv, idx
    # Exact prune: per weight w, an optimal solution holds at most W//w
    # items of that weight, and they must be the highest-valued ones
    # (swap any lower-valued one for a higher-valued one of the same
    # weight). So keep only the top W//w items of each weight class.
    # NOTE: plain item dominance ("lighter and worth at least as much")
    # is NOT valid for 0/1 knapsack -- the dominating item may already
    # be in the optimal set alongside the dominated one.
    items.sort()
    pruned = []
    pa = pruned.append
    tv2 = 0
    i = 0
    m = len(items)
    while i < m:
        w = items[i][0]
        j = i
        while j < m and items[j][0] == w:
            j += 1
        k = W // w
        if j - i > k:
            for t in range(j - k, j):
                pa(items[t])
                tv2 += items[t][1]
        else:
            for t in range(i, j):
                pa(items[t])
                tv2 += items[t][1]
        i = j
    n2 = len(pruned)
    c_cap = n2 * W
    c_val = n2 * tv2
    c_mitm = None
    if n2 <= 34:
        c_mitm = (1 << (n2 // 2)) + (1 << (n2 - n2 // 2))
    # Pick the cheapest applicable method. MITM cost is weighted up x3 to
    # cover its sorts and bisects, which the raw subset count understates.
    if c_mitm is not None and 3 * c_mitm <= c_cap and 3 * c_mitm <= c_val:
        return mitm(pruned, W), idx
    if c_cap <= c_val and c_cap <= 2000000:
        return cap_dp(pruned, W), idx
    if c_val <= 2000000:
        return val_dp(pruned, W, tv2), idx
    if c_mitm is not None:
        return mitm(pruned, W), idx
    if c_cap <= c_val:
        return cap_dp(pruned, W), idx
    return frontier(pruned, W), idx


def main():
    names = os.listdir('/input')
    names.sort()
    fn = names[0]
    stem = fn[:-3] if fn.endswith('.in') else fn
    with open('/input/' + fn, 'rb') as f:
        data = f.read()
    nums = list(map(int, data.split()))
    out = []
    if nums:
        t = nums[0]
        idx = 1
        for _ in range(t):
            n = nums[idx]
            w = nums[idx + 1]
            idx += 2
            ans, idx = solve_case(nums, idx, n, w)
            out.append(str(ans))
    os.makedirs('/output', exist_ok=True)
    for name in os.listdir('/output'):
        p = '/output/' + name
        if os.path.isfile(p):
            os.remove(p)
    with open('/output/' + stem + '.out', 'wb') as f:
        f.write(('\n'.join(out) + '\n').encode() if out else b'')


main()

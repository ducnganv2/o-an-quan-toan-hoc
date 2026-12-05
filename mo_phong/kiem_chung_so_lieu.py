"""Chạy lại toàn bộ số liệu dùng trong kịch bản. python3 kiem_chung_so_lieu.py"""
import random, statistics as st, time
from collections import Counter
from oanquan_sim import *

s0 = new_state()

print("=" * 72)
print("1. MƯỜI NƯỚC MỞ MÀN")
for sq, d in legal_moves(s0):
    ns, info = apply_move(s0, sq, d)
    print(f"  ô {lab(sq):2d} {'thuận' if d > 0 else 'ngược'}: {info['sows']} lượt rải, {info['dropped']} viên, "
          f"ăn {info['captured']:2d} điểm ở ô {lab(info['captures'][0][0])}")

print("=" * 72)
print("2. SỐ CHUỖI NƯỚC ĐI THEO ĐỘ SÂU (bản C oaq.c đếm tới nước 11)")
def perft(s, depth):
    s = prepare(s)
    if is_over(s): return 0
    mv = legal_moves(s)
    if depth == 1: return len(mv)
    return sum(perft(apply_move(s, sq, d)[0], depth - 1) for sq, d in mv)
for k in range(1, 8):
    print(f"  nước {k}: {perft(s0, k):,}")

print("=" * 72)
print("3. 100.000 VÁN NGẪU NHIÊN")
random.seed(20261204)
G = 100_000
lengths, branch, sows = [], [], []
inf = unfinished = 0
for g in range(G):
    s = new_state(); n = 0
    while not is_over(s):
        s = prepare(s)
        mv = legal_moves(s); branch.append(len(mv))
        sq, d = random.choice(mv)
        s, info = apply_move(s, sq, d); n += 1
        sows.append(info["sows"])
        if info["infinite"]: inf += 1; break
        if n > 5000: unfinished += 1; break
    lengths.append(n)
c = Counter(sows); tot = sum(c.values())
print(f"  nước rải không dừng: {inf}; ván chưa xong sau 5000 nước: {unfinished}")
print(f"  độ dài ván: trung bình {st.mean(lengths):.1f} nước, trung vị {st.median(lengths):.0f}, dài nhất {max(lengths)}")
print(f"  số nước hợp lệ mỗi lượt: trung bình {st.mean(branch):.2f}")
print(f"  số lượt rải trong một nước: trung bình {st.mean(sows):.2f}, nhiều nhất {max(sows)}; "
      f"1 lượt {100*c[1]/tot:.1f}%, từ 2 lượt trở lên {100*(tot-c[1])/tot:.1f}%")

print("=" * 72)
print("4. DỜI MỘT VIÊN SỎI SANG Ô BÊN CẠNH (20.000 ván ngẫu nhiên, mọi thế cờ)")
random.seed(7)
DAN_SQ = [i for i in range(12) if i not in QUAN]
tot = chg = samples = 0
by = {}
for g in range(20000):
    s = new_state(); n = 0
    while not is_over(s) and n < 400:
        s = prepare(s)
        sq, d = random.choice(legal_moves(s))
        dan, quan, score, debt, turn = s
        ns, inf0 = apply_move(s, sq, d)
        samples += 1
        k = min(inf0["sows"], 4)
        for x in DAN_SQ:
            if dan[x] == 0 or x == sq: continue        # không đụng tới ô đang bốc
            for y in ((x + 1) % 12, (x - 1) % 12):
                if y == sq or y in QUAN: continue
                d2 = list(dan); d2[x] -= 1; d2[y] += 1
                _, inf2 = apply_move((tuple(d2), quan, score, debt, turn), sq, d)
                diff = inf0["captured"] != inf2["captured"]
                tot += 1; chg += diff
                t = by.setdefault(k, [0, 0]); t[0] += 1; t[1] += diff
        s = ns; n += 1
print(f"  {samples:,} thế cờ, {tot:,} lần dời; số điểm ăn được thay đổi: {100*chg/tot:.1f}%")
for k in sorted(by):
    print(f"    nước gốc rải {k}{' lượt trở lên' if k == 4 else ' lượt'}: {100*by[k][1]/by[k][0]:.1f}%")

print("=" * 72)
print("5. MINIMAX: ĐIỂM CHÊNH (bạn - đối thủ) CỦA 10 NƯỚC MỞ MÀN THEO SỐ NƯỚC NHÌN TRƯỚC")
print("   cột: ô8+ ô8- ô7+ ô7- ô6+ ô6- ô5+ ô5- ô4+ ô4-   (bản C oaq.c chạy tới 17)")
def mm(s, depth):
    s = prepare(s)
    if is_over(s):
        a, b = final_scores(s); return a - b
    if depth == 0: return s[2][0] - s[2][1]
    vals = [mm(apply_move(s, sq, d)[0], depth - 1) for sq, d in legal_moves(s)]
    return max(vals) if s[4] == 0 else min(vals)
for depth in range(1, 7):
    print(f"  {depth}:", [mm(apply_move(s0, sq, d)[0], depth - 1) for sq in A_SQ for d in (1, -1)])

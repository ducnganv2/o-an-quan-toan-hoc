"""
Mô phỏng Ô ăn quan cho kịch bản nganj.
Dùng để kiểm chứng số liệu và xuất dữ liệu từng bước cho Manim.

ĐÁNH SỐ Ô theo mặt đồng hồ (0..11; số 12 trên hình = 0 trong phép tính):
    Quan trái = 9, quan phải = 3
    Hàng trên (B, đối thủ), trái -> phải: 10, 11, 0 (tức 12), 1, 2
    Hàng dưới (A, "bạn"),   trái -> phải:  8,  7, 6,          5, 4
    chieu = +1: thuận chiều kim đồng hồ (cộng); chieu = -1: ngược chiều (trừ)

LUẬT (bản cơ bản, không có "quan non"):
  - Mỗi ô dân 5 dân, mỗi ô quan 1 quan. Quan = 10 điểm, dân = 1 điểm. Tổng 70.
  - Tới lượt: chọn 1 ô dân có quân bên mình, bốc hết, rải mỗi ô 1 quân theo
    chiều tuỳ chọn, bắt đầu từ ô kế bên. Rải qua cả ô quan và ô vừa bốc.
  - Rải hết, xét ô liền sau viên cuối:
      * ô dân có quân   -> bốc hết ô đó, rải tiếp cùng chiều
      * ô quan có quân  -> mất lượt
      * ô trống (dân hay quan) rồi tới ô có quân -> ăn ô có quân đó;
        sau đó nếu lại "ô trống rồi ô có quân" thì ăn tiếp (ăn liên hoàn)
      * hai ô trống liên tiếp -> mất lượt
  - Tới lượt mà 5 ô của mình đều trống: lấy 5 dân đã ăn rải lại mỗi ô 1 dân
    (thiếu thì vay đối phương).
  - Hết ván khi cả hai ô quan không còn gì; dân còn lại bên nào thuộc bên đó.

TRẠNG THÁI: (dan[12], quan_con[2] theo thứ tự ô 3 rồi ô 9, diem[2], vay[2], luot)
"""
from __future__ import annotations

N = 12
QUAN = (3, 9)
A_SQ = (8, 7, 6, 5, 4)      # hàng dưới, trái -> phải
B_SQ = (10, 11, 0, 1, 2)    # hàng trên, trái -> phải
OWN = {0: A_SQ, 1: B_SQ}    # người chơi 0 = A, 1 = B
QUAN_VALUE = 10
MAX_SOWS = 10_000           # chặn vòng lặp vô hạn (nếu có)


def new_state():
    dan = [5] * N
    dan[3] = 0
    dan[9] = 0
    return (tuple(dan), (1, 1), (0, 0), (0, 0), 0)


def has_any(dan, quan, i):
    if i == 3:
        return dan[i] > 0 or quan[0] > 0
    if i == 9:
        return dan[i] > 0 or quan[1] > 0
    return dan[i] > 0


def legal_moves(state):
    dan, quan, score, debt, turn = state
    return [(sq, d) for sq in OWN[turn] if dan[sq] > 0 for d in (+1, -1)]


def need_reseed(state):
    dan, quan, score, debt, turn = state
    return all(dan[sq] == 0 for sq in OWN[turn])


def reseed(state):
    """Rải lại 5 dân từ kho điểm (thiếu thì vay đối phương)."""
    dan, quan, score, debt, turn = state
    dan, score, debt = list(dan), list(score), list(debt)
    if score[turn] < 5:
        lack = 5 - score[turn]
        score[turn] += lack
        score[1 - turn] -= lack
        debt[turn] += lack
    score[turn] -= 5
    for sq in OWN[turn]:
        dan[sq] = 1
    return (tuple(dan), quan, tuple(score), tuple(debt), turn)


def prepare(state):
    """Gọi trước khi lấy nước hợp lệ: rải lại nếu 5 ô đều trống."""
    if not is_over(state) and need_reseed(state):
        return reseed(state)
    return state


def is_over(state):
    dan, quan, score, debt, turn = state
    return quan == (0, 0) and dan[3] == 0 and dan[9] == 0


def final_scores(state):
    dan, quan, score, debt, turn = state
    a = score[0] + sum(dan[sq] for sq in A_SQ)
    b = score[1] + sum(dan[sq] for sq in B_SQ)
    return a, b


def apply_move(state, sq, d, trace=None):
    """Thực hiện 1 nước. Trả về (trạng_thái_mới, thông_tin).

    trace: nếu là list thì ghi lại từng sự kiện để dựng hoạt hình:
        ("boc", o, so_quan)                    bốc quân ở ô o
        ("tha", o)                             thả 1 viên vào ô o
        ("rai_tiep", o, so_quan)               bốc ô kế tiếp để rải tiếp
        ("an", o_trong, o_bi_an, dan, quan)    ăn quân
        ("dung", ly_do, o)                     kết thúc lượt
    """
    dan, quan, score, debt, turn = state
    dan, quan, score = list(dan), list(quan), list(score)
    assert sq in OWN[turn] and dan[sq] > 0
    info = {"sows": 0, "dropped": 0, "captured": 0, "captured_quan": 0,
            "captures": [], "sow_list": [], "infinite": False, "end": None}

    hand = dan[sq]
    dan[sq] = 0
    pos = sq
    start = sq
    if trace is not None:
        trace.append(("boc", sq, hand))
    while True:
        info["sows"] += 1
        n = hand
        while hand > 0:
            pos = (pos + d) % N
            dan[pos] += 1
            hand -= 1
            info["dropped"] += 1
            if trace is not None:
                trace.append(("tha", pos))
        info["sow_list"].append((start, n, pos))   # (ô bốc, số viên, ô cuối)
        if info["sows"] > MAX_SOWS:
            info["infinite"] = True
            break
        nxt = (pos + d) % N
        if nxt in QUAN:
            if has_any(dan, quan, nxt):
                info["end"] = ("gap_quan", nxt)
                if trace is not None:
                    trace.append(("dung", "gap_quan", nxt))
                break
            # ô quan trống -> coi như ô trống, xét ăn bên dưới
        elif dan[nxt] > 0:
            hand = dan[nxt]
            dan[nxt] = 0
            pos = nxt
            start = nxt
            if trace is not None:
                trace.append(("rai_tiep", nxt, hand))
            continue
        cur = nxt
        ate = False
        while True:
            tgt = (cur + d) % N
            if has_any(dan, quan, cur) or not has_any(dan, quan, tgt):
                break
            got_dan = dan[tgt]
            got_quan = 0
            dan[tgt] = 0
            if tgt == 3 and quan[0]:
                got_quan, quan[0] = 1, 0
            if tgt == 9 and quan[1]:
                got_quan, quan[1] = 1, 0
            pts = got_dan + QUAN_VALUE * got_quan
            score[turn] += pts
            info["captured"] += pts
            info["captured_quan"] += got_quan
            info["captures"].append((tgt, got_dan, got_quan))
            ate = True
            if trace is not None:
                trace.append(("an", cur, tgt, got_dan, got_quan))
            cur = (tgt + d) % N
        if ate:
            info["end"] = ("an", None)
            if trace is not None:
                trace.append(("dung", "sau_khi_an", cur))
        else:
            info["end"] = ("hai_o_trong", nxt)
            if trace is not None:
                trace.append(("dung", "hai_o_trong", nxt))
        break

    return (tuple(dan), tuple(quan), tuple(score), debt, 1 - turn), info


def lab(sq):
    """Số giờ hiển thị trên hình (0 -> 12)."""
    return 12 if sq == 0 else sq


def show(state):
    dan, quan, score, debt, turn = state
    top = "  ".join(f"{dan[i]:2d}" for i in B_SQ)
    bot = "  ".join(f"{dan[i]:2d}" for i in A_SQ)
    ql = f"[{'Q' if quan[1] else ' '}+{dan[9]}]"
    qr = f"[{'Q' if quan[0] else ' '}+{dan[3]}]"
    return (f"        10  11  12   1   2\n"
            f"       {top}\n"
            f"{ql:>6}                    {qr}\n"
            f"       {bot}\n"
            f"         8   7   6   5   4     điểm A={score[0]} B={score[1]} lượt={'AB'[turn]}")


def describe(trace):
    out = []
    for ev in trace:
        if ev[0] == "boc":
            out.append(f"BỐC ô {lab(ev[1])} ({ev[2]} viên):")
        elif ev[0] == "tha":
            out.append(str(lab(ev[1])))
        elif ev[0] == "rai_tiep":
            out.append(f"| RẢI TIẾP ô {lab(ev[1])} ({ev[2]} viên):")
        elif ev[0] == "an":
            out.append(f"| ô {lab(ev[1])} trống -> ĂN ô {lab(ev[2])} ({ev[3]} dân{' + QUAN' if ev[4] else ''})")
        elif ev[0] == "dung":
            out.append(f"| DỪNG: {ev[1]} (ô {lab(ev[2])})")
    return " ".join(out)


def run(state, sq, d, title):
    tr = []
    ns, info = apply_move(state, sq, d, tr)
    print(f"\n### {title}")
    print(show(state))
    print(f"-> bốc ô {lab(sq)}, {'thuận chiều (+)' if d > 0 else 'ngược chiều (-)'}: "
          f"{info['sows']} lượt rải, {info['dropped']} viên, ăn {info['captured']} điểm")
    print(describe(tr))
    print(show(ns))
    return ns


if __name__ == "__main__":
    s0 = new_state()
    s1 = run(s0, 8, +1, "T1. Bạn ăn quan ngay lượt đầu (cảnh 1, 4)")
    run(s1, 0, +1, "T2. Đối thủ đáp trả 21 điểm (cảnh 5)")
    dan, quan, score, debt, turn = s1
    d2 = list(dan); d2[4] -= 1; d2[5] += 1
    run((tuple(d2), quan, score, debt, turn), 0, +1, "T3. Bàn cờ lệch một viên, ô 4 -> ô 5 (cảnh 6)")
    run(s0, 6, +1, "T4. Mở màn ô 6 thuận chiều (cảnh 4, ví dụ tổng quát)")
    run(s0, 6, -1, "T4b. Mở màn ô 6 ngược chiều (cảnh 2)")
    s5 = run(s0, 7, +1, "T5. Mở màn ô 7 thuận chiều (cảnh 8)")
    run(s5, 2, -1, "T6. Đối thủ đáp hay nhất trước mắt sau T5 (cảnh 8)")

# Bản chất toán học đằng sau Ô ăn quan

Mã nguồn và số liệu cho video **"Bản chất toán học đằng sau Ô ăn quan"** của kênh **nganj** (Ngạn).

Mọi con số trong video đều chạy lại được từ thư mục `mo_phong/`.

## Thư mục

| Thư mục | Nội dung |
|---|---|
| `mo_phong/oanquan_sim.py` | Bộ mô phỏng luật chơi (Python) |
| `mo_phong/oaq.c` | Bản C cùng luật, dùng để đếm cây trò chơi và chạy minimax sâu (đối chiếu với bản Python bằng perft) |
| `mo_phong/kiem_chung_so_lieu.py` | Chạy lại toàn bộ số liệu dùng trong video |
| `mo_phong/ket_qua.txt` | Kết quả của lần chạy dùng cho video |

## Bộ luật dùng trong video

Bộ luật phổ biến, theo mô tả trên Wikipedia tiếng Việt. Mỗi vùng có thể chơi khác đôi chút.

- 10 ô dân, mỗi ô 5 dân; 2 ô quan, mỗi ô 1 quan. Quan tính 10 điểm, dân tính 1 điểm, tổng 70 điểm.
- Đến lượt, chọn một ô dân có sỏi bên mình, bốc hết rồi rải mỗi ô một viên theo chiều tuỳ chọn.
- Rải hết thì xét ô liền sau viên cuối:
  - Ô dân có sỏi: bốc hết, rải tiếp cùng chiều.
  - Ô quan còn sỏi: mất lượt.
  - Một ô trống rồi đến ô có sỏi: ăn ô đó. Nếu lại gặp "ô trống rồi ô có sỏi" thì ăn tiếp.
  - Hai ô trống liên tiếp: mất lượt.
- Đến lượt mà 5 ô của mình đều trống: lấy 5 dân đã ăn rải lại mỗi ô một viên (thiếu thì vay đối phương).
- Hết ván khi cả hai ô quan đều trống; dân còn lại bên nào thuộc bên đó.
- **Không** áp dụng luật "quan non" (video có nhắc riêng luật này ở cảnh Awari).

Số ô đánh theo mặt đồng hồ, từ 0 đến 11 (số 12 trên hình là ô 0 trong phép tính). Quan trái là ô 9, quan phải là ô 3. Hàng của "bạn" từ trái sang phải là 8, 7, 6, 5, 4.

## Chạy lại số liệu

```bash
cd mo_phong
python3 kiem_chung_so_lieu.py          # vài phút
gcc -O2 -o oaq oaq.c
./oaq perft 11                          # số chuỗi nước đi tới độ sâu 11
./oaq open 17                           # minimax 10 nước mở màn, nhìn trước tới 17 nước (lâu)
```

## Kết quả chính

**1. Mười nước mở màn.** Nước nào cũng rải 2 lượt, 10 viên. Ô 8 thuận và ô 4 ngược ăn quan được 11 điểm, tám nước còn lại ăn 6 điểm.

**2. Số chuỗi nước đi theo độ sâu**

| Nước | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Số chuỗi | 10 | 80 | 664 | 5 128 | 38 476 | 278 360 | 1 987 420 |

**3. 100 000 ván ngẫu nhiên.** Không ván nào rải vô hạn. Một ván dài trung bình 28,1 nước (trung vị 25, dài nhất 195). Mỗi lượt có trung bình 5,76 nước hợp lệ. 39,6% số nước phải rải từ 2 lượt trở lên, nhiều nhất 34 lượt.

**4. Dời một viên sỏi sang ô bên cạnh.** Xét 557 854 thế cờ lấy từ 20 000 ván ngẫu nhiên, tổng cộng 3 485 816 lần dời. Trong 33,3% số lần, số điểm ăn được thay đổi. Nước rải càng nhiều lượt thì càng nhạy:

| Nước gốc rải | 1 lượt | 2 lượt | 3 lượt | từ 4 lượt |
|---|---|---|---|---|
| Kết quả thay đổi | 18,3% | 38,4% | 52,0% | 65,7% |

**5. Minimax.** Điểm chênh (bạn trừ đối thủ) khi nhìn trước k nước, giả sử hai bên đều chơi tốt nhất. Các nước đối xứng gương cho cùng giá trị (ô 8 thuận ≡ ô 4 ngược, ô 8 ngược ≡ ô 4 thuận, ô 7 thuận ≡ ô 5 ngược, ô 7 ngược ≡ ô 5 thuận, ô 6 thuận ≡ ô 6 ngược).

| k | Ô 8 thuận (ăn quan) | Ô 8 ngược | Ô 7 thuận | Ô 7 ngược | Ô 6 |
|---|---|---|---|---|---|
| 1 | +11 | +6 | +6 | +6 | +6 |
| 2 | −10 | −7 | 0 | 0 | −15 |
| 3 | −7 | +1 | +14 | +11 | −1 |
| 4 | −12 | −9 | +5 | −5 | −14 |
| 5 | −12 | −2 | +9 | +4 | +3 |
| 6 | −17 | −7 | +8 | −4 | −2 |
| 7 | −15 | −1 | +13 | +3 | +2 |
| 8 | −17 | −4 | +10 | −2 | +1 |
| 9 | −13 | +2 | +12 | +5 | +1 |
| 10 | −15 | −3 | +10 | −2 | −2 |
| 11 | −12 | 0 | +13 | +2 | −1 |
| 12 | −14 | −4 | +11 | −1 | −4 |
| 13 | −12 | 0 | +13 | +2 | −1 |
| 14 | −15 | −1 | +11 | −2 | −3 |
| 15 | −10 | 0 | +14 | +2 | 0 |
| 16 | −14 | −2 | +12 | −1 | −1 |
| 17 | −11 | −2 | +14 | +2 | 0 |

Nước ăn quan ngay (ô 8 thuận) dẫn đầu khi chỉ nhìn 1 nước. Từ k = 5 đến k = 17, nó luôn đứng chót.

Lưu ý: đây là kết quả theo đúng bộ luật trên. Đổi luật (ví dụ thêm "quan non") có thể cho kết quả khác. Đây cũng không phải lời giải trọn vẹn của trò chơi.

## Trích dẫn

> Ngạn (nganj) (2026). *Bản chất toán học đằng sau Ô ăn quan: mô phỏng và phân tích minimax.* Mã nguồn: https://github.com/…

## Giấy phép

MIT. Xem file `LICENSE`.

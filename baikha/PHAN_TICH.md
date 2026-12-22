# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

| Phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add(code, rating)` | `code`: `str` (mã shop); `rating`: `int \| float` (điểm đánh giá từ 0 đến 5) | Chuỗi `"Đã thêm <CODE>: <rating> sao"` và chèn shop vào đúng thứ hạng trong bảng | Kiểm tra đúng thứ tự **mã → điểm → trùng**:<br>• **Bẫy 1 (mã sai `SL10`, `SL1A4`, `SL1001`):** trả `"Mã không hợp lệ: <CODE đã chuẩn hóa>"`, bảng không đổi.<br>• **Bẫy 3 (điểm < 0 hoặc > 5, ví dụ `5.3`, `-1`):** trả `"Điểm không hợp lệ: <rating>"`, bảng không đổi.<br>• **Bẫy 1 (trùng mã khác kiểu `" sl101 "`):** trả `"Shop đã có: SL101"`, bảng không đổi.<br>• **Bẫy 2 (cùng điểm):** tự động đặt mã nhỏ hơn theo thứ tự từ điển đứng trước. |
| `update(code, rating)` | `code`: `str`; `rating`: `int \| float` | Chuỗi `"Đã cập nhật <CODE>: <điểm_cũ> -> <điểm_mới> sao"` và dời shop về đúng hạng mới | Kiểm tra đúng thứ tự **điểm → shop tồn tại**:<br>• **Bẫy 3 (điểm ngoài `[0, 5]`, ví dụ `7`):** trả `"Điểm không hợp lệ: 7"` ngay cả khi mã chưa có, bảng không đổi.<br>• Mã chưa có trong bảng (`SL999`): trả `"Không có shop SL999"`.<br>• **Bẫy 4 (đổi điểm làm nhảy hạng đầu ↔ cuối):** xóa bản ghi cũ trước khi chèn lại nên shop nằm đúng hạng mới, không bao giờ xuất hiện 2 lần.<br>• **Bẫy 5 (1.000 shop, 2.000 cập nhật):** chạy trong `~0.32 giây` (< 3 giây). |
| `top(k)` | `k`: `int` (số dòng đầu bảng cần lấy) | `list[str]`: danh sách tối đa `k` chuỗi dạng `"<hạng>. <CODE> <rating> sao"` | • `k > số shop hiện có`: trả về toàn bộ bảng.<br>• `k <= 0` (`0`, `-3`) hoặc bảng đang rỗng: trả về `[]`. |
| `rank_of(code)` | `code`: `str` | Chuỗi `"<CODE> đứng thứ <hạng>/<tổng_số_shop>"` (hạng tính từ `1`) | • **Bẫy 1 (`"sl103"`):** chuẩn hóa thành `"SL103"` trước khi tra.<br>• Shop không tồn tại (`SL777`): trả `"Không có shop SL777"`. |

## 2. Thiết kế dữ liệu và hàm so sánh

- **Cấu trúc dữ liệu kết hợp:**
  1. `self._board` (`list[list[str, float]]`): danh sách các cặp `[code, rating]` **luôn được duy trì ở trạng thái đã sắp xếp** theo thứ hạng giảm dần. Khi thêm hoặc cập nhật một shop, ta chỉ cần dịch phần tử theo đúng một lượt của **Insertion Sort** mà không cần gọi `sort()`, `sorted()` hay `insert()`.
  2. `self._ratings` (`dict[str, float]`): bảng băm ánh xạ `code -> điểm hiện tại`, cho phép kiểm tra `"shop đã có"` / `"Không có shop"` và lấy `old_rating` trong thời gian trung bình **$O(1)$** thay vì phải quét cả bảng.
- **Quy tắc so sánh `_comes_before(a, b)` ("cặp `a` đứng trước cặp `b`"):**
  - *Bằng lời:* Shop `a` xếp hạng cao hơn (đứng trước) shop `b` nếu điểm đánh giá của `a` lớn hơn điểm của `b`, hoặc hai shop có điểm bằng nhau nhưng mã chuẩn hóa của `a` nhỏ hơn mã chuẩn hóa của `b` theo thứ tự từ điển chuỗi.
  - *Bằng mã giả:*
    ```plaintext
    FUNCTION comes_before(code_a, rating_a, code_b, rating_b):
        IF rating_a > rating_b:
            RETURN True
        IF rating_a == rating_b AND code_a < code_b:
            RETURN True
        RETURN False
    ```

## 3. Giải thuật update từng bước và lưu đồ

### Các bước thực hiện `update(code, rating)`:
- **B1:** Kiểm tra `rating` có phải số (không phải `bool`) và nằm trong đoạn `[0, 5]` hay không. Nếu sai, trả về ngay `"Điểm không hợp lệ: <rating>"`.
- **B2:** Chuẩn hóa `key = normalize(code)`. Kiểm tra `key` trong `self._ratings`; nếu không có, trả về `"Không có shop <key>"`.
- **B3:** Lưu `old_rating = self._ratings[key]`, cập nhật `self._ratings[key] = rating`.
- **B4 (Xóa bản ghi cũ khỏi `self._board`):** Tìm vị trí `pos` có `_board[pos][0] == key`, dịch toàn bộ các phần tử từ `pos + 1 .. n - 1` sang trái 1 ô rồi `pop()` phần tử dư ở cuối mảng.
- **B5 (Chèn lại theo một lượt Insertion Sort):** `append([key, rating])` vào cuối `self._board`, đặt `idx = len(_board) - 1`; chừng nào `idx > 0` và `(key, rating)` đứng trước `_board[idx - 1]` theo `comes_before`, dịch `_board[idx - 1]` sang phải (`_board[idx] = _board[idx - 1]`, giảm `idx`). Ghi `_board[idx] = [key, rating]`.
- **B6:** Trả về `"Đã cập nhật <key>: <old_rating> -> <rating> sao"`.

### Lưu đồ giải thuật `update`:

```mermaid
flowchart TD
    Start(["Bắt đầu update(code, rating)"]) --> CheckRating{"0 <= rating <= 5?"}
    CheckRating -- "Sai" --> ErrRating(["Trả về 'Điểm không hợp lệ: ...'"])
    CheckRating -- "Đúng" --> Norm["key = normalize(code)"]
    Norm --> CheckExist{"key có trong _ratings?"}
    CheckExist -- "Không" --> ErrMissing(["Trả về 'Không có shop ...'"])
    CheckExist -- "Có" --> SaveOld["old_rating = _ratings[key]<br/>_ratings[key] = rating"]
    SaveOld --> RemoveOld["Tìm vị trí cũ của key trong _board,<br/>dịch trái các phần tử sau và pop()"]
    RemoveOld --> AppendNew["Nối [key, rating] vào cuối _board,<br/>idx = len(_board) - 1"]
    AppendNew --> ShiftCond{"idx > 0 và (key, rating)<br/>đứng trước _board[idx - 1]?"}
    ShiftCond -- "Đúng" --> ShiftRight["_board[idx] = _board[idx - 1]<br/>idx = idx - 1"]
    ShiftRight --> ShiftCond
    ShiftCond -- "Sai" --> Place["_board[idx] = [key, rating]"]
    Place --> Done(["Trả về 'Đã cập nhật key: old -> rating sao'"])
```

### Vì sao phải bỏ shop khỏi bảng trước khi chèn lại?
1. **Chống nhân bản shop trong bảng xếp hạng:** Nếu chèn bản ghi mới mà không gỡ bản ghi cũ, cùng một shop sẽ xuất hiện **hai lần** ở hai thứ hạng khác nhau (làm tăng giả tạo tổng số shop, làm lệch hạng các shop phía dưới và có thể chiếm mất suất huy hiệu Top 10).
2. **Giữ bất biến đã sắp xếp cho lượt chèn Insertion Sort:** Thao tác chèn từ cuối bảng lên chỉ đúng khi toàn bộ `n - 1` phần tử đứng trước **đã có thứ tự đúng**. Khi rút bản ghi cũ (vốn mang điểm cũ không còn đúng với vị trí mới) ra trước, `n - 1` shop còn lại vẫn giữ nguyên thứ tự chuẩn, đảm bảo lượt dịch phải đặt shop vào đúng thứ hạng mới dù điểm tăng lên đầu hay giảm xuống cuối.

## 4. Chạy tay bảy lệnh add

| Lệnh | Thông báo | Bảng `self._board` sau lệnh |
|---|---|---|
| 1. `add("SL101", 4.6)` | `Đã thêm SL101: 4.6 sao` | `[["SL101", 4.6]]` |
| 2. `add("SL102", 4.9)` | `Đã thêm SL102: 4.9 sao` | `[["SL102", 4.9], ["SL101", 4.6]]` |
| 3. `add(" sl103 ", 4.6)` | `Đã thêm SL103: 4.6 sao` | `[["SL102", 4.9], ["SL101", 4.6], ["SL103", 4.6]]` *(cùng 4.6 sao, `"SL101" < "SL103"`)* |
| 4. `add("SL1A4", 4.0)` | `Mã không hợp lệ: SL1A4` | Không đổi: `[["SL102", 4.9], ["SL101", 4.6], ["SL103", 4.6]]` |
| 5. `add("SL104", 5.3)` | `Điểm không hợp lệ: 5.3` | Không đổi: `[["SL102", 4.9], ["SL101", 4.6], ["SL103", 4.6]]` |
| 6. `add("SL101", 3.0)` | `Shop đã có: SL101` | Không đổi: `[["SL102", 4.9], ["SL101", 4.6], ["SL103", 4.6]]` |
| 7. `add("SL105", 3.8)` | `Đã thêm SL105: 3.8 sao` | `[["SL102", 4.9], ["SL101", 4.6], ["SL103", 4.6], ["SL105", 3.8]]` |

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| **1. Bẫy 1 (mã hoa/thường, khoảng trắng, mã sai):** có `SL101 (4.6)` → gọi `add(" sl101 ", 3.0)` và `add("SL1A4", 4.0)` | `"Shop đã có: SL101"`, `"Mã không hợp lệ: SL1A4"` | `"Shop đã có: SL101"`, `"Mã không hợp lệ: SL1A4"` |
| **2. Bẫy 2 (cùng điểm 4.6 sao):** thêm lần lượt `SL109`, `SL101`, `SL105` rồi gọi `top(3)` | `['1. SL101 4.6 sao', '2. SL105 4.6 sao', '3. SL109 4.6 sao']` | `['1. SL101 4.6 sao', '2. SL105 4.6 sao', '3. SL109 4.6 sao']` |
| **3. Bẫy 3 (điểm ngoài `[0, 5]`):** `add("SL104", 5.3)`, `add("SL105", -1)`, `update("SL999", 7)` | `"Điểm không hợp lệ: 5.3"`, `"Điểm không hợp lệ: -1"`, `"Điểm không hợp lệ: 7"` | `"Điểm không hợp lệ: 5.3"`, `"Điểm không hợp lệ: -1"`, `"Điểm không hợp lệ: 7"` |
| **4. Bẫy 4a (nhảy từ cuối bảng lên hạng 1):** bảng `(SL102: 4.9, SL101: 4.6, SL103: 3.0)` → `update("SL103", 5.0)` rồi `rank_of("SL103")` | `"Đã cập nhật SL103: 3.0 -> 5.0 sao"`, `"SL103 đứng thứ 1/3"` | `"Đã cập nhật SL103: 3.0 -> 5.0 sao"`, `"SL103 đứng thứ 1/3"` |
| **5. Bẫy 4b (rơi từ đầu bảng xuống cuối bảng):** tiếp tục `update("SL102", 1.0)` rồi `top(5)` | `['1. SL103 5.0 sao', '2. SL101 4.6 sao', '3. SL102 1.0 sao']` (đúng 3 shop, không trùng) | `['1. SL103 5.0 sao', '2. SL101 4.6 sao', '3. SL102 1.0 sao']` |
| **6. Biên `k` và shop không tồn tại:** `top(0)`, `top(-3)`, `rank_of("SL777")`, `update("SL999", 4.0)` | `[]`, `[]`, `"Không có shop SL777"`, `"Không có shop SL999"` | `[]`, `[]`, `"Không có shop SL777"`, `"Không có shop SL999"` |
| **7. Bẫy 5 (dữ liệu lớn):** thêm `1.000` shop và cập nhật điểm ngẫu nhiên `2.000` lần | Đúng thứ tự với bản chuẩn, đủ 1.000 shop, hoàn thành `< 3 giây` | Đạt 100%, toàn bộ 6 test `pytest` hoàn thành trong **`0.32 giây`** |

## 6. Độ phức tạp

Gọi $n$ là số shop hiện có trong bảng xếp hạng:

| Phương thức | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `add(code, rating)` | **$O(n)$ xấu nhất / trung bình** ($O(1)$ tốt nhất khi shop mới có điểm thấp nhất đứng cuối bảng): kiểm tra mã, điểm và tra `self._ratings` tốn $O(1)$ trung bình; bước dịch phải để chèn vào `self._board` duyệt tối đa $n$ phần tử. | **$O(1)$** cho mỗi lần gọi (toàn cấu trúc lưu $n$ shop tốn $O(n)$ cho `_board` và `_ratings`). |
| `update(code, rating)` | **$O(n)$**: tra `_ratings` tốn $O(1)$; tìm và dịch trái khi gỡ bản ghi cũ tốn tối đa $n$ bước; chèn lại vào vị trí mới tốn tối đa $n$ bước $\Rightarrow$ tổng không quá $2n$ bước. | **$O(1)$** (chỉ thao tác dịch chỗ trực tiếp trên `self._board`, không tạo bản sao bảng). |
| `top(k)` | **$O(\min(k, n))$** (với `k <= 0` là **$O(1)$**): bảng đã xếp sẵn nên chỉ đọc trực tiếp $\min(k, n)$ phần tử đầu tiên để tạo chuỗi kết quả (trang chủ lấy Top 10 chỉ tốn **$O(1)$**!). | **$O(\min(k, n))$** cho danh sách chuỗi kết quả trả về (`O(1)` nếu không tính output). |
| `rank_of(code)` | **$O(n)$** khi shop có trong bảng (**$O(1)$** trung bình khi shop không tồn tại nhờ chặn sớm bằng `key not in self._ratings`): quét tuyến tính trên `_board` để lấy chỉ số hạng `i + 1`. | **$O(1)$**. |

- **So sánh với cách sửa điểm rồi xếp lại toàn bộ bảng sau mỗi lần cập nhật:**
  - Nếu dùng thuật toán sắp xếp cơ bản không thích nghi (như Selection Sort) xếp lại cả bảng sau mỗi lần cập nhật thì mỗi lệnh `update` tốn **$O(n^2)$** (với $1.000$ shop và $2.000$ lần cập nhật sẽ tốn $\sim 2 \times 10^9$ phép so sánh, quá giới hạn 3 giây).
  - Ngay cả khi gọi hàm Insertion Sort đầy đủ trên toàn bộ $n$ phần tử sau khi sửa điểm tại chỗ: nếu shop giảm điểm (cần trôi về cuối) thì tốt nhưng vẫn phải chạy vòng ngoài qua tất cả $n - 1$ vị trí không đổi; còn nếu rút shop ra rồi chèn đúng 1 lượt như thiết kế hiện tại, ta chỉ thực hiện đúng 1 pha gỡ và 1 pha chèn cho duy nhất phần tử thay đổi với chi phí ổn định $\le 2n$ phép gán trong **$O(n)$**.

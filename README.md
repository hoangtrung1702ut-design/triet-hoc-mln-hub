# MLN Learning Hub – Ôn tập Triết học Mác – Lênin (SP1031)

Website ôn tập môn Triết học Mác – Lênin – Trường ĐH Bách khoa, ĐHQG-HCM. “Phiên bản Triết học” của [PLDC Learning Hub](https://github.com/hoangtrung1702ut-design/pldc-learning-hub): giữ nguyên kiến trúc, giao diện, cơ chế lưu tiến độ và các bản sửa lỗi; thay nội dung, chương, mã câu hỏi, giải thích và màu nhấn (đỏ đô).

**Website:** https://hoangtrung1702ut-design.github.io/triet-hoc-mln-hub/

- **Ngân hàng câu hỏi:** 213 câu duy nhất (308 lượt trích, gồm đề thi cuối kỳ HK3/2023–2024 mã đề 1494 và 100 câu trắc nghiệm cuối Tài liệu học tập ĐHBK) – 213 trắc nghiệm (22 câu P03 có phương án sai do Claude soạn thêm) (đã bỏ câu tự luận vì môn chỉ thi trắc nghiệm); có chức năng “Đề thi thử” sinh đề theo đúng cấu trúc đề thật (40 câu · 50 phút · 10/17/13 câu theo chương). Chi tiết: `INVENTORY.md`.
- **Câu hỏi tự tạo:** 111 câu trắc nghiệm do Claude soạn từ giáo trình (lưu riêng `bank/gen.json`, nhãn “Câu tự tạo”); có đề kiểm tra riêng và ô “Trộn câu tự tạo” để trộn vào ôn theo chương / đề thi thử khi muốn.
- **Hosting:** GitHub Pages; workflow `.github/workflows/pages.yml` đưa thư mục `site/` lên mỗi khi có thay đổi trên nhánh `main`. Nếu một lần chạy báo lỗi tạm thời (ví dụ “No artifacts named github-pages”), vào tab **Actions** → chọn lần chạy → **Re-run all jobs**.
- **Tài khoản & tiến độ:** dùng chung dự án Supabase `pldc-learning-hub` (bạn bè dùng một tài khoản cho cả hai website). Tiến độ Triết lưu ở bảng riêng `public.progress_mln` (RLS: mỗi người chỉ đọc/ghi dòng của mình), trên trình duyệt lưu ở khóa `mln.v1` – không đụng bảng `public.progress` và khóa `pldc.v1` của PLDC.
- `site/config.js` chỉ chứa URL và khóa **anon** (công khai). Không có khóa service_role trong kho.
- `pages.json` (văn bản giáo trình/slide dùng để kiểm tra số trang tham chiếu) **không** đưa lên kho công khai (`.gitignore`); `build.py` tự bỏ qua bước kiểm tra trang khi thiếu tệp này.

## Cấu trúc

```
site/index.html      giao diện + logic (HTML/CSS/JS thuần)
site/bank.json       ngân hàng câu hỏi đã dựng (sinh bằng build.py)
site/config.js       cấu hình Supabase (khóa anon)
bank/ch1.json …      ngân hàng gốc theo chương – SỬA Ở ĐÂY
build.py             kiểm tra dữ liệu + dựng site/bank.json + stats.json + review_list.txt
test/e2e.py          kiểm thử Playwright (Supabase giả lập)
supabase_schema.sql  bảng progress_mln + 4 chính sách RLS
INVENTORY.md         báo cáo kiểm kê
```

## Thêm / sửa câu hỏi

1. Mở `bank/chN.json`, thêm một đối tượng. Mã câu bắt đầu bằng chữ cái của chương: `K` (Chương 1), `B` (Chương 2), `L` (Chương 3) – **không đổi mã câu đã có** (tiến độ người dùng gắn với mã).

```json
{"id":"B37","ch":2,"tp":"Các quy luật cơ bản (khái niệm quy luật, lượng – chất, phủ định)","ty":"mcq","d":2,
 "q":"Nội dung nguyên văn","o":["A","B","C","D"],"a":0,"st":"v",
 "srcAns":"A (đề …)","e":"Giải thích bản chất","w":["vì sao A đúng","vì sao B sai","…","…"],
 "s":["Bước suy luận (câu vận dụng)"],"k":"Kiến thức cần nhớ","law":"Tên khái niệm/luận điểm",
 "ref":[["GT",108],["SL2",65]],"nt":"Ghi chú kiểm chứng (bắt buộc khi st khác v)"}
```

   - `ty`: `mcq`; tự luận dùng `"ty":"essay"` + `model` (đáp án mẫu), không có `o`, `a`, `w`; câu hỏi – đáp thêm `"fmt":"recall"`.
   - `st`: `v` đã kiểm chứng · `r` cần kiểm tra lại · `old` theo giáo trình cũ. `d`: 1 Nhớ · 2 Hiểu · 3 Vận dụng.
   - `ref`: `GT` = giáo trình 2021 (số trang), `SL1`/`SL2` = slide Chương 1/2 (số slide).
2. Khai báo câu trong một nguồn ở `EXAMS` của `build.py` (nếu nguồn xáo phương án, ghi `perm` và `ot`).
3. Chạy `python3 build.py` – script dừng và báo lỗi nếu thiếu trường, sai chỉ số đáp án, số phân tích ≠ số phương án, mã trùng / không khớp chương, câu chưa thuộc nguồn nào, hoán vị sai, trang tham chiếu không tồn tại.
4. Commit `bank/`, `site/bank.json` → GitHub Pages tự cập nhật.

## Kiểm thử

```bash
pip install playwright && playwright install chromium
python3 test/e2e.py        # 70 kiểm tra; sửa executable_path nếu không dùng /usr/bin/google-chrome
```

Bao gồm: tiếp tục lượt dở ở câu tự luận, tải lại trang, chuyển chương (hộp xác nhận), sổ tay câu sai (đúng 2 lần liên tiếp thì rời sổ tay), luyện đề (thứ tự gốc, bảng câu, đồng hồ đếm ngược, nộp bài, khóa sau nộp, hết giờ tự nộp), đồng bộ số liệu các trang, làm toàn bộ 106 câu trong một lượt, phiên hỏng/ID lạ, mất kết nối máy chủ, lỗi tải ngân hàng, bộ hỏi – đáp Chương 3, tìm kiếm không dấu, màn hình 390px.

## Phím tắt

A–D (hoặc 1–4) chọn đáp án · ← → chuyển câu · F đánh dấu · H ẩn/hiện giải thích.

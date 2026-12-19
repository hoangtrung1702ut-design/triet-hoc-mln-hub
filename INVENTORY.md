# Báo cáo kiểm kê ngân hàng câu hỏi – MLN Learning Hub

Môn Triết học Mác – Lênin (SP1031) – Trường ĐH Bách khoa, ĐHQG-HCM. Ngày lập: 19/12/2026.

## 1. Tài liệu đã đọc (7)

| Tài liệu | Dạng | Cách đọc | Dùng để |
|---|---|---|---|
| 6.2021. GIAO TRINH TRIET HOC MAC - LENIN (không chuyên).pdf – 223 trang | PDF có lớp chữ | Trích văn bản từng trang (pdftotext); số trang PDF = số trang in | Kiểm chứng đáp án, căn cứ “tr.”, câu hỏi ôn tập cuối chương |
| TT - Chương 1 - KHAI LUAN VE TRIET HOC.pdf – 42 slide | PDF xuất từ PowerPoint, nhiều chữ trong hình | Văn bản + OCR tiếng Việt (Tesseract vie) toàn bộ 42 trang | Căn cứ “slide” Chương 1 |
| TT - Chuong 2 - CHU NGHIA DUY VAT BIEN CHUNG [Autosaved].pdf – 111 slide | như trên | Văn bản + OCR toàn bộ 111 trang | Căn cứ “slide” Chương 2 |
| 30 câu trắc nghiệm Chương 1 (tệp đính kèm, đáp án tô vàng) | văn bản | đọc trực tiếp | 30 câu |
| 30 câu trắc nghiệm Chương 2 (tệp đính kèm, đáp án tô vàng) | văn bản | đọc trực tiếp | 30 câu |
| bai_tap_tong_hop_triet_hoc_3_chuong_40_cau (1).docx | Word | pandoc | 40 câu (đáp án theo phản hồi LMS) |
| quiz_triet_hoc_mac_lenin_chuong_3_co_dap_an.docx | Word | pandoc | 28 câu Chương 3 (chỉ có đáp án đúng, không có phương án nhiễu) |

Slide Chương 3 không có (giảng viên chưa đăng) → Chương 3 đối chiếu trực tiếp giáo trình tr.129–219.

## 2. Tổng quan

| Chỉ số | Số lượng |
|---|---|
| Lượt câu hỏi trích xuất | 146 |
| Câu trùng đã gộp | 40 |
| **Câu hỏi duy nhất** | **106** |
| Nguồn câu hỏi | 5 |
| Đã kiểm chứng | 102 |
| Cần kiểm tra lại | 4 |
| Theo giáo trình cũ | 0 |

**Theo loại:** Trắc nghiệm 4 phương án: 60 · Tự luận (đáp án mẫu dạng dàn ý): 18 · Hỏi – đáp tự chấm (nguồn không có phương án): 28

**Theo mức độ:** Nhớ 50 · Hiểu 37 · Vận dụng 19

## 3. Theo nguồn

| Nguồn | Số câu | Ghi chú |
|---|---|---|
| 30 câu trắc nghiệm Chương 1 | 30 | Bộ 30 câu có đáp án tô vàng. 20/30 câu cũng có trong bài LMS 40 câu và đáp án trùng khớp hoàn toàn. |
| 30 câu trắc nghiệm Chương 2 | 30 | Bộ 30 câu có đáp án tô vàng. 20/30 câu cũng có trong bài LMS 40 câu và đáp án trùng khớp hoàn toàn. |
| Bài tập tổng hợp – 40 câu (LMS) | 40 | Đáp án theo phản hồi “The correct answer is” của LMS. Tên file ghi “3 chương” nhưng thực tế gồm 20 câu Chương 1 và 20 câu Chương 2 (xáo thứ tự câu và phương án so với hai bộ 30 câu). Đề không ghi thời gian làm bài. |
| 28 câu hỏi – đáp Chương 3 (P03) | 28 | Nguồn chỉ có câu hỏi và đáp án đúng, KHÔNG có các phương án nhiễu A–D. Website không tự bịa phương án: các câu này được ôn theo dạng hỏi – đáp, người học nhớ lại đáp án rồi tự chấm. Đáp án đã đối chiếu giáo trình 2021 (Chương 3 không có slide). |
| Câu hỏi ôn tập cuối chương (Giáo trình 2021) | 18 | 18 câu tự luận ở cuối 3 chương của giáo trình. Đáp án mẫu là dàn ý tóm tắt từ giáo trình, kèm số trang; người học tự chấm đạt/chưa đạt. |

Gộp trùng: 40 câu của bài LMS trùng nguyên văn với 20 câu Chương 1 + 20 câu Chương 2 của hai bộ 30 câu. Mỗi nguồn giữ thứ tự câu và hoán vị phương án riêng (`perm` trong build.py); 2 câu có chữ phương án hơi khác (K13, B19) được lưu nguyên văn theo từng nguồn (`ot`). **40/40 đáp án LMS trùng đáp án tô vàng.**

## 4. Theo chương và chủ đề

### Chương 1. Khái luận về triết học và triết học Mác – Lênin – 35 câu

- Sự ra đời và phát triển của triết học Mác – Lênin: 15
- Vấn đề cơ bản của triết học: 9
- Khái niệm, nguồn gốc và đối tượng của triết học: 6
- Biện chứng và siêu hình: 3
- Đối tượng, chức năng và vai trò của triết học Mác – Lênin: 2

### Chương 2. Chủ nghĩa duy vật biện chứng (vật chất và ý thức; phép biện chứng duy vật; lý luận nhận thức) – 36 câu

- Phạm trù và các cặp phạm trù cơ bản: 7
- Vật chất và phương thức tồn tại của vật chất: 6
- Lý luận nhận thức: 5
- Các quy luật cơ bản (khái niệm quy luật, lượng – chất, phủ định): 4
- Ý thức: nguồn gốc, bản chất, kết cấu: 4
- Phép biện chứng duy vật – khái quát: 3
- Hai nguyên lý của phép biện chứng duy vật: 3
- Mối quan hệ giữa vật chất và ý thức: 2
- Quy luật thống nhất và đấu tranh của các mặt đối lập: 2

### Chương 3. Chủ nghĩa duy vật lịch sử (hình thái KT–XH; giai cấp, dân tộc; nhà nước, cách mạng; ý thức xã hội; con người) – 35 câu

- Tồn tại xã hội và ý thức xã hội: 6
- Hình thái kinh tế – xã hội: 5
- Nhà nước: 5
- Sản xuất vật chất, lực lượng sản xuất và quan hệ sản xuất: 4
- Con người và vai trò của quần chúng nhân dân: 4
- Dân tộc: 3
- Cơ sở hạ tầng và kiến trúc thượng tầng: 3
- Giai cấp và đấu tranh giai cấp: 3
- Cách mạng xã hội: 2

## 5. Danh sách cần kiểm tra thủ công

| Mã | Nguồn | Lý do |
|---|---|---|
| K20 (Cần kiểm tra lại) | 30 câu trắc nghiệm Chương 1 câu 20 | Giáo trình (tr.12) viết: “tri thức triết học mang tính hệ thống, lôgích và trừu tượng về thế giới”. Không phương án nào trùng nguyên văn; đáp án C theo file 30 câu Chương 1 (không có trong bài LMS 40 câu để đối chiếu). Nên hỏi lại giảng viên. |
| K28 (đáp án đúng – lưu ý đề) | 30 câu trắc nghiệm Chương 1 câu 28; Bài tập tổng hợp – 40 câu (LMS) câu 1 | Đề ghi “cuối thế kỷ XIX đầu thế kỷ XX”; giáo trình (tr.27) nêu nhận định này khi nói về các phát minh khoa học tự nhiên làm tiền đề cho triết học Mác (nửa đầu thế kỷ XIX). Đáp án không thay đổi (trùng phản hồi LMS). |
| B18 (đáp án đúng – lưu ý đề) | 30 câu trắc nghiệm Chương 2 câu 18 | Đề ghi “năm 1987” – đây là lỗi đánh máy của tài liệu; giáo trình (tr.57) và slide ghi năm 1897. Giữ nguyên văn đề, đáp án không đổi. |
| L07 (Cần kiểm tra lại) | 28 câu hỏi – đáp Chương 3 (P03) câu 7 | Mâu thuẫn giữa đáp án P03 (“Tư tưởng đạo đức”) và giáo trình tr.189 (câu này mô tả tâm lý xã hội: tình cảm, tâm trạng, truyền thống). Nguồn không có các phương án để đối chiếu – cần hỏi lại giảng viên. |
| L15 (Cần kiểm tra lại) | 28 câu hỏi – đáp Chương 3 (P03) câu 15 | Đáp án P03 là “Bản chất của nhà nước”, nhưng giáo trình (tr.173–174) trình bày câu nói của Lênin trong mục “Nguồn gốc của nhà nước”. Nguồn không có các phương án – cần hỏi lại giảng viên. |
| L23 (Cần kiểm tra lại) | 28 câu hỏi – đáp Chương 3 (P03) câu 23 | Đáp án P03 “Kinh nghiệm, tâm lý xã hội” khác với giáo trình tr.190 (định nghĩa này là của “ý thức xã hội thông thường”). Nguồn không có các phương án – cần hỏi lại giảng viên. |
| L01–L28 (cả bộ) | 28 câu hỏi – đáp Chương 3 | Nguồn P03 không có phương án nhiễu A–D → không thể ôn dạng trắc nghiệm, không tự bịa phương án. Nếu tìm được bản đề đầy đủ, chuyển các câu này sang `ty: "mcq"`. |

Không có trang tài liệu nào bị bỏ qua: các trang slide chỉ có hình đã được OCR và kiểm tra; không có câu hỏi nào nằm trong phần khó đọc.

## 6. Quy ước kiểm chứng

- **Đã kiểm chứng:** đáp án nguồn khớp giáo trình/slide (hoặc khớp phản hồi LMS và phù hợp giáo trình).
- **Cần kiểm tra lại:** đáp án nguồn mâu thuẫn với giáo trình hoặc không phương án nào trùng nguyên văn giáo trình – ghi lý do trong `nt`.
- **Theo giáo trình cũ:** không có câu nào.
- Trích dẫn kinh điển chỉ lấy từ giáo trình, ghi số trang; không dùng văn kiện ngoài tài liệu.

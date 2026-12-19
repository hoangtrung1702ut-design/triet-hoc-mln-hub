"""Dựng site/bank.json + báo cáo kiểm kê từ bank/*.json và danh sách nguồn câu hỏi (EXAMS).
Kiểm tra: trường bắt buộc, chỉ số đáp án, số phân tích = số phương án, câu tự luận có đáp án mẫu và không có phương án,
mã câu không trùng và khớp chương, mọi câu thuộc ít nhất một nguồn, hoán vị phương án hợp lệ, trang tham chiếu tồn tại."""
import json, glob, sys, collections, os

ROOT = os.path.dirname(os.path.abspath(__file__))
Q = []
for f in sorted(glob.glob(os.path.join(ROOT, 'bank', 'ch*.json'))):
    Q += json.load(open(f, encoding='utf-8'))
byid = {q['id']: q for q in Q}

DOCS = {
 'GT':  {'name': 'Giáo trình Triết học Mác – Lênin (không chuyên), Bộ GD&ĐT, Nxb. Chính trị quốc gia Sự thật, 2021', 'unit': 'tr.', 'key': 'GT:p'},
 'SL1': {'name': 'Slide “TT – Chương 1 – Khái luận về triết học”', 'unit': 'slide', 'key': 'SL1:s'},
 'SL2': {'name': 'Slide “TT – Chương 2 – Chủ nghĩa duy vật biện chứng”', 'unit': 'slide', 'key': 'SL2:s'},
}
CHAPTERS = [
 {'n': 1, 'name': 'Khái luận về triết học', 'full': 'Khái luận về triết học và triết học Mác – Lênin', 'docs': ['GT', 'SL1'], 'prefix': 'K'},
 {'n': 2, 'name': 'Chủ nghĩa duy vật biện chứng', 'full': 'Chủ nghĩa duy vật biện chứng (vật chất và ý thức; phép biện chứng duy vật; lý luận nhận thức)', 'docs': ['GT', 'SL2'], 'prefix': 'B'},
 {'n': 3, 'name': 'Chủ nghĩa duy vật lịch sử', 'full': 'Chủ nghĩa duy vật lịch sử (hình thái KT–XH; giai cấp, dân tộc; nhà nước, cách mạng; ý thức xã hội; con người)', 'docs': ['GT'], 'prefix': 'L'},
]
PREFIX = {c['prefix']: c['n'] for c in CHAPTERS}

def items(spec):
    out = []
    for no, s in enumerate(spec, 1):
        qid = s[0]; perm = s[1] if len(s) > 1 else None; ov = s[2] if len(s) > 2 else {}
        out.append({'no': no, 'id': qid, 'page': None, 'perm': perm, **ov})
    return out

# Bài tập tổng hợp 40 câu (LMS): xáo câu và phương án từ hai file 30 câu. perm = thứ tự phương án hiển thị (chỉ số theo bản gốc),
# ot = chữ của phương án khác bản gốc (giữ nguyên văn từng đề).
BT40 = [('K28',[3,0,1,2]),('B02',[3,1,0,2]),('K13',[0,3,2,1],{'ot':{1:'Trung Quốc, Ấn Độ, Hy Lạp,'}}),('K18',[2,0,3,1]),('B14',[1,0,3,2]),
 ('K09',[0,2,3,1]),('K10',[0,1,3,2]),('K01',[3,1,2,0]),('B25',[2,1,0,3]),('B24',[1,3,0,2]),('B06',[0,3,1,2]),('K22',[1,0,2,3]),
 ('B23',[1,3,2,0]),('K12',[3,0,1,2]),('K02',[3,1,2,0]),('B09',[1,2,3,0]),('B28',[0,1,3,2]),('K07',[3,2,0,1]),('B04',[2,0,3,1]),
 ('B01',[0,2,1,3]),('K30',[2,3,1,0]),('K03',[1,2,3,0]),('B29',[3,0,1,2]),('B13',[3,0,2,1]),('K04',[0,1,2,3]),('K21',[1,3,0,2]),
 ('B27',[1,3,0,2]),('B11',[2,0,3,1]),('K27',[0,1,2,3]),('B05',[1,2,3,0]),('K26',[1,2,0,3]),('K25',[0,1,3,2]),('K14',[1,2,3,0]),
 ('B20',[2,1,0,3]),('B12',[1,0,3,2]),('B19',[3,2,1,0],{'ot':{3:'tính cụ thể - tính phổ biến - tính đa dạng',2:'tính trừu tượng - tính khách quan - tính phổ biến',1:'tính khách quan - tính phổ biến - tính đa dạng',0:'tính hệ thống - tính cụ thể - tính chủ quan'}}),
 ('K23',[0,2,1,3]),('K05',[3,2,0,1]),('B17',[3,1,0,2]),('B30',[3,2,0,1])]

# Đề thi cuối kỳ HK3/2023–2024, mã đề 1494 (ảnh chụp đề, không kèm đáp án). perm/ot/q: thứ tự phương án, chữ và lời dẫn nguyên văn của đề.
HK233 = [
 ("B37", None, {}),
 ("B38", None, {}),
 ("B39", None, {}),
 ("B40", None, {}),
 ("B41", None, {}),
 ("B19", None, {"ot": {"0": "tính hệ thống - tính cụ thể - tính chủ quan", "1": "tính khách quan - tính phổ biến - tính đa dạng", "2": "tính trừu tượng - tính khách quan - tính phổ biến", "3": "tính cụ thể - tính phổ biến - tính đa dạng"}, "q": "Trong nguyên lý mối liên hệ phổ biến của phép biện chứng duy vật, các mối liên hệ có"}),
 ("B42", None, {}),
 ("B43", None, {}),
 ("L08", None, {}),
 ("L36", None, {}),
 ("B06", [1, 0, 2, 3], {"q": "Khi nghiên cứu sự vận động, phát triển của các mặt đối lập, quy luật mâu thuẫn trong phép biện chứng duy vật khẳng định: Sự thống nhất của các mặt đối lập mang tính"}),
 ("B44", None, {}),
 ("B45", None, {}),
 ("K36", None, {}),
 ("B46", None, {}),
 ("B47", None, {}),
 ("L37", None, {}),
 ("B48", None, {}),
 ("B49", None, {}),
 ("B01", [3, 0, 2, 1], {"ot": {"3": "khuynh hướng", "0": "cách thức", "2": "nguyên nhân", "1": "nguồn gốc"}, "q": "Theo phép biện chứng duy vật, quy luật chuyển hóa từ những sự thay đổi về lượng dẫn đến sự thay đổi về chất và ngược lại giữ vai trò giải thích vấn đề nào trong sự vận động, phát triển của các sự vật, hiện tượng trên thế giới?"}),
 ("L18", None, {}),
 ("L38", None, {}),
 ("L39", None, {}),
 ("L45", None, {}),
 ("K37", None, {}),
 ("L40", None, {}),
 ("K38", None, {}),
 ("K39", None, {}),
 ("K15", [3, 0, 1, 2], {"q": "Theo quan điểm của Ăngghen, vấn đề cơ bản của mọi triết học, đặc biệt triết học hiện đại là mối quan hệ giữa"}),
 ("B50", None, {}),
 ("K40", None, {}),
 ("K41", None, {}),
 ("K42", None, {}),
 ("K43", None, {}),
 ("L41", None, {}),
 ("L42", None, {}),
 ("K44", None, {}),
 ("L43", None, {}),
 ("L24", None, {}),
 ("L44", None, {}),
]
P03_STEM = {"L08": "Chủ nghĩa duy vật lịch sử khẳng định: cơ sở tồn tại và phát triển của xã hội loài người là:", "L18": "Trong các yếu tố cơ bản của tồn tại xã hội: yếu tố tạo thành toàn bộ sinh hoạt vật chất của xã hội là:", "L24": "Khi nghiên cứu về lực lượng sản xuất hiện đại, các nhà triết học duy vật cho rằng: yếu tố có khả năng vượt trước và thâm nhập vào tất cả các yếu tố của sản xuất chính là:", "L09": "Chủ nghĩa duy vật lịch sử khẳng định: tiêu chí quan trọng nhất để đánh giá trình độ phát triển của xã hội là:", "L06": "Chủ nghĩa duy vật lịch sử khẳng định: nguyên nhân trực tiếp dẫn đến sự ra đời giai cấp là do:", "L10": "Triết học Mác – Lênin khẳng định: Trong bất kỳ xã hội nào, lực lượng đóng vai trò quyết định đối với sự phát triển của lịch sử xã hội là:"}  # lời dẫn gốc của P03 cho 3 câu đã có phương án từ đề 1494

# Bài LMS lớp CC06 HK261 (bản xem lại sau khi làm, 40/40 đúng – đáp án theo phản hồi LMS)
CC06 = [
 ("K05", [3, 1, 0, 2], {}),
 ("K14", [2, 1, 0, 3], {}),
 ("B05", [0, 2, 3, 1], {}),
 ("K28", [2, 1, 3, 0], {}),
 ("B02", [1, 3, 2, 0], {}),
 ("K02", [2, 1, 0, 3], {}),
 ("K30", [1, 3, 0, 2], {}),
 ("B30", [3, 1, 0, 2], {}),
 ("K13", [1, 0, 2, 3], {"ot": {"1": "Trung Quốc, Ấn Độ, Hy Lạp,"}}),
 ("K21", [0, 1, 3, 2], {}),
 ("K10", [1, 0, 2, 3], {}),
 ("K01", [3, 2, 1, 0], {}),
 ("K03", [0, 3, 1, 2], {}),
 ("K12", [1, 2, 0, 3], {}),
 ("B19", [0, 3, 1, 2], {}),
 ("B14", [1, 0, 2, 3], {}),
 ("B28", [1, 2, 0, 3], {}),
 ("B09", [3, 1, 0, 2], {}),
 ("K27", [1, 0, 3, 2], {}),
 ("B25", [0, 2, 3, 1], {}),
 ("K09", [3, 1, 0, 2], {}),
 ("B29", [2, 0, 3, 1], {}),
 ("K04", [1, 2, 3, 0], {}),
 ("B04", [3, 0, 1, 2], {}),
 ("B23", [3, 1, 0, 2], {}),
 ("K22", [0, 3, 2, 1], {"ot": {"0": "giai cấp vô sản trên vũ đài lịch sử với tính cách một lực lượng  chính trị - xã hội độc lập"}}),
 ("K07", [0, 3, 2, 1], {}),
 ("B24", [0, 2, 3, 1], {}),
 ("B06", [2, 0, 3, 1], {}),
 ("B13", [0, 2, 3, 1], {}),
 ("B11", [2, 0, 1, 3], {}),
 ("B17", [1, 3, 2, 0], {}),
 ("B12", [2, 3, 0, 1], {}),
 ("K25", [1, 2, 0, 3], {}),
 ("K26", [2, 3, 1, 0], {}),
 ("K23", [2, 0, 3, 1], {}),
 ("B20", [1, 3, 2, 0], {}),
 ("K18", [2, 3, 1, 0], {}),
 ("B01", [2, 3, 1, 0], {}),
 ("B27", [3, 2, 0, 1], {}),
]

# 100 câu trắc nghiệm cuối “Tài liệu học tập môn Triết học Mác – Lênin” (ĐHBK, Nxb. ĐHQG TP.HCM 2021, tr.201–221) – sách không kèm đáp án.
# 5 câu trùng câu đã có (giữ lời dẫn/phương án của sách bằng q/ot), 3 câu P03 nhận phương án từ sách, 92 câu mới.
TLHT = [
 ("K45", None, {}),
 ("K46", None, {}),
 ("K47", None, {}),
 ("K20", [0, 1, 2, 3], {"q": "Đặc trưng của tri thức triết học có tính:", "ot": {"0": "Hệ thống, lý luận, sâu sắc", "1": "Hệ thống, toàn diện, chung nhất", "2": "Hệ thống, lý luận, chung nhất", "3": "Hệ thống, toàn diện, sâu sắc"}}),
 ("K48", None, {}),
 ("K49", None, {}),
 ("K50", None, {}),
 ("K51", None, {}),
 ("K52", None, {}),
 ("K53", None, {}),
 ("K54", None, {}),
 ("K55", None, {}),
 ("K56", None, {}),
 ("K10", [1, 0, 2, 3], {"q": "Chủ nghĩa duy vật thường gắn với lợi ích của:", "ot": {"1": "Giai cấp và lực lượng tiến bộ trong lịch sử", "0": "Giai cấp địa chủ và quan lại", "2": "Tầng lớp vua chúa và quan lại", "3": "Tầng lớp quý tộc và tăng lữ"}}),
 ("K43", [2, 0, 1, 3], {"q": "Cho rằng vật chất có trước, ý thức có sau, vật chất quyết định ý thức là lập trường của:", "ot": {"2": "Chủ nghĩa duy tâm", "0": "Chủ nghĩa duy vật", "1": "Nhị nguyên luận", "3": "Đa nguyên luận"}}),
 ("B51", None, {}),
 ("K57", None, {}),
 ("K58", None, {}),
 ("K59", None, {}),
 ("K60", None, {}),
 ("K61", None, {}),
 ("K62", None, {}),
 ("K63", None, {}),
 ("K64", None, {}),
 ("K65", None, {}),
 ("K66", None, {}),
 ("K67", None, {}),
 ("K68", None, {}),
 ("K69", None, {}),
 ("K70", None, {}),
 ("B52", None, {}),
 ("B21", [2, 1, 3, 0], {"q": "Định nghĩa vật chất của V. I. Lênin đã giải quyết vấn đề cơ bản của triết học trên lập trường của:", "ot": {"2": "Chủ nghĩa duy tâm chủ quan", "1": "Chủ nghĩa duy vật siêu hình", "3": "Chủ nghĩa duy vật biện chứng", "0": "Chủ nghĩa duy tâm khách quan"}}),
 ("B53", None, {}),
 ("B54", None, {}),
 ("B55", None, {}),
 ("B56", None, {}),
 ("B57", None, {}),
 ("B58", None, {}),
 ("B59", None, {}),
 ("B60", None, {}),
 ("B61", None, {}),
 ("B62", None, {}),
 ("B63", None, {}),
 ("B04", [0, 2, 3, 1], {"q": "Theo phép biện chứng duy vật, khuynh hướng của sự phát triển được biểu thị bằng:", "ot": {"0": "Hình elip", "2": "Hình tròn", "3": "Hình xoáy ốc đi lên", "1": "Đường thẳng"}}),
 ("B64", None, {}),
 ("B65", None, {}),
 ("B66", None, {}),
 ("B67", None, {}),
 ("B68", None, {}),
 ("B69", None, {}),
 ("B70", None, {}),
 ("B71", None, {}),
 ("L46", None, {}),
 ("B72", None, {}),
 ("B73", None, {}),
 ("B74", None, {}),
 ("B75", None, {}),
 ("B76", None, {}),
 ("B77", None, {}),
 ("B78", None, {}),
 ("B79", None, {}),
 ("B80", None, {}),
 ("L47", None, {}),
 ("L48", None, {}),
 ("L49", None, {}),
 ("L50", None, {}),
 ("L51", None, {}),
 ("L52", None, {}),
 ("L53", None, {}),
 ("L09", None, {}),
 ("L54", None, {}),
 ("L55", None, {}),
 ("L56", None, {}),
 ("L57", None, {}),
 ("L58", None, {}),
 ("L59", None, {}),
 ("L60", None, {}),
 ("L61", None, {}),
 ("L62", None, {}),
 ("L63", None, {}),
 ("L64", None, {}),
 ("L65", None, {}),
 ("L66", None, {}),
 ("L67", None, {}),
 ("L68", None, {}),
 ("L69", None, {}),
 ("L06", None, {}),
 ("L70", None, {}),
 ("L71", None, {}),
 ("L72", None, {}),
 ("L73", None, {}),
 ("L74", None, {}),
 ("L75", None, {}),
 ("L76", None, {}),
 ("L77", None, {}),
 ("L78", None, {}),
 ("L79", None, {}),
 ("L80", None, {}),
 ("L81", None, {}),
 ("L10", None, {})
]

EXAMS = [
 {'id': 'hk233', 'name': 'Đề thi cuối kỳ HK3/2023–2024 – Mã đề 1494', 'term': 'HK3 2023–2024', 'date': '19/8/2024', 'shift': '9h30', 'time': 50, 'kind': 'final',
  'file': 'Ảnh chụp đề thi SP1031 – mã đề 1494 (4 trang, đề cho các lớp dự thính)',
  'note': 'Đề thi thật 40 câu trắc nghiệm, 50 phút: Chương 1 – 10 câu, Chương 2 – 17 câu, Chương 3 – 13 câu; 12 câu vận dụng (LO2). Đề không kèm đáp án: đáp án được xác định theo giáo trình, 3 câu chưa chắc chắn được gắn nhãn “Cần kiểm tra lại”. 7 câu trùng với các bộ câu hỏi khác.',
  'items': items([(q, p, ov) for q, p, ov in HK233])},
 {'id': 'c1q30', 'name': '30 câu trắc nghiệm Chương 1', 'term': 'Bộ câu hỏi ôn tập', 'date': '', 'shift': '', 'time': 0, 'kind': 'set',
  'file': '30 câu trắc nghiệm – Triết học Mác – Lênin | Chương 1 (đáp án tô vàng)',
  'note': 'Bộ 30 câu có đáp án tô vàng. 20/30 câu cũng có trong bài LMS 40 câu và đáp án trùng khớp hoàn toàn.', 'items': items([(f'K{i:02d}',) for i in range(1, 31)])},
 {'id': 'c2q30', 'name': '30 câu trắc nghiệm Chương 2', 'term': 'Bộ câu hỏi ôn tập', 'date': '', 'shift': '', 'time': 0, 'kind': 'set',
  'file': '30 câu trắc nghiệm – Chương 2 – Chủ nghĩa duy vật biện chứng (đáp án tô vàng)',
  'note': 'Bộ 30 câu có đáp án tô vàng. 20/30 câu cũng có trong bài LMS 40 câu và đáp án trùng khớp hoàn toàn.', 'items': items([(f'B{i:02d}',) for i in range(1, 31)])},
 {'id': 'bt40', 'name': 'Bài tập tổng hợp – 40 câu (LMS)', 'term': 'Bài tập trên LMS', 'date': '', 'shift': '', 'time': 0, 'kind': 'exam',
  'file': 'bai_tap_tong_hop_triet_hoc_3_chuong_40_cau.docx',
  'note': 'Đáp án theo phản hồi “The correct answer is” của LMS. Tên file ghi “3 chương” nhưng thực tế gồm 20 câu Chương 1 và 20 câu Chương 2 (xáo thứ tự câu và phương án so với hai bộ 30 câu). Đề không ghi thời gian làm bài.',
  'items': items(BT40)},
 {'id': 'cc06', 'name': 'Bài trắc nghiệm cá nhân LMS – lớp CC06 (HK261)', 'term': 'HK261 – BK-LMS', 'date': '13/11/2026', 'shift': '', 'time': 0, 'kind': 'exam',
  'file': 'LỚP CC06 - BT TRẮC NGHIỆM CÁ NHÂN (bản xem lại trên BK-LMS, 40/40)',
  'note': 'Bản xem lại có phản hồi “The correct answer is” cho cả 40 câu. Cùng bộ 40 câu với bài “Bài tập tổng hợp – 40 câu” nhưng khác thứ tự câu và phương án. 40/40 đáp án trùng khớp với ngân hàng.',
  'items': items([(q, p, ov) for q, p, ov in CC06])},
 {'id': 'c3q28', 'name': '28 câu hỏi – đáp Chương 3 (P03)', 'term': 'Bộ câu hỏi ôn tập', 'date': '', 'shift': '', 'time': 0, 'kind': 'set',
  'file': 'quiz_triet_hoc_mac_lenin_chuong_3_co_dap_an.docx (nguồn: BT trắc nghiệm P03, tr.12–15)',
  'note': 'Nguồn chỉ có câu hỏi và đáp án đúng, KHÔNG có các phương án nhiễu A–D. Website không tự bịa phương án: các câu này được ôn theo dạng hỏi – đáp, người học nhớ lại đáp án rồi tự chấm. Riêng 3 câu (L08, L18, L24) trùng với đề thi 1494 nên đã có phương án trắc nghiệm. Đáp án đã đối chiếu giáo trình 2021 (Chương 3 không có slide).',
  'items': items([(f'L{i:02d}', None, {'q': P03_STEM[f'L{i:02d}']}) if f'L{i:02d}' in P03_STEM else (f'L{i:02d}',) for i in range(1, 29)])},
 {'id': 'gtoq', 'name': 'Câu hỏi ôn tập cuối chương (Giáo trình 2021)', 'term': 'Giáo trình', 'date': '', 'shift': '', 'time': 0, 'kind': 'set',
  'file': 'Giáo trình Triết học Mác – Lênin 2021, mục “C. Câu hỏi ôn tập” (tr.54, 128, 219)',
  'note': '18 câu tự luận ở cuối 3 chương của giáo trình. Đáp án mẫu là dàn ý tóm tắt từ giáo trình, kèm số trang; người học tự chấm đạt/chưa đạt.',
  'items': items([(f'K{i}',) for i in range(31, 36)] + [(f'B{i}',) for i in range(31, 37)] + [(f'L{i}',) for i in range(29, 36)])},
 {'id': 'tlht', 'name': '100 câu trắc nghiệm – Tài liệu học tập ĐHBK', 'term': 'Tài liệu học tập (giáo trình riêng của ĐHBK)', 'date': '', 'shift': '', 'time': 0, 'kind': 'set',
  'file': 'Ảnh chụp phần “Câu hỏi trắc nghiệm” cuối sách Tài liệu học tập môn Triết học Mác – Lênin (Nguyễn Thị Minh Hương, Lê Đức Sơn; Nxb. ĐHQG TP.HCM, 2021), tr.201–221',
  'note': 'Sách không kèm đáp án: đáp án được xác định theo giáo trình 2021, các câu chưa chắc chắn được gắn nhãn “Cần kiểm tra lại”. Các câu đã được trộn vào ngân hàng Chương 1 (26 câu mới), Chương 2 (30 câu mới), Chương 3 (36 câu mới); 5 câu trùng với các bộ khác, 3 câu trùng bộ P03 Chương 3.',
  'items': items([(q, p, ov) for q, p, ov in TLHT])},
]

# ---------- kiểm tra ----------
errs = []
if len(byid) != len(Q):
    errs.append('mã câu bị trùng: ' + ', '.join(k for k, v in collections.Counter(q['id'] for q in Q).items() if v > 1))
PAGES_PATH = os.path.join(ROOT, 'pages.json')  # văn bản tài liệu (không đưa lên kho công khai – xem .gitignore)
pages = json.load(open(PAGES_PATH, encoding='utf-8')) if os.path.exists(PAGES_PATH) else None
if pages is None: print('Lưu ý: không có pages.json → bỏ qua bước kiểm tra trang tham chiếu.')
REQ = ['id', 'ch', 'tp', 'ty', 'q', 'st', 'e', 'k', 'law', 'ref', 'd']
# Câu tự tạo (Claude soạn) – lưu riêng ở bank/gen.json, KHÔNG trộn vào ngân hàng có nguồn; mã TK/TB/TL.
GEN = json.load(open(os.path.join(ROOT, 'bank', 'gen.json'), encoding='utf-8')) if os.path.exists(os.path.join(ROOT, 'bank', 'gen.json')) else []
GPRE = {'TK': 1, 'TB': 2, 'TL': 3}
for q in GEN:
    if not q.get('gen') or GPRE.get(q['id'][:2]) != q.get('ch') or q['id'] in byid: errs.append(f'{q["id"]}: câu tự tạo sai mã/chương hoặc thiếu cờ gen')
    if q.get('ty') != 'mcq': errs.append(f'{q["id"]}: câu tự tạo phải là trắc nghiệm')
if len({q['id'] for q in GEN}) != len(GEN): errs.append('mã câu tự tạo bị trùng')
for q in Q + GEN:
    k = q.get('id', '?')
    for f in REQ:
        if f not in q or q[f] in (None, ''): errs.append(f'{k}: thiếu {f}')
    if not q.get('gen') and PREFIX.get(k[:1]) != q.get('ch'): errs.append(f'{k}: mã câu không khớp chương {q.get("ch")}')
    if q.get('d') not in (1, 2, 3): errs.append(f'{k}: mức độ d lạ')
    if q.get('ty') in ('mcq', 'tf'):
        if not isinstance(q.get('o'), list) or len(q['o']) < 2: errs.append(f'{k}: thiếu phương án'); continue
        if not (isinstance(q.get('a'), int) and 0 <= q['a'] < len(q['o'])): errs.append(f'{k}: chỉ số đáp án a không hợp lệ')
        if len(q.get('w', [])) != len(q['o']): errs.append(f'{k}: số phân tích w ({len(q.get("w", []))}) khác số phương án ({len(q["o"])})')
        if 'model' in q: errs.append(f'{k}: câu trắc nghiệm không được có model')
    elif q.get('ty') == 'essay':
        if not q.get('model'): errs.append(f'{k}: câu tự luận thiếu đáp án mẫu')
        for f in ('o', 'a', 'w'):
            if f in q: errs.append(f'{k}: câu tự luận không được có trường {f}')
        if q.get('fmt') not in (None, 'recall'): errs.append(f'{k}: fmt lạ')
    else:
        errs.append(f'{k}: loại câu lạ {q.get("ty")}')
    if q.get('st') not in ('v', 'r', 'old'): errs.append(f'{k}: trạng thái st lạ')
    if q.get('st') in ('r', 'old') and not q.get('nt'): errs.append(f'{k}: câu cần kiểm tra phải có ghi chú nt')
    for d, p in q.get('ref', []):
        if d not in DOCS: errs.append(f'{k}: tài liệu {d} không có'); continue
        if pages is not None:
            key = DOCS[d]['key'] + str(p)
            if key not in pages or len(pages[key].strip()) < 5: errs.append(f'{k}: tham chiếu {d} {p} không tồn tại/trống')
used = collections.defaultdict(list)
for ex in EXAMS:
    seen = set()
    for it in ex['items']:
        if it['id'] not in byid: errs.append(f'{ex["id"]}#{it["no"]}: mã {it["id"]} không có'); continue
        if it['id'] in seen: errs.append(f'{ex["id"]}#{it["no"]}: câu {it["id"]} lặp trong cùng nguồn')
        seen.add(it['id'])
        q = byid[it['id']]
        used[it['id']].append({'exam': ex['id'], 'no': it['no'], 'page': it['page']})
        if it['perm'] is not None:
            if q['ty'] == 'essay' or sorted(it['perm']) != list(range(len(q['o']))): errs.append(f'{ex["id"]}#{it["no"]}: hoán vị phương án sai')
        for i in (it.get('ot') or {}):
            if q['ty'] == 'essay' or not (0 <= int(i) < len(q['o'])): errs.append(f'{ex["id"]}#{it["no"]}: ot chỉ số sai')
for q in Q:
    if q['id'] not in used: errs.append(f'{q["id"]}: không thuộc nguồn câu hỏi nào')
if errs:
    print('LỖI:\n' + '\n'.join(errs)); sys.exit(1)

# ---------- xuất ----------
for q in Q:
    q['src'] = used[q['id']]
out = {'version': '2026-12-19', 'chapters': [{k: v for k, v in c.items() if k != 'prefix'} for c in CHAPTERS],
       'docs': {k: {'name': v['name'], 'unit': v['unit']} for k, v in DOCS.items()},
       'exams': EXAMS, 'questions': Q}
GEN_EXAMS = []
for c in CHAPTERS:
    gq = [q for q in GEN if q['ch'] == c['n']]
    if not gq: continue
    eid = f'gen{c["n"]}'
    GEN_EXAMS.append({'id': eid, 'name': f'Câu tự tạo – Chương {c["n"]}', 'term': 'Câu hỏi tự tạo (Claude soạn)', 'date': '', 'shift': '', 'time': 0, 'kind': 'gen',
                      'file': 'Soạn từ giáo trình Triết học Mác – Lênin 2021, theo kiểu ra đề của đề thi 1494 và 100 câu Tài liệu học tập ĐHBK',
                      'note': 'Không phải câu của tài liệu gốc. Mỗi câu ghi trang giáo trình làm căn cứ.',
                      'items': [{'no': i + 1, 'id': q['id'], 'page': None, 'perm': None} for i, q in enumerate(gq)]})
    for i, q in enumerate(gq): q['src'] = [{'exam': eid, 'no': i + 1, 'page': None}]
out['gen'] = GEN
out['genExams'] = GEN_EXAMS
os.makedirs(os.path.join(ROOT, 'site'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, 'site', 'bank.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

n_items = sum(len(e['items']) for e in EXAMS)
ty_name = lambda q: 'recall' if q.get('fmt') == 'recall' else q['ty']
stats = {'files_read': 9, 'sources': len(EXAMS), 'extracted': n_items, 'unique': len(Q), 'dupes': n_items - len(Q),
         'per_ch': dict(sorted(collections.Counter(q['ch'] for q in Q).items())),
         'per_ty': dict(collections.Counter(ty_name(q) for q in Q)), 'per_st': dict(collections.Counter(q['st'] for q in Q)),
         'per_d': dict(sorted(collections.Counter(q['d'] for q in Q).items())),
         'per_source': {e['id']: len(e['items']) for e in EXAMS}, 'multi_source': sum(1 for q in Q if len(used[q['id']]) > 1)}
json.dump(stats, open(os.path.join(ROOT, 'stats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(stats, ensure_ascii=False, indent=1))
names = {e['id']: e['name'] for e in EXAMS}
review = [q for q in Q if q['st'] != 'v']
with open(os.path.join(ROOT, 'review_list.txt'), 'w', encoding='utf-8') as f:
    for q in review:
        f.write(f'{q["id"]} [{q["st"]}] ' + '; '.join(f'{names[s["exam"]]} câu {s["no"]}' for s in used[q['id']]) + f'\n   {q.get("nt", "")}\n')
print('Câu tự tạo:', len(GEN), dict(collections.Counter(q['ch'] for q in GEN)), '· Cần kiểm tra lại:', len(review), '· Build OK – không có lỗi.')

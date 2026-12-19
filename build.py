"""Dựng site/bank.json + báo cáo kiểm kê từ bank/*.json và danh sách nguồn câu hỏi (EXAMS).
Kiểm tra: trường bắt buộc, chỉ số đáp án, số phân tích = số phương án, câu tự luận có đáp án mẫu và không có phương án,
mã câu không trùng và khớp chương, mọi câu thuộc ít nhất một nguồn, hoán vị phương án hợp lệ, trang tham chiếu tồn tại."""
import json, glob, sys, collections, os

ROOT = os.path.dirname(os.path.abspath(__file__))
Q = []
for f in sorted(glob.glob(os.path.join(ROOT, 'bank', '*.json'))):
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

EXAMS = [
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
 {'id': 'c3q28', 'name': '28 câu hỏi – đáp Chương 3 (P03)', 'term': 'Bộ câu hỏi ôn tập', 'date': '', 'shift': '', 'time': 0, 'kind': 'set',
  'file': 'quiz_triet_hoc_mac_lenin_chuong_3_co_dap_an.docx (nguồn: BT trắc nghiệm P03, tr.12–15)',
  'note': 'Nguồn chỉ có câu hỏi và đáp án đúng, KHÔNG có các phương án nhiễu A–D. Website không tự bịa phương án: các câu này được ôn theo dạng hỏi – đáp, người học nhớ lại đáp án rồi tự chấm. Đáp án đã đối chiếu giáo trình 2021 (Chương 3 không có slide).',
  'items': items([(f'L{i:02d}',) for i in range(1, 29)])},
 {'id': 'gtoq', 'name': 'Câu hỏi ôn tập cuối chương (Giáo trình 2021)', 'term': 'Giáo trình', 'date': '', 'shift': '', 'time': 0, 'kind': 'set',
  'file': 'Giáo trình Triết học Mác – Lênin 2021, mục “C. Câu hỏi ôn tập” (tr.54, 128, 219)',
  'note': '18 câu tự luận ở cuối 3 chương của giáo trình. Đáp án mẫu là dàn ý tóm tắt từ giáo trình, kèm số trang; người học tự chấm đạt/chưa đạt.',
  'items': items([(f'K{i}',) for i in range(31, 36)] + [(f'B{i}',) for i in range(31, 37)] + [(f'L{i}',) for i in range(29, 36)])},
]

# ---------- kiểm tra ----------
errs = []
if len(byid) != len(Q):
    errs.append('mã câu bị trùng: ' + ', '.join(k for k, v in collections.Counter(q['id'] for q in Q).items() if v > 1))
PAGES_PATH = os.path.join(ROOT, 'pages.json')  # văn bản tài liệu (không đưa lên kho công khai – xem .gitignore)
pages = json.load(open(PAGES_PATH, encoding='utf-8')) if os.path.exists(PAGES_PATH) else None
if pages is None: print('Lưu ý: không có pages.json → bỏ qua bước kiểm tra trang tham chiếu.')
REQ = ['id', 'ch', 'tp', 'ty', 'q', 'st', 'e', 'k', 'law', 'ref', 'd']
for q in Q:
    k = q.get('id', '?')
    for f in REQ:
        if f not in q or q[f] in (None, ''): errs.append(f'{k}: thiếu {f}')
    if PREFIX.get(k[:1]) != q.get('ch'): errs.append(f'{k}: mã câu không khớp chương {q.get("ch")}')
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
os.makedirs(os.path.join(ROOT, 'site'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, 'site', 'bank.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

n_items = sum(len(e['items']) for e in EXAMS)
ty_name = lambda q: 'recall' if q.get('fmt') == 'recall' else q['ty']
stats = {'files_read': 7, 'sources': len(EXAMS), 'extracted': n_items, 'unique': len(Q), 'dupes': n_items - len(Q),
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
print('Cần kiểm tra lại:', len(review), '· Build OK – không có lỗi.')

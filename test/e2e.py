"""Kiểm thử tự động MLN Learning Hub (sau khi sửa lỗi nút Tiếp tục).

Chạy:  python3 test/e2e.py [đường_dẫn_thư_mục_site]
Phục vụ thư mục site/ ở cổng 8765. Supabase được giả lập (không chạm dữ liệu thật).
"""
import json, os, sys, threading, http.server, socketserver, functools, time, re
from playwright.sync_api import sync_playwright, expect

SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
PORT = 8765
BASE = f'http://127.0.0.1:{PORT}/'
BANK = json.load(open(os.path.join(SITE, 'bank.json'), encoding='utf-8'))
QM = {q['id']: q for q in BANK['questions']}

# Dữ liệu tài khoản giả lập lại tình huống lỗi cũ của PLDC: Chương 2 – Ngẫu nhiên, đang ở câu 3/18 (câu 3 = B31, tự luận)
IDS = ["B01","B02","B31","B13","B10","B09","B05","B15","B12","B17","B16","B08","B03","B06","B11","B07","B04","B18"]
RESUME = {"i": 2, "ans": {"B01": 0, "B02": 3}, "ids": IDS, "src": None, "back": "#chapter-2", "done": {"B01": True, "B02": True}, "exam": None,
          "mode": "practice", "self": {}, "time": 0, "label": "Chương 2 – Ngẫu nhiên", "notes": {}, "order": {}, "start": 1797565072471, "submitted": False}
Q2 = {"B01":{"c":1,"n":1,"t":1797565086219,"last":1},"B02":{"c":1,"n":1,"t":1797565139456,"last":1},
      "B03":{"c":0,"m":False,"n":1,"t":1797556534622,"wr":True,"last":0},"B04":{"c":1,"n":1,"t":1797557617020,"last":1}}
USER_STATE = {"v": 1, "q": Q2, "hist": [], "days": {}, "resume": RESUME, "prefs": {"hideExp": False, "shuffle": False},
              "exams": {"bt40": {"c": 39, "n": 40, "t": 1797516182367, "score": 9.8}}}
NQ = len(BANK['questions'])

MOCK_SB = """
window.__saved=[];window.__tables=[];window.__remote=%s;
window.supabase={createClient:function(){
  var b={select:function(){return b},eq:function(){return b},maybeSingle:async function(){return {data:window.__remote?{data:window.__remote}:null,error:null}},
         upsert:async function(row){window.__saved.push(JSON.parse(JSON.stringify(row.data)));window.__remote=JSON.parse(JSON.stringify(row.data));return {error:null}}};
  return {auth:{getSession:async function(){return {data:{session:{user:{id:'u1',email:'sv@example.com'}}}}},onAuthStateChange:function(){},signOut:async function(){}},
          from:function(t){window.__tables.push(t);return b}};}};
"""

results = []
def check(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print(('  ✓ ' if cond else '  ✗ ') + name + (f' — {detail}' if detail and not cond else ''))
    return cond

def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SITE)
    h.log_message = lambda *a: None
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

def new_page(browser, mode, local=None, remote=None, viewport=(1280, 900), clock=False):
    ctx = browser.new_context(viewport={'width': viewport[0], 'height': viewport[1]}, locale='vi-VN')
    page = ctx.new_page()
    page.errors = []
    page.on('pageerror', lambda e: page.errors.append(str(e)))
    page.on('console', lambda m: page.errors.append(m.text) if m.type == 'error' and 'favicon' not in m.text else None)
    if mode == 'guest':
        page.route('**/config.js', lambda r: r.fulfill(content_type='application/javascript', body='window.MLN_CONFIG={supabaseUrl:"",supabaseAnonKey:""};'))
    else:
        page.route('**/cdn.jsdelivr.net/**', lambda r: r.fulfill(content_type='application/javascript', body=MOCK_SB % json.dumps(remote)))
    if local is not None:
        page.add_init_script(f"if(!sessionStorage.getItem('seeded')){{localStorage.setItem('mln.v1',{json.dumps(json.dumps(local))});sessionStorage.setItem('seeded','1')}}")
    if clock:
        page.clock.install()
    return ctx, page

def S(page):
    return page.evaluate("JSON.parse(localStorage.getItem('mln.v1')||'null')")

def ready(page, url=BASE):
    page.goto(url)
    page.wait_for_function("document.querySelector('#app .loading')===null")

def redo(page, qid):
    page.locator(f'details:has([data-redo="{qid}"]) summary').click()
    page.click(f'[data-redo="{qid}"]')
    page.wait_for_timeout(150)
    if page.locator('.dlg').count(): page.click('.dlg [data-yes]')
    page.wait_for_selector('.qtext')

def quiz_head(page):
    return page.locator('.qhead b').inner_text()

def no_err_view(page):
    return page.locator('text=Đã xảy ra lỗi khi hiển thị trang').count() == 0

def answer_current(page, correct=True):
    """Trả lời câu đang hiển thị (trắc nghiệm/nhận định/tự luận) theo đúng hoặc sai."""
    sess = page.evaluate("JSON.parse(localStorage.getItem('mln.v1')).resume")
    qid = sess['ids'][sess['i']]
    q = QM[qid]
    if q['ty'] == 'essay':
        page.click('#showModel')
        page.click('[data-self="1"]' if correct else '[data-self="0"]')
    else:
        target = q['a'] if correct else (q['a'] + 1) % len(q['o'])
        page.click(f'button.op[data-o="{target}"]')
    return qid

def main():
    srv = serve()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])

        print('Test 1 – Tiếp tục học (tài khoản Supabase giả lập, dữ liệu như của người dùng)')
        ctx, page = new_page(browser, 'sb', local=None, remote=USER_STATE)
        ready(page)
        btn = page.locator('#resume')
        page.wait_for_function("document.querySelector('#who').textContent.includes('sv@example.com')")
        check('Trang chủ hiện nút “Tiếp tục: Chương 2 – Ngẫu nhiên (câu 3/18)”', btn.inner_text().strip() == 'Tiếp tục: Chương 2 – Ngẫu nhiên (câu 3/18)', btn.inner_text())
        btn.click()
        page.wait_for_selector('.qtext', timeout=3000)
        check('Chuyển đến trang làm bài, đúng câu 3/18', quiz_head(page) == 'Câu 3/18', quiz_head(page))
        check('Đúng Chương 2 và đúng câu B31 (tự luận)', page.locator('.qwrap .row .chip').first.inner_text().startswith('Chương 2.') and QM['B31']['q'][:40] in page.locator('.qtext').inner_text())
        check('Không có lỗi hiển thị', no_err_view(page))
        page.click('#showModel'); page.click('[data-self="1"]')
        check('Tự luận: xem đáp án mẫu và tự chấm được', page.locator('.model').count() == 1 and page.locator('.pal button.cur.ok').count() == 1)
        page.click('#next')
        check('Câu tiếp theo: 4/18 (B13)', quiz_head(page) == 'Câu 4/18')
        page.click(f'button.op[data-o="{QM["B13"]["a"]}"]')
        check('Chọn đáp án, hiện phản hồi đúng', page.locator('.fb.ok').count() == 1)
        page.wait_for_timeout(1600)
        saved = page.evaluate('window.__saved')
        check('Tiến độ được lưu lên máy chủ (câu 4/18, B31 đã làm)', saved and saved[-1]['resume']['i'] == 3 and saved[-1]['resume']['done'].get('B31') and saved[-1]['resume']['done'].get('B13'))
        tb = page.evaluate('window.__tables')
        check('Chỉ đọc/ghi bảng progress_mln (không đụng bảng progress của PLDC)', tb and set(tb) == {'progress_mln'}, str(tb))
        check('Lưu cục bộ bằng khóa mln.v1, không ghi khóa pldc.v1', page.evaluate("localStorage.getItem('mln.v1')!==null && localStorage.getItem('pldc.v1')===null"))
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))
        ctx.close()

        print('Test 1b – Tiếp tục học ở chế độ khách (dữ liệu trên trình duyệt), bấm hai lần liên tiếp')
        ctx, page = new_page(browser, 'guest', local=USER_STATE)
        ready(page)
        page.click('#resume')
        page.wait_for_selector('.qtext')
        check('Khách: mở đúng câu 3/18', quiz_head(page) == 'Câu 3/18')
        page.click('nav.main a[href="#home"]'); page.click('#resume')
        check('Quay về trang chủ rồi Tiếp tục lại: vẫn đúng câu 3/18', quiz_head(page) == 'Câu 3/18')
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))

        print('Test 2 – Refresh')
        page.click('#next'); page.click('#next')
        cur = page.evaluate("JSON.parse(localStorage.getItem('mln.v1')).resume")
        qid = answer_current(page, True)
        page.reload(); page.wait_for_selector('.qtext')
        check('Tải lại trên #quiz: giữ nguyên câu 5/18 và đáp án đã chọn', quiz_head(page) == 'Câu 5/18' and page.locator('.fb.ok').count() == 1, quiz_head(page))
        ready(page, BASE + '#home')
        check('Trang chủ sau khi tải lại: “câu 5/18”', '(câu 5/18)' in page.locator('#resume').inner_text())
        ctx.close()

        print('Test 3 – Chuyển chương')
        ctx, page = new_page(browser, 'guest', local=None)
        ready(page, BASE + '#chapter-1')
        page.click('#chf button.btn.pri')
        page.wait_for_selector('.qtext')
        a1 = answer_current(page, True); page.click('#next'); a2 = answer_current(page, False)
        ready(page, BASE + '#chapter-2')
        page.click('label.opt:has(input[value=rand])'); page.click('#chf button.btn.pri')
        dlg = page.locator('.dlg')
        check('Xác nhận trước khi thay lượt đang làm dở', dlg.count() == 1 and 'lượt làm dở' in dlg.inner_text())
        page.click('.dlg [data-yes]')
        page.wait_for_selector('.qtext')
        ids = page.evaluate("JSON.parse(localStorage.getItem('mln.v1')).resume.ids")
        check('Chương 2 ngẫu nhiên: 20 câu, không trùng, đều thuộc Chương 2', len(ids) == 20 and len(set(ids)) == 20 and all(i.startswith('B') for i in ids))
        answer_current(page, True)
        ready(page, BASE + '#chapter-1')
        kpi = page.locator('.card .kpi').first.inner_text()
        n1 = sum(1 for q in BANK['questions'] if q['ch'] == 1)
        check(f'Quay lại Chương 1: vẫn còn 2/{n1} câu đã làm', kpi == f'2/{n1}', kpi)
        st = S(page)
        check('Kết quả Chương 1 còn nguyên trong dữ liệu', st['q'][a1]['c'] == 1 and st['q'][a2]['wr'] is True)
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))
        ctx.close()

        print('Test 4 – Câu sai')
        ctx, page = new_page(browser, 'guest', local=None)
        ready(page, BASE + '#chapter-3')
        page.click('#chf button.btn.pri'); page.wait_for_selector('.qtext')
        wid = answer_current(page, False)
        check('Câu hỏi – đáp tự chấm “chưa đúng” được ghi nhận là sai', S(page)['q'][wid]['wr'] is True)
        ready(page, BASE + '#mistakes')
        check('Câu sai xuất hiện trong sổ tay', page.locator(f'[data-redo="{wid}"]').count() == 1)
        ready(page, BASE + '#home')
        check('Trang chủ: 1 câu trong sổ tay', '1 câu trong sổ tay' in page.locator('.hero').inner_text())
        # trả lời sai thêm lần nữa: không lưu trùng
        ready(page, BASE + '#mistakes'); redo(page, wid)
        answer_current(page, False)
        ready(page, BASE + '#mistakes')
        check('Sai lần 2: sổ tay vẫn chỉ 1 mục, ghi “Sai 2/2 lần”', page.locator('details.card').count() == 1 and 'Sai 2/2 lần' in page.locator('details.card').inner_text())
        redo(page, wid); answer_current(page, True)
        ready(page, BASE + '#mistakes')
        check('Đúng lần 1: vẫn trong sổ tay, “đúng liên tiếp 1/2”', 'đúng liên tiếp 1/2' in page.locator('details.card').inner_text())
        redo(page, wid); answer_current(page, True)
        ready(page, BASE + '#mistakes')
        check('Đúng 2 lần liên tiếp: rời sổ tay, tính là đã nắm vững', page.locator('details.card').count() == 0 and 'Đã nắm vững: 1 câu' in page.locator('#app').inner_text())
        ready(page, BASE + '#stats')
        txt = page.locator('#app').inner_text()
        check('Thống kê cập nhật: 1 câu đã làm, 50% (2/4 lượt), 1 nắm vững, 0 câu sai', f'1/{NQ}' in txt and '50%' in txt and '2/4 lượt' in txt, txt[:200])
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))
        ctx.close()

        print('Test 5 – Luyện đề (Bài tập tổng hợp 40 câu, tự đặt 30 phút)')
        ctx, page = new_page(browser, 'guest', local=None, clock=True)
        ready(page, BASE + '#exams')
        page.select_option('#tl-bt40', '30'); page.click('[data-exam="bt40"]'); page.wait_for_selector('.qtext')
        ex = next(e for e in BANK['exams'] if e['id'] == 'bt40')
        order_ok = True
        for k in range(3):
            if QM[ex['items'][k]['id']]['q'][:30] not in page.locator('.qtext').inner_text(): order_ok = False
            page.click(f'button.op[data-o="{QM[ex["items"][k]["id"]]["a"]}"]'); page.click('#next')
        check('Thứ tự câu giữ nguyên theo đề gốc (3 câu đầu)', order_ok)
        check('Không hiện đáp án/giải thích trước khi nộp', page.locator('.fb, .exp').count() == 0)
        page.click('.pal button[data-go="1"]')
        check('Điều hướng bằng bảng câu: về câu 2, đáp án đã chọn còn nguyên', quiz_head(page) == 'Câu 2/40' and page.locator('button.op.sel').count() == 1)
        page.click('.pal button[data-go="39"]'); check('Nhảy tới câu 40', quiz_head(page) == 'Câu 40/40')
        t0 = page.locator('#timer').inner_text()
        page.clock.run_for(65_000)
        t1 = page.locator('#timer').inner_text()
        check('Đồng hồ đếm ngược chạy (30:00 → 28:55)', t0 in ('30:00', '29:59') and t1 in ('28:55', '28:54'), f'{t0} → {t1}')
        page.click('#submit2'); page.click('.dlg [data-yes]'); page.wait_for_selector('text=Kết quả:')
        res = page.locator('#app').inner_text()
        check('Nộp bài: 3 đúng, 0 sai, 37 bỏ trống, 0.8/10', '0.8/10' in res and re.search(r'3\s*câu đúng', res) and re.search(r'37\s*câu chưa trả lời', res), res[:160])
        page.click('#review'); page.wait_for_selector('.qtext')
        check('Xem lại: hiện đáp án + giải thích, phương án bị khóa', page.locator('.fb').count() == 1 and page.locator('.exp').count() == 1 and page.locator('button.op[disabled]').count() == len(QM[ex['items'][0]['id']]['o']))
        before = S(page)['q']
        page.keyboard.press('b')
        check('Sau khi nộp không đổi được đáp án', S(page)['q'] == before and page.evaluate("document.querySelector('.op.sel')")is None)
        ready(page, BASE + '#exams')
        check('Trang đề lưu điểm lần gần nhất 0.8/10', 'Lần gần nhất: 0.8/10' in page.locator('#app').inner_text())
        # hết giờ: tự nộp
        page.select_option('#tl-bt40', '10'); page.click('[data-exam="bt40"]'); page.wait_for_selector('.qtext'); page.click('button.op >> nth=0')
        page.clock.run_for(10 * 60_000 + 2000)
        page.wait_for_selector('text=Kết quả:', timeout=5000)
        check('Hết giờ: bài được nộp tự động, có kết quả', 'Bài tập tổng hợp' in page.locator('h1').inner_text())
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))
        ctx.close()

        print('Test 6 – Đồng bộ số liệu giữa trang chủ, thống kê, sổ tay')
        ctx, page = new_page(browser, 'guest', local=USER_STATE)
        ready(page)
        page.click('#resume'); page.wait_for_selector('.qtext')
        for k in range(5):
            answer_current(page, k % 2 == 0)
            if page.locator('#next').count(): page.click('#next')
        st = S(page)
        done = sum(1 for v in st['q'].values() if v.get('n'))
        nn = sum(v.get('n', 0) for v in st['q'].values()); cc = sum(v.get('c', 0) for v in st['q'].values())
        wr = sum(1 for v in st['q'].values() if v.get('wr') and not v.get('m'))
        acc = round(cc * 100 / nn)
        ready(page, BASE + '#home'); home = page.locator('.hero').inner_text()
        ready(page, BASE + '#stats'); stats = page.locator('#app').inner_text()
        ready(page, BASE + '#mistakes'); mist = page.locator('details.card').count()
        check(f'Trang chủ khớp dữ liệu ({done}/{NQ}, đúng {acc}%, {wr} câu sổ tay)', f'{done}/{NQ}' in home and f'Tỷ lệ đúng {acc}%' in home and f'{wr} câu trong sổ tay' in home, home)
        check('Thống kê khớp dữ liệu', f'{done}/{NQ}' in stats and f'{acc}%' in stats and f'({cc}/{nn} lượt)' in stats)
        check('Sổ tay khớp dữ liệu', mist == wr, f'{mist} vs {wr}')
        ctx.close()

        print(f'Test 7 – Hiển thị và trả lời toàn bộ {NQ} câu (mọi loại câu) trong một lượt')
        ctx, page = new_page(browser, 'guest', local=None)
        ready(page, BASE + '#search')
        page.click('#sf button.btn.pri'); page.click('#practiceFound'); page.wait_for_selector('.qtext')
        bad = []
        for k in range(NQ):
            if not no_err_view(page) or page.locator('.qtext').count() != 1: bad.append(k); break
            answer_current(page, k % 3 != 0)
            if page.locator('.exp, .model').count() == 0: bad.append(('noexp', k))
            if k < NQ - 1: page.keyboard.press('ArrowRight')
        check(f'Cả {NQ} câu hiển thị, trả lời và hiện giải thích không lỗi', not bad, str(bad))
        page.click('#finish'); page.wait_for_selector('text=Kết quả:')
        check('Hoàn thành lượt: hiện trang kết quả ôn tập', page.locator('table.stack tbody tr').count() == NQ)
        st = S(page)
        check(f'{NQ}/{NQ} câu đã làm; phiên đang làm dở được xóa', sum(1 for v in st['q'].values() if v.get('n')) == NQ and st['resume'] is None)
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))
        ctx.close()

        print('Test 8 – Phiên lưu bị hỏng / ID không tồn tại')
        broken = json.loads(json.dumps(USER_STATE)); broken['resume']['ids'] = ['XX1', 'B31', 'B13']; broken['resume']['i'] = 1
        del broken['resume']['order']; del broken['resume']['self']
        ctx, page = new_page(browser, 'guest', local=broken)
        ready(page)
        page.click('#resume'); page.wait_for_selector('.qtext')
        check('Bỏ ID lạ, bổ sung trường thiếu, mở đúng câu B31', quiz_head(page) == 'Câu 1/2' and QM['B31']['q'][:30] in page.locator('.qtext').inner_text(), quiz_head(page))
        gone = json.loads(json.dumps(USER_STATE)); gone['resume']['ids'] = ['XX1']
        ctx2, page2 = new_page(browser, 'guest', local=gone)
        ready(page2)
        check('Phiên toàn ID lạ: trang chủ hiện “Bắt đầu ôn tập”, không treo', page2.locator('#resume').count() == 0 and page2.locator('text=Bắt đầu ôn tập').count() == 1)
        check('Không có lỗi console', not page.errors and not page2.errors, '; '.join(page.errors + page2.errors))
        ctx.close(); ctx2.close()

        print('Test 9 – Không kết nối được máy chủ / không tải được ngân hàng câu hỏi')
        ctx, page = new_page(browser, 'sb', local=USER_STATE, remote=None)
        page.unroute('**/cdn.jsdelivr.net/**'); page.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
        ready(page)
        page.wait_for_function("document.querySelector('#who').textContent.includes('chưa kết nối')")
        check('Mất kết nối máy chủ: vẫn dùng được ở chế độ khách', page.locator('#resume').count() == 1)
        page.click('#resume'); page.wait_for_selector('.qtext'); check('…và vẫn tiếp tục được câu 3/18', quiz_head(page) == 'Câu 3/18')
        ctx.close()
        ctx, page = new_page(browser, 'guest')
        page.route('**/bank.json', lambda r: r.fulfill(status=503, body='x'))
        page.goto(BASE)
        page.wait_for_selector('text=Không tải được ngân hàng câu hỏi')
        check('Lỗi tải ngân hàng câu hỏi: có thông báo và nút Thử lại', page.locator('text=Thử lại').count() == 1)
        ctx.close()

        print('Test 9b – Bộ hỏi – đáp Chương 3 và tự luận giáo trình (ôn tự chấm từ trang Luyện đề)')
        ctx, page = new_page(browser, 'guest', local=None)
        ready(page, BASE + '#exams')
        check('Bộ toàn tự chấm không có nút “Bắt đầu thi”', page.locator('[data-exam="c3q28"]').count() == 0 and page.locator('[data-practice="c3q28"]').count() == 1)
        page.click('[data-practice="c3q28"]'); page.wait_for_selector('.qtext')
        check('Mở câu 1/28, đúng thứ tự gốc (L01), có hướng dẫn tự nhớ đáp án', quiz_head(page) == 'Câu 1/28' and QM['L01']['q'][:30] in page.locator('.qtext').inner_text() and 'không có các phương án' in page.locator('#app').inner_text())
        page.click('#showModel')
        check('Hiện đáp án theo tài liệu + đối chiếu giáo trình, có nút tự chấm', 'Đáp án theo tài liệu' in page.locator('.model').inner_text() and page.locator('[data-self]').count() == 2)
        page.click('[data-self="1"]')
        check('Tự chấm xong: ghi nhận đúng, nút tự chấm biến mất', S(page)['q']['L01']['c'] == 1 and page.locator('[data-self]').count() == 0)
        page.click('.pal button[data-go="6"]')
        check('Câu L07 hiện nhãn “Cần kiểm tra lại”', 'Cần kiểm tra lại' in page.locator('.qhead').inner_text())
        ready(page, BASE + '#exams'); page.click('[data-practice="gtoq"]')
        page.wait_for_timeout(200)
        if page.locator('.dlg').count(): page.click('.dlg [data-yes]')
        page.wait_for_selector('.qtext')
        page.click('#showModel')
        check('Tự luận giáo trình: có đáp án mẫu dàn ý kèm số trang', quiz_head(page) == 'Câu 1/18' and 'tr.' in page.locator('.model').inner_text())
        ready(page, BASE + '#learn-2')
        check('Trang kiến thức trọng tâm Chương 2 có nút luyện theo chủ đề', page.locator('[data-topic]').count() >= 5)
        ready(page, BASE + '#search'); page.fill('#st', 'xoay oc'); page.click('#sf button.btn.pri')
        check('Tìm kiếm không dấu “xoay oc” ra câu về đường xoáy ốc', page.locator('[data-redo="B04"]').count() == 1)
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))
        ctx.close()

        print('Test 9d – 100 câu Tài liệu học tập ĐHBK (đã trộn vào ngân hàng theo chương)')
        ctx, page = new_page(browser, 'guest', local=None, clock=True)
        ready(page, BASE + '#exams')
        tl = next(e for e in BANK['exams'] if e['id'] == 'tlht')
        QB = {q['id']: q for q in BANK['questions']}
        check('Bộ tlht có 100 câu, câu nào cũng thuộc chương 1–3 và là trắc nghiệm', len(tl['items']) == 100 and all(QB[i['id']]['ty'] == 'mcq' and QB[i['id']]['ch'] in (1, 2, 3) for i in tl['items']))
        page.click('#shufx')
        page.click('[data-exam="tlht"]'); page.wait_for_selector('.qtext')
        check('Thi bộ tlht: 100 câu, câu 1 đúng nguyên văn', quiz_head(page) == 'Câu 1/100' and 'Triết học ra đời sớm ở các nước nào' in page.locator('.qtext').inner_text())
        page.click('.pal button[data-go="3"]')
        check('Câu 4 (trùng K20) hiện lời dẫn và chữ phương án của sách', page.locator('.qtext').inner_text().startswith('Đặc trưng của tri thức triết học có tính') and page.locator('button.op').last.inner_text().endswith('Hệ thống, toàn diện, sâu sắc'))
        page.click('.pal button[data-go="69"]')
        check('Câu 70 (L09 – trước chỉ có hỏi–đáp) nay có 4 phương án', page.locator('button.op').count() == 4 and 'Năng suất lao động xã hội' in page.locator('.opts').inner_text())
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))
        ctx.close()

        print('Test 9e – Câu tự tạo: tách riêng, ô “Trộn câu tự tạo”, đề kiểm tra từ câu tự tạo')
        ctx, page = new_page(browser, 'guest', local=None, clock=True)
        GEN = BANK.get('gen', [])
        nsrc1 = sum(1 for q in BANK['questions'] if q['ch'] == 1)
        ngen1 = sum(1 for q in GEN if q['ch'] == 1)
        check('Có câu tự tạo, mã riêng TK/TB/TL, không lẫn vào ngân hàng có nguồn', len(GEN) >= 100 and all(q['id'][:2] in ('TK', 'TB', 'TL') and q.get('gen') for q in GEN) and not any(q.get('gen') for q in BANK['questions']))
        ready(page, BASE + '#chapter-1')
        check('Mặc định (không tick): Chương 1 chỉ gồm câu có nguồn', page.locator('#cnt').get_attribute('max') == str(nsrc1) and not page.locator('#mix').is_checked())
        page.click('#mix'); page.wait_for_timeout(300)
        check('Tick “Trộn câu tự tạo”: Chương 1 gồm cả câu tự tạo', page.locator('#cnt').get_attribute('max') == str(nsrc1 + ngen1))
        page.check('#chf input[value=all]'); page.click('#chf button.btn.pri'); page.wait_for_selector('.qtext')
        ids = page.evaluate("JSON.parse(localStorage.getItem('mln.v1')).resume.ids")
        check('Lượt “Toàn bộ chương” khi trộn có cả câu tự tạo và câu có nguồn', any(i.startswith('TK') for i in ids) and any(i.startswith('K') for i in ids))
        ready(page, BASE + '#exams'); page.click('[data-practice="gen2"]'); page.wait_for_selector('.qtext')
        check('Câu tự tạo hiện nhãn “Câu tự tạo”', page.locator('.qhead .chip.gen').count() == 1)
        ready(page, BASE + '#exams')
        check('Trang Luyện đề có mục câu tự tạo riêng (3 bộ theo chương) và nút đề kiểm tra', page.locator('[data-practice="gen1"]').count() == 1 and page.locator('[data-practice="gen3"]').count() == 1 and page.locator('#mockgBtn').count() == 1)
        check('Ô trộn vẫn đang bật ở trang Luyện đề (nhớ lựa chọn)', page.locator('#mix').is_checked())
        page.click('#mockgBtn'); page.wait_for_selector('.qtext')
        ids = page.evaluate("JSON.parse(localStorage.getItem('mln.v1')).resume.ids")
        check('Đề kiểm tra từ câu tự tạo: 40 câu, toàn câu tự tạo, đúng tỉ lệ 10/17/13, 50 phút', len(ids) == 40 and all(i[:1] == 'T' for i in ids) and [sum(i[:2] == p for i in ids) for p in ('TK', 'TB', 'TL')] == [10, 17, 13] and page.locator('#timer').inner_text() in ('50:00', '49:59'))
        page.reload(); page.wait_for_selector('.qtext')
        check('Tải lại giữa đề kiểm tra câu tự tạo: giữ nguyên đề', page.evaluate("JSON.parse(localStorage.getItem('mln.v1')).resume.ids") == ids and quiz_head(page) == 'Câu 1/40')
        ready(page, BASE + '#exams'); page.click('#mix'); page.wait_for_timeout(300)
        page.click('#mockBtn'); page.wait_for_selector('.qtext')
        check('Bỏ tick: đề thi thử chỉ gồm câu có nguồn', not any(i.startswith('T') for i in page.evaluate("JSON.parse(localStorage.getItem('mln.v1')).resume.ids")))
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))
        ctx.close()

        print('Test 9f – Đảo phương án ở mỗi lượt làm mới, xem lại lượt cũ giữ nguyên')
        ctx, page = new_page(browser, 'guest', local=None, clock=True)
        ready(page, BASE + '#exams')
        check('Mặc định bật đảo phương án', page.locator('#shufx').is_checked())
        def opts():
            return [page.locator('.qtext').inner_text()] + [b.get_attribute('data-o') for b in page.locator('button.op').all()]
        def run_all():
            seq = []
            for k in range(40):
                page.click(f'.pal button[data-go="{k}"]'); seq.append(opts())
            return seq
        page.click('[data-exam="hk233"]'); page.wait_for_selector('.qtext')
        a1 = run_all()
        page.reload(); page.wait_for_selector('.qtext')
        check('Tải lại giữa lượt: thứ tự phương án giữ nguyên', run_all() == a1)
        page.click('button.op >> nth=0'); page.click('#submit2'); page.click('.dlg [data-yes]'); page.wait_for_selector('text=Kết quả:')
        page.click('#review'); page.wait_for_selector('.qtext')
        check('Xem lại sau khi nộp: thứ tự phương án như lúc làm', run_all() == a1)
        ready(page, BASE + '#exams'); page.click('[data-exam="hk233"]'); page.wait_for_selector('.qtext')
        a2 = run_all()
        ex = next(e for e in BANK['exams'] if e['id'] == 'hk233')
        orig = [[str(i) for i in (it['perm'] or range(len(QM[it['id']]['o'])))] for it in ex['items']]
        check('Lượt làm mới: thứ tự phương án khác lượt trước và khác thứ tự gốc của đề', a2 != a1 and sum(x[1:] != o for x, o in zip(a2, orig)) >= 20)
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))
        ctx.close()

        print('Test 9c – Đề thi thật 1494 (50 phút) và Đề thi thử theo cấu trúc đề thật')
        ctx, page = new_page(browser, 'guest', local=None, clock=True)
        ready(page, BASE + '#exams')
        page.click('#shufx')  # tắt đảo phương án để kiểm tra đúng thứ tự gốc của đề
        page.click('[data-exam="hk233"]'); page.wait_for_selector('.qtext')
        ex = next(e for e in BANK['exams'] if e['id'] == 'hk233')
        check('Đề 1494: 40 câu, đồng hồ 50:00, câu 1 đúng nguyên văn', quiz_head(page) == 'Câu 1/40' and page.locator('#timer').inner_text() in ('50:00', '49:59') and 'Mọi sự vật, hiện tượng' in page.locator('.qtext').inner_text())
        page.click('.pal button[data-go="10"]')
        check('Câu 11 (trùng B06) hiện đúng lời dẫn và thứ tự phương án của đề', 'Sự thống nhất của các mặt đối lập mang tính' in page.locator('.qtext').inner_text() and page.locator('button.op').first.inner_text().endswith('cụ thể, khách quan'))
        page.click('#submit2'); page.click('.dlg [data-yes]'); page.wait_for_selector('text=Kết quả:')
        ready(page, BASE + '#exams'); page.click('#mockBtn'); page.wait_for_selector('.qtext')
        st = S(page); ids = st['resume']['ids']; chs = [QM[i]['ch'] for i in ids]
        check('Đề thi thử: 40 câu trắc nghiệm, không trùng, đúng tỉ lệ 10/17/13', len(ids) == 40 and len(set(ids)) == 40 and all(QM[i]['ty'] == 'mcq' for i in ids) and (chs.count(1), chs.count(2), chs.count(3)) == (10, 17, 13), str((chs.count(1), chs.count(2), chs.count(3))))
        check('Đề thi thử: có câu vận dụng, đồng hồ 50 phút', sum(QM[i]['d'] == 3 for i in ids) >= 10 and page.locator('#timer').inner_text() in ('50:00', '49:59'))
        page.click(f'button.op[data-o="{QM[ids[0]]["a"]}"]')
        page.reload(); page.wait_for_selector('.qtext')
        check('Tải lại giữa đề thi thử: giữ nguyên đề và đáp án đã chọn', S(page)['resume']['ids'] == ids and page.locator('button.op.sel').count() == 1)
        page.click('#submit2'); page.click('.dlg [data-yes]'); page.wait_for_selector('text=Kết quả:')
        check('Nộp đề thi thử: có điểm, lưu điểm gần nhất', 'Đề thi thử' in page.locator('h1').inner_text() and S(page)['exams'].get('mock'))
        check('Không có lỗi console', not page.errors, '; '.join(page.errors))
        ctx.close()

        print('Test 10 – Di động 390px: không tràn ngang ở câu tự luận và trang kết quả')
        ctx, page = new_page(browser, 'guest', local=USER_STATE, viewport=(390, 844))
        ready(page); page.click('#resume'); page.wait_for_selector('.qtext')
        w1 = page.evaluate('document.documentElement.scrollWidth')
        page.screenshot(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mobile_essay.png'))
        check('Không tràn ngang (scrollWidth = 390)', w1 <= 390, str(w1))
        ctx.close()

        browser.close()
    srv.shutdown()
    ok = sum(1 for r in results if r[1]); print(f'\nKẾT QUẢ: {ok}/{len(results)} kiểm tra đạt')
    sys.exit(0 if ok == len(results) else 1)

if __name__ == '__main__':
    main()

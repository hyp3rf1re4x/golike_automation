# -*- coding: utf-8 -*-
import sys
import re
import time
import unicodedata

import cv2
import uiautomator2 as u2
from captcha_detector import detect_traditional_captcha
from slide_to_verify import solve_captcha_workflow, check_captcha_exists
from coords import BASE_W, BASE_H, THREADS_POS as GOLIKE_POS

try:
    import easyocr
except ImportError:
    easyocr = None

# ============================ 1. CẤU HÌNH CHUNG ============================
d = u2.connect()

BASE_W, BASE_H = 1080, 2340

# Chỉ giữ lại ảnh dấu X đỏ popup lỗi
DIR_SCREENSHOT = r"C:\Users\Admin\Desktop\automation\golike\screenshot"
PATH_ICON_X_LOI = f"{DIR_SCREENSHOT}\\icon_x_loi.png"
_OCR_READER = None


# ============================ 2. TIỆN ÍCH & TOẠ ĐỘ ============================
def fold(s):
    """Bỏ dấu tiếng Việt, chuyển đ/Đ -> d, viết thường và gom khoảng trắng."""
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("đ", "d").replace("Đ", "D").lower()
    return re.sub(r"\s+", " ", s).strip()


def click_scale(d, x, y, base_w=BASE_W, base_h=BASE_H, delay=3, label=""):
    """Quy đổi tọa độ gốc 1080x2340 sang kích thước thiết bị hiện tại và click."""
    w, h = d.window_size()
    real_x = int((x / base_w) * w)
    real_y = int((y / base_h) * h)
    if label:
        print(f"[+] Click '{label}': gốc ({x}, {y}) -> thật ({real_x}, {real_y})")
    d.click(real_x, real_y)
    if delay > 0:
        time.sleep(delay)


def tap_golike(d, key, delay=2.0):
    """Bấm toạ độ cố định trên GoLike theo tên key trong GOLIKE_POS."""
    x, y = GOLIKE_POS[key]
    click_scale(d, x, y, delay=delay, label=key)


def back_to_golike():
    """Quay lại ứng dụng GoLike."""
    d.shell("am start -n com.golike/com.golike.MainActivity")
    time.sleep(3)


def is_skip_combo_pressed():
    """Kiểm tra tổ hợp phím Ctrl + Space trên Windows để bỏ qua thời gian chờ."""
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        user32 = ctypes.windll.user32
        return (
            (user32.GetAsyncKeyState(0x11) & 0x8000) != 0
            and (user32.GetAsyncKeyState(0x20) & 0x8000) != 0
        )
    except Exception:
        return False


def wait_with_skip(seconds=100):
    """Dừng chờ `seconds` giây; nhấn Ctrl + Space để bỏ qua ngay."""
    print(f"[!] Captcha chưa tắt -> Dừng chờ {seconds}s (Nhấn tổ hợp Ctrl + Space để bỏ qua)...")
    end = time.time() + seconds
    last_print = -1
    while True:
        rem = int(round(end - time.time()))
        if rem <= 0:
            print("[+] Đã hết thời gian chờ, mặc định tính hoàn thành.")
            return
        if is_skip_combo_pressed():
            print("[+] Đã nhận tổ hợp phím Ctrl + Space -> Bỏ qua chờ, mặc định tính hoàn thành!")
            time.sleep(0.4)
            return
        if rem != last_print and (rem % 10 == 0 or rem <= 5):
            print(f"    ... còn {rem}s (Nhấn Ctrl + Space để bỏ qua)", flush=True)
            last_print = rem
        time.sleep(0.15)


# ============================ 3. NHẬN DIỆN MÀN HÌNH (OPENCV & OCR) ============================
def get_ocr_reader():
    global _OCR_READER
    if _OCR_READER is None and easyocr is not None:
        _OCR_READER = easyocr.Reader(["vi", "en"], gpu=False, verbose=False)
    return _OCR_READER


def ocr_screen(d, min_conf=0.3):
    """
    Chụp màn hình từ RAM và đọc toàn bộ chữ bằng EasyOCR.
    Trả về list (text_fold, conf, real_cx, real_cy) đã quy đổi sang window_size.
    """
    reader = get_ocr_reader()
    if reader is None:
        print("[-] Chưa cài easyocr! Chạy: pip install easyocr")
        return []

    screen_raw = d.screenshot(format="opencv")
    if screen_raw is None:
        return []

    img_h, img_w = screen_raw.shape[:2]
    win_w, win_h = d.window_size()

    items = []
    for box, text, conf in reader.readtext(screen_raw):
        if conf < min_conf:
            continue
        cx = sum(p[0] for p in box) / 4
        cy = sum(p[1] for p in box) / 4
        real_cx = int(round(cx * win_w / img_w))
        real_cy = int(round(cy * win_h / img_h))
        items.append((fold(text), conf, real_cx, real_cy))
    items.sort(key=lambda it: it[3])
    return items


def ocr_contains(d, phrases, min_conf=0.3):
    """Kiểm tra một hoặc nhiều cụm chữ có xuất hiện qua OCR hay không."""
    if isinstance(phrases, str):
        phrases = (phrases,)
    targets = [fold(p) for p in phrases]

    items = ocr_screen(d, min_conf=min_conf)
    if not items:
        return False

    for text, _, _, _ in items:
        if any(t in text for t in targets):
            return True

    full_text = " ".join(text for text, _, _, _ in items)
    return any(t in full_text for t in targets)


def find_ocr_pos(d, phrases, min_conf=0.3):
    """Tìm toạ độ (x, y) đầu tiên khớp một trong các cụm chữ `phrases` (ưu tiên theo thứ tự)."""
    if isinstance(phrases, str):
        phrases = (phrases,)
    targets = [fold(p) for p in phrases]

    items = ocr_screen(d, min_conf=min_conf)
    for target in targets:
        for text, conf, cx, cy in items:
            if target in text:
                return (cx, cy), text, conf
    return None, "", 0.0


def find_and_tap_ocr(d, phrases, timeout=6, interval=0.8, min_conf=0.3, delay=1.5):
    """Quét OCR liên tục cho đến khi thấy cụm chữ thì bấm vào tâm chữ đó."""
    end = time.time() + timeout
    while True:
        pos, matched_text, conf = find_ocr_pos(d, phrases, min_conf=min_conf)
        if pos is not None:
            print(f"[+] OCR thấy '{matched_text}' (conf={conf:.2f}) -> Bấm {pos}")
            d.click(pos[0], pos[1])
            if delay > 0:
                time.sleep(delay)
            return True
        if time.time() >= end:
            print(f"[-] Quét OCR hết {timeout}s không thấy: {phrases}")
            return False
        time.sleep(interval)


def find_template_center(d, template_path, confidence=0.75):
    """Resize ảnh màn hình về 1080x2340 trước khi quét template."""
    screen_raw = d.screenshot(format="opencv")
    if screen_raw is None:
        return None

    screen = cv2.resize(screen_raw, (BASE_W, BASE_H))
    template = cv2.imread(template_path)
    if template is None:
        return None

    gray_screen = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
    gray_template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    h_temp, w_temp = gray_template.shape[:2]

    res = cv2.matchTemplate(gray_screen, gray_template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)

    if max_val >= confidence:
        center_x = max_loc[0] + w_temp // 2
        center_y = max_loc[1] + h_temp // 2
        w_real, h_real = d.window_size()
        return (int(center_x * w_real / BASE_W), int(center_y * h_real / BASE_H))

    return None


# ============================ 4. CAPTCHA & POPUP ============================
def wait_for_captcha_and_solve(d, timeout=4):
    """Chờ Captcha 3 điểm hiển thị trong khoảng timeout và giải ngay."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        if check_captcha_exists(d):
            print("[!] Phát hiện Captcha 3 điểm! Tiến hành giải...")
            solve_captcha_workflow()
            time.sleep(3)
            return True
        time.sleep(0.8)
    return False


def xu_ly_captcha_hoan_thanh(d):
    """
    Nhận diện captcha truyền thống sau khi nhấn 'Hoàn thành':
    - 'none': không có captcha.
    - 'retried': đã bấm (540, 1780), captcha tắt và đã bấm lại 'Hoàn thành' (540, 840).
    - 'done_manual': captcha không tắt, chờ 100s (hoặc Ctrl+Space) và mặc định hoàn thành.
    """
    if not detect_traditional_captcha(d):
        return "none"

    print("[!] Phát hiện Captcha truyền thống! Bấm tọa độ (540, 1780)...")
    tap_golike(d, "captcha_verify", delay=2.5)

    if not detect_traditional_captcha(d):
        print("[+] Captcha truyền thống đã tắt! Nhấn lại phím 'Hoàn thành' (540, 840)...")
        tap_golike(d, "hoan_thanh", delay=3)
        return "retried"

    wait_with_skip(100)
    return "done_manual"


def check_popup_error():
    """Kiểm tra popup 'Lỗi' (qua Text hoặc dấu X đỏ)."""
    if d(text="Lỗi").exists(timeout=2) or d(textContains="Hệ thống không thể kiểm tra").exists(timeout=2):
        print("[!] Phát hiện popup Lỗi (qua Text)!")
        return True

    pos_x = find_template_center(d, PATH_ICON_X_LOI, confidence=0.70)
    if pos_x is not None:
        print(f"[!] Phát hiện dấu X đỏ popup Lỗi tại {pos_x} (qua OpenCV)!")
        return True

    return False


def check_het_jobs_va_dung():
    """Quét OCR tìm 'Hiện tại chưa có jobs mới'; nếu thấy bấm OK và trả về True để dừng."""
    if ocr_contains(d, ("Hiện tại chưa có jobs mới", "hien tai chua co job moi")):
        print("[!] OCR phát hiện: 'Hiện tại chưa có jobs mới'!")
        tap_golike(d, "het_jobs_ok", delay=1.5)
        print("[!] Đã bấm OK -> Dừng chương trình.")
        return True
    return False


def handle_initial_popups():
    """Xử lý popup 'Đã hiểu' / 'Đồng ý' nếu xuất hiện."""
    if d(text="Đã hiểu").exists(timeout=2):
        d(text="Đã hiểu").click(timeout=3)
        time.sleep(2)
        if d(text="Đồng ý").exists(timeout=2):
            d(text="Đồng ý").click(timeout=3)
            time.sleep(2)


# ============================ 5. NHẬN DIỆN LOẠI JOB (OCR) ============================
JOB_OCR_PHRASES = (
    ("tang luot theo doi", "FOLLOW"),
    ("tang like cho bai viet", "LIKE"),
    ("tang share cho bai viet", "SHARE"),
    ("tang comment cho bai viet", "COMMENT"),
    ("tang luot comment", "COMMENT"),
)

JOB_OCR_KEYS = (
    ("theo doi", "FOLLOW"),
    ("like", "LIKE"),
    ("share", "SHARE"),
    ("comment", "COMMENT"),
    ("binh luan", "COMMENT"),
)


def job_from_ocr(d, min_conf=0.3):
    items = ocr_screen(d, min_conf=min_conf)
    if not items:
        return None

    for text, _, _, _ in items:
        for phrase, job in JOB_OCR_PHRASES:
            if phrase in text:
                return job

    full_text = " ".join(text for text, _, _, _ in items)
    for phrase, job in JOB_OCR_PHRASES:
        if phrase in full_text:
            return job

    for only_title in (True, False):
        for text, _, _, _ in items:
            if only_title and "tang" not in text:
                continue
            for key, job in JOB_OCR_KEYS:
                if key in text:
                    return job
    return None


def detect_job(d, timeout=8, interval=1.0):
    end = time.time() + timeout
    while True:
        job = job_from_ocr(d)
        if job:
            print(f"[+] Nhận diện loại job (OCR): {job}")
            return job
        if time.time() >= end:
            print("[-] Hết thời gian quét OCR, không nhận diện được loại job.")
            return None
        time.sleep(interval)


# ============================ 6. THAO TÁC TRÊN THREADS ============================
def follow():
    """Thực hiện Follow ngoài trang cá nhân Threads."""
    btn_follow = d(resourceId="profile_screen_follow_button")
    if btn_follow.exists(timeout=8):
        btn_follow.click()
        print("[+] Đã bấm Follow!")
        time.sleep(1.5)
        back_to_golike()
        return True

    print("[-] Không tìm thấy trang cá nhân hoặc nút Follow trên Threads!")
    back_to_golike()
    return False


def has_reply_to():
    """Kiểm tra có dòng chữ 'Reply to' trên màn hình bài viết Threads hay không."""
    if d(textContains="Reply to").exists(timeout=4) or d(descriptionContains="Reply to").exists(timeout=2):
        return True
    return False


def like_post():
    """
    Thực hiện Thả tim bài viết trên Threads.
    Nếu không nhìn thấy dòng chữ 'Reply to' -> quay về GoLike và trả về False để bấm 'Bỏ qua job'.
    """
    if not has_reply_to():
        print("[-] Không thấy dòng chữ 'Reply to' -> quay về GoLike bỏ qua job!")
        back_to_golike()
        return False

    btn_like = d(resourceId="feed_post_ufi_like_button")
    if btn_like.exists(timeout=6):
        btn_like.click()
        print("[+] Đã thả tim!")
        time.sleep(1.5)
        back_to_golike()
        return True

    print("[-] Không tìm thấy bài viết hoặc nút thả tim trên Threads!")
    back_to_golike()
    return False


def comments():
    """
    Chu trình thực hiện Job TĂNG COMMENT CHO BÀI VIẾT (dùng OCR):
    1. Quét và bấm 'Click để Copy bình luận' hoặc 'Click để Copy'.
    2. Lướt xuống đến khi thấy chữ 'Thread' rồi bấm vào.
    3. Quét và bấm 'Reply to...'.
    4. Paste nội dung bình luận rồi bấm gửi.
    5. Quay về GoLike để bấm 'Hoàn thành'.
    """
    complete = True
    print("[*] Bắt đầu job TĂNG COMMENT CHO BÀI VIẾT (OCR)...")

    # 1. Bấm Click để Copy bình luận / Click để Copy
    copied = find_and_tap_ocr(
        d,
        ("Click để Copy bình luận", "Click để Copy", "copy binh luan"),
        timeout=5,
        delay=1.5,
    )
    if not copied:
        print("[!] OCR không thấy 'Click để Copy', bấm tọa độ dự phòng (280, 860)...")
        tap_golike(d, "copy_fallback", delay=1.5)

    # 2. Lướt tìm chữ 'Thread' bằng OCR rồi bấm
    opened_thread = False
    for attempt in range(6):
        pos, matched_text, conf = find_ocr_pos(d, ("thread",), min_conf=0.3)
        if pos is not None:
            print(f"[+] OCR thấy '{matched_text}' (conf={conf:.2f}, lần {attempt + 1}) -> Bấm {pos}")
            d.click(pos[0], pos[1])
            opened_thread = True
            time.sleep(3.5)
            break
        print(f"[!] Chưa thấy 'Thread', vuốt màn hình xuống (lần {attempt + 1}/6)...")
        d.swipe(0.5, 0.7, 0.5, 0.4, duration=0.25)
        time.sleep(1.5)

    if not opened_thread:
        print("[-] Không tìm thấy chữ 'Thread' sau khi lướt màn hình!")
        return False

    try:
        # 3. Quét OCR tìm và bấm 'Reply to...'
        if not find_and_tap_ocr(d, ("reply to",), timeout=8, delay=1.5):
            print("[-] Không thấy dòng chữ 'Reply to...' trên Threads!")
            back_to_golike()
            return False

        # 4. Paste nội dung
        d.shell("input keyevent 279")
        print("[+] Đã dán nội dung bằng keyevent PASTE")
        time.sleep(1.2)

        # Dự phòng nếu ô nhập vẫn trống
        edit_cmt = d(className="android.widget.EditText")
        if edit_cmt.exists(timeout=1):
            cur_text = (edit_cmt.info.get("text") or "").strip()
            if not cur_text:
                try:
                    clip = d.clipboard
                except Exception:
                    clip = ""
                if clip:
                    edit_cmt.set_text(clip)
                    print(f"[+] Đã dán lại từ clipboard: '{clip}'")
                    time.sleep(1.0)

        # 5. Quét OCR tìm nút gửi ('Post' / 'Đăng' / 'Gửi')
        posted = find_and_tap_ocr(d, ("post", "dang", "gui"), timeout=4, delay=2.5)
        if not posted:
            print("[!] OCR không thấy nút gửi, bấm tọa độ dự phòng (980, 2000)...")
            click_scale(d, 980, 2000, delay=2.5, label="post_fallback")

    except Exception as e:
        print(f"[-] Xảy ra ngoại lệ khi comment trên Threads: {e}")
        complete = False

    back_to_golike()
    return complete


# ============================ 7. HOÀN THÀNH / BỎ QUA JOB GOLIKE ============================
def finish_job():
    """Bấm 'Hoàn thành' bằng toạ độ cố định (540, 840), xử lý Captcha và bắt popup lỗi."""
    print("[*] Bấm phím 'Hoàn thành' tại toạ độ (540, 840)...")
    tap_golike(d, "hoan_thanh", delay=2.5)

    cap_res = xu_ly_captcha_hoan_thanh(d)
    if cap_res == "done_manual":
        return True

    if check_popup_error():
        print("[x] Nhấn Hoàn thành bị LỖI! Tiến hành bấm OK...")
        if d(text="OK").exists(timeout=3):
            d(text="OK").click()
        else:
            tap_golike(d, "popup_ok", delay=2)
        time.sleep(2)
        return False

    return True


def baocao():
    """Bấm 'Bỏ qua job' (540, 1100) rồi nhấn thẳng 'popup_ok' (540, 1250)."""
    print("[*] Bấm phím 'Bỏ qua job' tại toạ độ (540, 1100)...")
    tap_golike(d, "bo_qua_job", delay=1.5)
    print("[*] Bấm 'popup_ok' tại toạ độ (540, 1250) để quay lại làm job mới...")
    tap_golike(d, "popup_ok", delay=1.5)


# ============================ 8. VÒNG LẶP CHÍNH ============================
def nhan_job_golike():
    """Điều hướng nhận job trên GoLike."""
    tap_golike(d, "tab_kiem_xu", delay=3)
    tap_golike(d, "icon_threads", delay=3)
    tap_golike(d, "nhan_job_ngay", delay=1)


def main():
    print("[*] Bắt đầu tự động hóa GoLike Threads (OCR). Nhấn Ctrl + C để dừng.")

    try:
        while True:
            nhan_job_golike()

            if check_het_jobs_va_dung():
                break

            wait_for_captcha_and_solve(d, timeout=4)

            if check_het_jobs_va_dung():
                break

            wait_for_captcha_and_solve(d, timeout=4)

            handle_initial_popups()

            # Nhận diện loại Job bằng OCR
            job_type = detect_job(d)

            if job_type == "FOLLOW":
                tap_golike(d, "mo_threads", delay=3)  # (540, 550)
                complete = follow()

            elif job_type == "LIKE":
                tap_golike(d, "mo_threads", delay=3)  # (540, 550)
                complete = like_post()

            elif job_type == "COMMENT":
                complete = comments()

            elif job_type == "SHARE":
                print("[!] Đã nhận diện job SHARE nhưng chưa có hàm xử lý -> bỏ qua job.")
                complete = False

            else:
                print("[?] Không nhận diện được loại job hoặc bị lệch màn hình...")
                time.sleep(5)
                continue

            if complete:
                complete = finish_job()

            if not complete:
                print("[!] Tiến trình gặp sự cố hoặc bị bỏ qua. Đang bấm 'Bỏ qua job' + 'popup_ok'...")
                baocao()
                continue

            time.sleep(3.5)

    except KeyboardInterrupt:
        print("\n[!] Đã dừng chương trình.")


if __name__ == "__main__":
    main()

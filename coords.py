"""
Bảng toạ độ dùng chung cho GoLike (quy chuẩn gốc 1080x2340).
"""

BASE_W, BASE_H = 1080, 2340
COMMON_POS = {
    "tab_kiem_xu":      (325, 2125), #Tab kiếm xu ở thanh dưới cùng

    # Popup xác nhận lần đầu ("Xác nhận làm việc bằng app")
    "da_hieu":          (175, 1441), #Nút đã hiểu
    "dong_y":           (913, 1412), #Nút đồng ý

    # Captcha truyền thống khi nhấn Hoàn thành
    "captcha_verify":   (540, 1780),

    # Quy trình bên trong màn hình Báo lỗi (TikTok / Instagram)
    "ly_do_not_found":  (540, 1050), # Không tìm thấy bài viết
    "ly_do_private":    (540, 1180), # Tài khoản riêng tư
    "ly_do_finish":     (540, 1310), # Báo cáo hoàn thành thất bại
    "gui_bao_cao":      (540, 1750),
    "bao_cao_ok":       (540, 1350),
}

# --- Toạ độ vuốt (x1, y1, x2, y2) ---
SWIPE_POS = {
    "report_scroll":    (540, 1600, 540, 1000),  # Vuốt trong màn hình báo lỗi
}

# --- TikTok ---
TIKTOK_POS = {
    **COMMON_POS,
    "icon_tiktok":      (300, 1400),
    "nhan_job_ngay":    (460, 1280),

    "mo_link_app":      (540, 840),     # Mở TikTok (Follow / Like)
    "click_de_copy":    (540, 723),     # Click để Copy (Comment)
    "mo_app_comment":   (540, 870),     # Mở TikTok (Comment)

    "hoan_thanh":       (540, 870),
    "bao_loi":          (540, 1017),
    "popup_ok":         (540, 1600),
    "hoan_thanh_ok":    (540, 1600),

    # Dự phòng trên app TikTok
    "tt_cmt_icon":      (990, 1490),
    "tt_post_cmt":      (980, 2000),
}

# --- Instagram ---
INSTAGRAM_POS = {
    **COMMON_POS,
    "icon_instagram":   (800, 950),
    "nhan_job_ngay":    (460, 1280),

    "mo_link_app":      (540, 773),     # Mở Instagram (Follow / Like)
    "click_de_copy":    (540, 723),     # Click để Copy (Comment)
    "mo_app_comment":   (540, 870),     # Mở Instagram (Comment)

    "hoan_thanh":       (540, 870),
    "bao_loi":          (540, 1017),
    "popup_ok":         (540, 1600),
    "hoan_thanh_ok":    (540, 1600),

    # Dự phòng trên app Instagram
    "ig_review_follow": (540, 2071),
    "ig_post_cmt":      (980, 2000),
}

# --- Threads ---
THREADS_POS = {
    **COMMON_POS,
    "icon_threads":     (800, 1400), # Vị trí Threads trong tab Kiếm xu
    "nhan_job_ngay":    (750, 950),  # Nút Nhận job ngay

    "mo_threads":       (540, 550),  # Mở Threads (Follow / Like)
    "hoan_thanh":       (540, 840),  # Phím Hoàn thành
    "bo_qua_job":       (540, 1100), # Phím Bỏ qua job
    "popup_ok":         (540, 1250), # OK khi bỏ qua / lỗi
    "het_jobs_ok":      (540, 1600), # OK khi hết jobs

    # Dự phòng
    "copy_fallback":    (280, 860),
    "post_fallback":    (980, 2000),
}

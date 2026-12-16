import json
import urllib.request
from datetime import datetime, timezone, timedelta
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

# --- CẤU HÌNH KÍCH THƯỚC ẢNH (Tự động co giãn chữ và bố cục theo kích thước máy) ---
WIDTH, HEIGHT = 1260, 2800

# --- LỊCH THI (Định dạng YYYY-MM-DD, giờ HH:MM) ---
EXAMS = [
    {"date": "2027-01-05", "time": "09:30", "kip": "Kíp 2", "name": "Phương pháp tính & MATLAB"},
    {"date": "2027-01-05", "time": "15:00", "kip": "Kíp 4", "name": "Tâm lý học ứng dụng (N2)"},
    {"date": "2027-01-07", "time": "07:00", "kip": "Kíp 1", "name": "Vật lý đại cương 2"},
    {"date": "2027-01-09", "time": "07:00", "kip": "Kíp 1", "name": "Xác suất thống kê"},
    {"date": "2027-01-13", "time": "09:30", "kip": "Kíp 2", "name": "Lý thuyết mạch điện I"},
    {"date": "2027-01-14", "time": "09:30", "kip": "Kíp 2", "name": "Triết học Mác - Lênin"},
    {"date": "2027-01-23", "time": "07:00", "kip": "Kíp 1-5", "name": "Kỹ năng mềm"},
]

QUOTES = [
    ("Hãy nghĩ về sự đau đớn của việc học ngay bây giờ, và sau đó hãy nghĩ về niềm hạnh phúc của sự thành công sau này.", "Jim Rohn"),
    ("Hãy làm những việc ngày hôm nay mà người khác không chịu làm, để bạn có cuộc sống ngày mai mà người khác không thể có.", "Jerry Rice"),
    ("Tôi không sợ người biết một ngàn cú đá, nhưng tôi sợ người đã luyện một cú đá một ngàn lần.", "Bruce Lee"),
    ("Học không bao giờ là đau khổ. Đau khổ chỉ đến từ việc không hiểu.", "John Wooden"),
    ("Không có gì giúp bạn tiến bộ nhanh chóng hơn việc tự giáo dục và tự học.", "Jim Rohn"),
    ("Hãy sống như bạn sẽ chết ngày mai, và hãy học như bạn sẽ sống mãi mãi.", "Mahatma Gandhi"),
    ("Nếu bạn không thể giải quyết vấn đề, đó chính là vấn đề. Hãy học cách giải quyết vấn đề.", "Tony Robbins"),
    ("Sự thành công đến từ sự chuẩn bị, sự học hỏi và sẵn sàng làm việc chăm chỉ.", "Colin Powell"),
    ("Không có sự đầu tư nào quý giá hơn việc nâng cao kiến thức của bản thân.", "Benjamin Franklin"),
    ("Hãy tìm kiếm kiến thức với tinh thần tò mò của một đứa trẻ.", "Stephen Hawking"),
    ("Đừng ngần ngại đặt câu hỏi và không ngừng tìm kiếm câu trả lời.", "Albert Einstein"),
    ("Kiến thức là chìa khóa mở cánh cửa của tương lai.", "Malcolm X"),
    ("Hãy nhìn vào bản thân bạn như một dự án không ngừng, luôn cần phải hoàn thiện và phát triển.", "Epictetus"),
    ("Nâng cao kiến thức của bạn là con đường đơn giản nhất để nâng cao giá trị của chính bạn.", "Brian Tracy"),
    ("Khi bạn ngừng học, bạn ngừng phát triển. Hãy biến sự học thành một phần tất yếu mỗi ngày.", "John F. Kennedy"),
    ("Thất bại là cơ hội học tập mới. Nếu bạn không thất bại, bạn chưa học hết.", "Zig Ziglar"),
    ("Hãy học từ những người giỏi, nhưng hãy tạo ra điều gì đó mới và độc đáo từ chính bạn.", "Michael Jordan"),
    ("Học từ ngày hôm qua, sống cho ngày hôm nay, hy vọng cho ngày mai.", "Albert Einstein"),
    ("Điều quan trọng không phải là bạn đã đến từ đâu, mà là bạn đang hướng về đâu.", "Zig Ziglar"),
    ("Hãy nhìn thấy giáo dục như là sức mạnh để thay đổi thế giới.", "Nelson Mandela"),
    ("Không có con đường nhanh chóng đến thành công. Điều quan trọng là hành trình và sự học hỏi.", "Zig Ziglar"),
    ("Sự hiểu biết không bao giờ là đủ. Hãy kiên trì trong việc học hỏi và phát triển.", "Louis Pasteur"),
    ("Học hỏi là kho báu mà không có ai có thể lấy mất từ bạn.", "B.B. King"),
    ("Không có sự học, không có sự tiến bộ.", "C.S. Lewis"),
    ("Sự học hỏi không phải là thu thập thông tin, mà là thay đổi cách bạn nghĩ và hành động.", "Tony Robbins"),
    ("Hãy xem thất bại như là bước tiến về phía trước, không phải là dấu chấm hết.", "Denis Waitley"),
    ("Người học tốt không phải là người giỏi nhất, mà là người không ngừng học hỏi.", "John C. Maxwell"),
    ("Tâm hồn con người được tạo nên để khám phá, học hỏi và không ngừng phát triển.", "Aristotle"),
    ("Kiến thức không bao giờ là đủ. Nó là một hành trình không có hồi kết.", "Neil deGrasse Tyson"),
    ("Đừng bao giờ ngần ngại đặt ra câu hỏi, vì sự hiểu biết chính là quyền lực.", "Francis Bacon"),
    ("Học hỏi không bao giờ kết thúc. Nó chỉ dừng lại khi bạn từ chối học hỏi.", "Richard Branson"),
    ("Hãy là người không ngừng học hỏi, vì thế giới thay đổi rất nhanh và chỉ người học hỏi mới theo kịp.", "Eric Hoffer"),
]

VN_WEEKDAYS = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"]


def get_font(path, size):
    # Không nuốt lỗi để tránh fallback về font bitmap 10px lỗi tiếng Việt
    return ImageFont.truetype(path, max(12, int(size)))


def fetch_bing_background():
    """Tải ảnh Bing (ưu tiên UHD, lùi về 1920x1080, cuối cùng mới dùng gradient)."""
    try:
        api_url = "https://www.bing.com/HPImageArchive.aspx?format=js&idx=0&n=1&mkt=en-US"
        req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        img_info = data["images"][0]
        candidates = [
            "https://www.bing.com" + img_info["urlbase"] + "_UHD.jpg",
            "https://www.bing.com" + img_info["url"],
        ]

        for img_url in candidates:
            try:
                req_img = urllib.request.Request(img_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req_img, timeout=15) as resp:
                    bg = Image.open(BytesIO(resp.read())).convert("RGBA")
                bg = ImageOps.fit(bg, (WIDTH, HEIGHT), method=Image.Resampling.LANCZOS)
                return bg.filter(ImageFilter.GaussianBlur(radius=8))
            except Exception as e:
                print(f"Không tải được {img_url}: {e}")
    except Exception as e:
        print(f"Lỗi gọi Bing API: {e}")

    # Nền dự phòng gradient xanh đen
    bg = Image.new("RGBA", (WIDTH, HEIGHT), (15, 23, 42, 255))
    draw = ImageDraw.Draw(bg)
    for y in range(HEIGHT):
        r = int(15 + (25 - 15) * (y / HEIGHT))
        g = int(23 + (35 - 23) * (y / HEIGHT))
        b = int(42 + (68 - 42) * (y / HEIGHT))
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b, 255))
    return bg


def wrap_text(text, font, max_width, draw):
    words = text.split()
    lines, current = [], []
    for word in words:
        test = " ".join(current + [word])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return lines


def truncate_text(text, font, max_width, draw):
    bbox = draw.textbbox((0, 0), text, font=font)
    if bbox[2] - bbox[0] <= max_width:
        return text
    ellipsis = "…"
    for i in range(len(text), 0, -1):
        candidate = text[:i].rstrip() + ellipsis
        tb = draw.textbbox((0, 0), candidate, font=font)
        if tb[2] - tb[0] <= max_width:
            return candidate
    return ellipsis


def main():
    vn_tz = timezone(timedelta(hours=7))
    today = datetime.now(vn_tz).date()

    # Hệ số co giãn theo độ phân giải thực tế
    s = min(WIDTH / 1260, HEIGHT / 2800)
    sc = lambda v: max(1, int(round(v * s)))

    # Gộp lớp phủ tối trước, rồi vẽ bằng mode="RGBA" trên canvas RGB để alpha-blend đúng
    base = fetch_bing_background()
    tint = Image.new("RGBA", (WIDTH, HEIGHT), (10, 15, 28, 165))
    canvas = Image.alpha_composite(base, tint).convert("RGB")
    draw = ImageDraw.Draw(canvas, "RGBA")

    f_bold = "fonts/BeVietnamPro-Bold.ttf"
    f_semi = "fonts/BeVietnamPro-SemiBold.ttf"
    f_reg = "fonts/BeVietnamPro-Regular.ttf"

    font_header = get_font(f_bold, 52 * s)
    font_sub = get_font(f_reg, 34 * s)
    font_exam_name = get_font(f_bold, 38 * s)
    font_exam_meta = get_font(f_reg, 30 * s)
    font_badge = get_font(f_bold, 34 * s)
    font_quote = get_font(f_semi, 36 * s)
    font_author = get_font(f_reg, 32 * s)

    margin_x = sc(80)
    content_w = WIDTH - 2 * margin_x

    # --- PHẦN 1: TIÊU ĐỀ ---
    y = int(HEIGHT * 0.27)
    today_str = f"{VN_WEEKDAYS[today.weekday()]}, {today.strftime('%d/%m/%Y')}"
    draw.text((margin_x, y), "LỊCH THI SẮP TỚI", font=font_header, fill=(248, 250, 252, 255))
    y += sc(72)
    draw.text((margin_x, y), f"Cập nhật: {today_str}", font=font_sub, fill=(148, 163, 184, 255))
    y += sc(70)

    # --- PHẦN 2: DANH SÁCH MÔN THI ---
    upcoming = []
    for ex in EXAMS:
        ex_dt = datetime.strptime(f"{ex['date']} {ex['time']}", "%Y-%m-%d %H:%M")
        ex_date = ex_dt.date()
        days_left = (ex_date - today).days
        if days_left >= 0:
            upcoming.append((days_left, ex_dt, ex))

    upcoming.sort(key=lambda item: item[1])

    if not upcoming:
        box_h = sc(160)
        draw.rounded_rectangle(
            [margin_x, y, WIDTH - margin_x, y + box_h],
            radius=sc(28), fill=(20, 83, 45, 190), outline=(74, 222, 128, 180), width=2
        )
        draw.text(
            (WIDTH / 2, y + box_h / 2),
            "Đã hoàn thành tất cả các môn thi!",
            font=font_exam_name, fill=(240, 253, 244, 255), anchor="mm"
        )
        y += box_h + sc(40)
    else:
        card_h = sc(138)
        card_gap = sc(22)
        for idx, (days_left, ex_dt, ex) in enumerate(upcoming[:7]):
            ex_date = ex_dt.date()
            is_urgent = days_left <= 3
            is_next = (idx == 0)

            card_bg = (30, 41, 59, 205) if not is_next else (30, 58, 138, 200)
            border_color = (251, 146, 60, 220) if is_urgent else ((96, 165, 250, 200) if is_next else (148, 163, 184, 90))

            draw.rounded_rectangle(
                [margin_x, y, WIDTH - margin_x, y + card_h],
                radius=sc(26), fill=card_bg, outline=border_color, width=2
            )

            # Tính kích thước badge trước để giới hạn độ rộng tên môn
            badge_text = "HÔM NAY" if days_left == 0 else ("NGÀY MAI" if days_left == 1 else f"{days_left} ngày")
            badge_bg = (239, 68, 68, 235) if days_left <= 1 else ((245, 158, 11, 235) if is_urgent else (51, 65, 85, 235))

            tb = draw.textbbox((0, 0), badge_text, font=font_badge)
            bw = (tb[2] - tb[0]) + sc(44)
            bh = sc(62)
            bx2 = WIDTH - margin_x - sc(28)
            bx1 = bx2 - bw
            by1 = y + (card_h - bh) // 2

            draw.rounded_rectangle([bx1, by1, bx2, by1 + bh], radius=sc(18), fill=badge_bg)
            draw.text(((bx1 + bx2) / 2, by1 + bh / 2), badge_text, font=font_badge, fill=(255, 255, 255, 255), anchor="mm")

            # Vẽ tên môn (cắt bớt bằng "…" nếu quá dài) & thời gian
            max_name_w = (bx1 - sc(20)) - (margin_x + sc(34))
            safe_name = truncate_text(ex["name"], font_exam_name, max_name_w, draw)
            wd = VN_WEEKDAYS[ex_date.weekday()].replace("Thứ ", "T").replace("Chủ nhật", "CN")
            meta_str = f"{wd} {ex_date.strftime('%d/%m')}  •  {ex_dt.strftime('%H:%M')} ({ex['kip']})"

            draw.text((margin_x + sc(34), y + sc(24)), safe_name, font=font_exam_name, fill=(255, 255, 255, 255))
            draw.text((margin_x + sc(34), y + sc(80)), meta_str, font=font_exam_meta, fill=(203, 213, 225, 255))

            y += card_h + card_gap

    # --- PHẦN 3: CÂU ĐỘNG LỰC MỖI NGÀY ---
    quote_idx = today.toordinal() % len(QUOTES)
    quote_text, author = QUOTES[quote_idx]

    q_lines = wrap_text(f"“{quote_text}”", font_quote, content_w - sc(90), draw)
    line_h = sc(52)
    quote_box_h = sc(40) + len(q_lines) * line_h + sc(68)
    qy = max(y + sc(30), HEIGHT - int(HEIGHT * 0.12) - quote_box_h)

    draw.rounded_rectangle(
        [margin_x, qy, WIDTH - margin_x, qy + quote_box_h],
        radius=sc(28), fill=(15, 23, 42, 215), outline=(148, 163, 184, 90), width=2
    )
    draw.rounded_rectangle(
        [margin_x + sc(28), qy + sc(32), margin_x + sc(38), qy + quote_box_h - sc(32)],
        radius=sc(5), fill=(56, 189, 248, 255)
    )

    ty = qy + sc(32)
    for line in q_lines:
        draw.text((margin_x + sc(62), ty), line, font=font_quote, fill=(241, 245, 249, 255))
        ty += line_h

    author_str = f"— {author}"
    ab = draw.textbbox((0, 0), author_str, font=font_author)
    ax = WIDTH - margin_x - sc(36) - (ab[2] - ab[0])
    draw.text((ax, ty + sc(12)), author_str, font=font_author, fill=(125, 211, 252, 255))

    canvas.save("wallpaper.jpg", "JPEG", quality=92, optimize=True)
    print("Đã tạo xong wallpaper.jpg!")


if __name__ == "__main__":
    main()

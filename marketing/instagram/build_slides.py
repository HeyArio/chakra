#!/usr/bin/env python3
"""Render the Instagram product-intro carousel (9 slides, 1080x1350) to PNG.

Persian / RTL, Vazirmatn embedded from the repo's fonts_b64.json, styled to
match the report the bot produces (dark editorial purple). The accent colour
walks the chakra spine root -> crown across the slides, so the carousel itself
reads bottom-up like the 4-week program does.

    python3 marketing/instagram/build_slides.py

Needs the bundled Chromium (headless) to shoot the PNGs; set CHROME to point at
another binary if needed. HTML is written next to the PNGs so a slide can be
tweaked and re-shot without the script.

Also needs Pillow (`pip install pillow`): headless Chromium shoots the whole
window, and its viewport is shorter than the window by a build-dependent strip,
so the script probes that strip and crops each frame back to an exact 1080x1350.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
OUT = HERE / "slides"
W, H = 1080, 1350          # 4:5 — the tallest frame Instagram shows uncropped
SCALE = 2                  # shoot at 2160x2700 so the type stays crisp

CHROME_CANDIDATES = [
    os.environ.get("CHROME", ""),
    "/opt/pw-browsers/chromium-1194/chrome-linux/chrome",
    "/opt/pw-browsers/chromium/chrome-linux/chrome",
    shutil.which("chromium") or "",
    shutil.which("google-chrome") or "",
]

# root -> crown, same order the report walks
ACCENT = {
    "root": "#E5484D", "sacral": "#F2802B", "solar": "#F5C542", "heart": "#4FB477",
    "throat": "#3DA5D9", "thirdeye": "#6A6AE3", "crown": "#A65FD9", "brand": "#8A6BFF",
}
SPINE = ["root", "sacral", "solar", "heart", "throat", "thirdeye", "crown"]


def fontface() -> str:
    fonts = json.loads((REPO / "fonts_b64.json").read_text())
    ff = lambda name, w: (
        "@font-face{font-family:'Vazir';"
        f"src:url(data:font/ttf;base64,{fonts[name]}) format('truetype');"
        f"font-weight:{w};font-style:normal}}"
    )
    return "".join([
        ff("vazir-regular", 400), ff("vazir-medium", 500),
        ff("vazir-bold", 700), ff("vazir-black", 900),
    ])


CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:@Wpx;height:@Hpx;overflow:hidden}
body{font-family:'Vazir',sans-serif;color:#F4EEFA;background:#0f0b18}
.slide{width:@Wpx;height:@Hpx;position:relative;overflow:hidden;
  padding:84px 80px 72px;display:flex;flex-direction:column;
  background:radial-gradient(120% 78% at 82% 0%, #241b38 0%, #160f24 44%, #0f0a19 100%)}
.glow{position:absolute;border-radius:50%;filter:blur(90px);pointer-events:none}
.glow-a{width:620px;height:620px;top:-190px;right:-150px;opacity:.30}
.glow-b{width:520px;height:520px;bottom:-220px;left:-170px;opacity:.16}
.grain{position:absolute;inset:0;pointer-events:none;opacity:.5;
  background:linear-gradient(180deg,#ffffff00 0%,#ffffff06 55%,#00000033 100%)}

/* header */
.head{display:flex;justify-content:space-between;align-items:center;
  padding-bottom:22px;border-bottom:1px solid #ffffff17;position:relative;z-index:2}
.mark{display:flex;align-items:center;gap:12px}
.mark-dot{width:12px;height:12px;border-radius:50%}
.mark-t{font-size:23px;font-weight:900;letter-spacing:-.3px}
.mark-s{font-size:14px;color:#8f83aa;letter-spacing:3.5px;font-weight:500}
.count{font-size:17px;color:#7c6fa0;font-weight:700;letter-spacing:1px}

/* body scaffolding */
.body{flex:1;display:flex;flex-direction:column;justify-content:center;
  position:relative;z-index:2;padding:34px 0}
.kicker{display:inline-flex;align-items:center;gap:11px;align-self:flex-start;
  font-size:21px;font-weight:700;margin-bottom:30px}
.kicker i{width:26px;height:3px;border-radius:2px;display:block}
h1{font-size:70px;font-weight:900;line-height:1.32;letter-spacing:-1.2px}
h1.sm{font-size:58px}
h1 em{font-style:normal;-webkit-background-clip:text;background-clip:text;color:transparent}
.lede{font-size:32px;line-height:1.85;color:#bfb3d8;margin-top:34px;font-weight:400}
.lede b{color:#F4EEFA;font-weight:700}

/* bulleted problem/feature lists */
ul{list-style:none;margin-top:44px;display:flex;flex-direction:column;gap:24px}
li{display:flex;gap:20px;align-items:flex-start;font-size:31px;line-height:1.6;color:#d3c9e6}
li .b{flex:0 0 auto;width:13px;height:13px;border-radius:50%;margin-top:15px}
li b{color:#fff;font-weight:700}

/* numbered steps */
.steps{display:flex;flex-direction:column;gap:30px;margin-top:46px}
.step{display:flex;gap:26px;align-items:flex-start}
.step-n{flex:0 0 auto;width:66px;height:66px;border-radius:20px;display:flex;
  align-items:center;justify-content:center;font-size:26px;font-weight:900;
  background:#ffffff0d;border:1px solid #ffffff1c}
.step-t{font-size:33px;font-weight:700;margin-bottom:9px}
.step-d{font-size:26px;line-height:1.7;color:#b6aacf}
.step-d b{color:#efe8fb;font-weight:700}

/* feature grid */
.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:44px}
.cell{background:#ffffff09;border:1px solid #ffffff16;border-radius:22px;
  padding:28px 26px;font-size:27px;line-height:1.55;color:#ded5ee}
.cell span{display:block;font-size:20px;color:#8f83aa;margin-bottom:9px;font-weight:700}

/* stat row */
.stats{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:16px}
.stat{background:#ffffff09;border:1px solid #ffffff16;border-radius:24px;padding:32px 30px}
.stat-n{font-size:74px;font-weight:900;line-height:1;letter-spacing:-2px}
.stat-k{font-size:24px;color:#a99dc4;margin-top:14px;line-height:1.5}

/* pill row (the 6-part weekly prescription) */
.pills{display:flex;flex-wrap:wrap;gap:14px;margin-top:40px}
.pill{font-size:25px;padding:14px 26px;border-radius:40px;background:#ffffff0d;
  border:1px solid #ffffff1f;color:#cfc4e6}

.note{margin-top:auto;font-size:25px;line-height:1.7;color:#9a8fb0;
  border-inline-start:3px solid;padding-inline-start:22px}
/* with a bottom note the free space would all pile above it, shoving the main
   block against the header — split it so the block stays centred instead */
.body:has(.note) > :first-child{margin-top:auto}
.cta{margin-top:44px;display:inline-flex;align-self:flex-start;align-items:center;gap:16px;
  font-size:31px;font-weight:900;color:#0f0a19;padding:24px 44px;border-radius:60px}

/* footer: the energy spine */
.foot{display:flex;justify-content:space-between;align-items:center;
  padding-top:26px;border-top:1px solid #ffffff14;position:relative;z-index:2}
.spine{display:flex;gap:8px}
.spine i{display:block;width:36px;height:6px;border-radius:3px;opacity:.22}
.foot-t{font-size:19px;color:#7c6fa0;letter-spacing:.3px}
.swipe{font-size:20px;color:#a99dc4;font-weight:700}
""".replace("@W", str(W)).replace("@H", str(H))


def spine_html(active: str) -> str:
    out = []
    for k in SPINE:
        on = k == active
        style = f"background:{ACCENT[k]}"
        if on:
            style += f";opacity:1;box-shadow:0 0 14px {ACCENT[k]}"
        out.append(f'<i style="{style}"></i>')
    return f'<div class="spine">{"".join(out)}</div>'


def slide_html(idx: int, total: int, accent_key: str, body: str, foot: str) -> str:
    a = ACCENT[accent_key]
    return f"""<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="utf-8">
<style>{fontface()}{CSS}
.kicker{{color:{a}}} .kicker i{{background:{a}}}
li .b{{background:{a}}} .step-n{{color:{a}}} .note{{border-color:{a}}}
.stat-n{{color:{a}}} .cta{{background:{a}}} .mark-dot{{background:{a};box-shadow:0 0 16px {a}}}
h1 em{{background-image:linear-gradient(96deg,#ffffff,{a} 62%,{a})}}
.glow-a{{background:{a}}} .glow-b{{background:#6a4bd2}}
</style></head><body><div class="slide">
  <div class="glow glow-a"></div><div class="glow glow-b"></div><div class="grain"></div>
  <div class="head">
    <div class="mark"><span class="mark-dot"></span>
      <span class="mark-t">نظربان</span><span class="mark-s">NAZARBAN</span></div>
    <div class="count">{idx:02d} / {total:02d}</div>
  </div>
  <div class="body">{body}</div>
  <div class="foot">{spine_html(accent_key if accent_key != 'brand' else 'crown')}
    <div class="{'swipe' if idx < total else 'foot-t'}">{foot}</div></div>
</div></body></html>"""


# ---------------------------------------------------------------- the content
def kicker(t: str) -> str:
    return f'<div class="kicker"><i></i>{t}</div>'


SLIDES = [
    # 1 — cover / hook
    ("brand", "بکشید ←", kicker("معرفی محصول") + """
      <h1>۳۰ نفر آزمون داده‌اند.<br>گزارشِ هرکدام را
        <em>چند ساعته</em> می‌سازی؟</h1>
      <div class="lede">ما آن چند ساعت را به <b>دو دقیقه</b> رساندیم —
        بدون اینکه چیزی از کیفیت گزارش کم شود.</div>"""),

    # 2 — the problem
    ("root", "مشکل کجاست", kicker("مشکل") + """
      <h1 class="sm">آزمون که تمام می‌شود،<br>کار تازه شروع می‌شود</h1>
      <ul>
        <li><span class="b"></span><div>یک اکسل خام دستت می‌ماند با
          <b>۷۰ ستون جوابِ متنی</b></div></li>
        <li><span class="b"></span><div>امتیاز هر بخش را <b>دستی</b> حساب می‌کنی و
          در قالب می‌چینی</div></li>
        <li><span class="b"></span><div>برای هر نفر یک فایل می‌سازی، نامش را تایپ می‌کنی،
          جدا می‌فرستی</div></li>
        <li><span class="b"></span><div>یک خطای کوچک در فرمول =
          <b>یک گزارش غلط</b> در دست مراجع</div></li>
      </ul>"""),

    # 3 — the hidden cost
    ("sacral", "هزینه‌ای که دیده نمی‌شود", kicker("هزینهٔ پنهان") + """
      <h1 class="sm">سقف رشدت،<br>تعداد ساعت‌های آزادت است</h1>
      <ul>
        <li><span class="b"></span><div>گزارش که دیر برسد، مراجع دقیقاً همان لحظه‌ای که
          <b>بیشترین انگیزه</b> را داشت از دست می‌رود</div></li>
        <li><span class="b"></span><div>کمپین ۱۰۰ نفره را رد می‌کنی،
          چون از عهدهٔ <b>تحویلش</b> برنمی‌آیی</div></li>
        <li><span class="b"></span><div>وقتی که باید صرف <b>کوچینگ</b> شود،
          صرف اکسل و کپی‌پیست می‌شود</div></li>
      </ul>"""),

    # 4 — the solution in one line
    ("heart", "راه‌حل", kicker("راه‌حل") + """
      <h1>فایل را می‌فرستی.<br><em>گزارش‌ها برمی‌گردند.</em></h1>
      <div class="lede">خروجی آزمونت را در تلگرام برای ربات رها می‌کنی؛
        برای <b>هر نفر یک PDF شخصی‌سازی‌شده</b> به نام خودش برمی‌گردد.</div>
      <div class="note">نه سؤالی می‌پرسد، نه نامی تایپ می‌کنی، نه فایلی دستی می‌سازی.</div>"""),

    # 5 — how it works
    ("throat", "چطور کار می‌کند", kicker("در ۳ قدم") + """
      <h1 class="sm">کل فرآیند، سه حرکت</h1>
      <div class="steps">
        <div class="step"><div class="step-n">۰۱</div><div>
          <div class="step-t">می‌فرستی</div>
          <div class="step-d">خروجی «همهٔ پاسخ‌ها» را در تلگرام رها می‌کنی.
            یک نفر یا ۳۰ نفر، فرقی ندارد.</div></div></div>
        <div class="step"><div class="step-n">۰۲</div><div>
          <div class="step-t">امتیاز می‌خورد</div>
          <div class="step-d">۷۰ جواب با <b>مدل امتیاز خودت</b> خوانده و وزن‌دهی می‌شود —
            همان اکسلی که خودت نوشته‌ای.</div></div></div>
        <div class="step"><div class="step-n">۰۳</div><div>
          <div class="step-t">تحویل می‌گیری</div>
          <div class="step-d">یک PDF جدا برای هر نفر، به نام همان شخص،
            پشت‌سرهم در همان چت.</div></div></div>
      </div>
      <div class="note">نام هر نفر از داخل خودِ فایل خوانده می‌شود.</div>"""),

    # 6 — inside the report
    ("thirdeye", "داخل گزارش", kicker("محصول نهایی") + """
      <h1 class="sm">۶ صفحه‌ای که مراجع<br>نگهش می‌دارد</h1>
      <div class="grid">
        <div class="cell"><span>تحلیل</span>۷ چاکرا روی «ستون انرژی»</div>
        <div class="cell"><span>محورها</span>ثروت · عاطفی · سلامتی · دریافت</div>
        <div class="cell"><span>تصویر کلی</span>نمرهٔ کل، تعادل، سرنمون</div>
        <div class="cell"><span>زبان ساده</span>تفسیر هر بخش، قابل فهم</div>
        <div class="cell"><span>اجرا</span>۴ صفحه برنامهٔ هفتگی</div>
        <div class="cell"><span>ظاهر</span>برند خودت، فارسی، راست‌چین</div>
      </div>"""),

    # 7 — the 4-week program
    ("crown", "چیزی که تفاوت می‌سازد", kicker("تفاوت اصلی") + """
      <h1 class="sm">گزارش فقط نمره نمی‌دهد،<br>تمرین هفتهٔ بعد را می‌دهد</h1>
      <div class="lede">برنامهٔ <b>۴ هفته‌ای</b>، از پایین ستون انرژی به بالا؛
        ضعیف‌ترین بخش، هفتهٔ اول.</div>
      <div class="pills">
        <span class="pill">خواب</span><span class="pill">آب و تأیید</span>
        <span class="pill">تمرین ذهن‌آگاه</span><span class="pill">فرکانس</span>
        <span class="pill">بخور</span><span class="pill">تغذیه</span>
      </div>
      <div class="note">کدام نسخه برای چه کسی؟ خودکار، بر اساس نمرهٔ همان فرد انتخاب می‌شود.</div>"""),

    # 8 — the numbers
    ("solar", "اعداد", kicker("اعداد") + """
      <h1 class="sm">مقیاسی که به‌دست می‌آوری</h1>
      <div class="stats">
        <div class="stat"><div class="stat-n">۳۰</div>
          <div class="stat-k">نفر در یک فایل، در یک ارسال</div></div>
        <div class="stat"><div class="stat-n">۲</div>
          <div class="stat-k">دقیقه، تا تحویل کاملِ همان ۳۰ گزارش</div></div>
        <div class="stat"><div class="stat-n">۱</div>
          <div class="stat-k">PDF جدا برای هر نفر، آمادهٔ فوروارد</div></div>
        <div class="stat"><div class="stat-n">۰</div>
          <div class="stat-k">قدم دستی بین ارسال و تحویل</div></div>
      </div>
      <div class="note">مدل امتیاز یک فایل اکسل است — مال خودت.
        پس این ربات مخصوص چاکرا نیست؛ هر آزمون امتیازدهی‌شده‌ای را می‌شود پشتش گذاشت.</div>"""),

    # 9 — CTA
    ("brand", "nazarbanai.com", kicker("قدم بعدی") + """
      <h1>آزمونت را داری؟<br><em>گزارشش را ما می‌سازیم.</em></h1>
      <div class="lede">مدل امتیاز و متن‌هایت را می‌دهی،
        <b>ربات و گزارش برندشدهٔ خودت</b> را تحویل می‌گیری.</div>
      <div class="cta">دایرکت: «گزارش»</div>"""),
]


def chrome() -> str:
    for c in CHROME_CANDIDATES:
        if c and Path(c).exists():
            return c
    sys.exit("no chromium found — set CHROME=/path/to/chrome")


def shoot(binary: str, url: str, out: Path, win_h: int) -> None:
    subprocess.run([
        binary, "--headless=new", "--no-sandbox", "--disable-gpu",
        "--hide-scrollbars", "--virtual-time-budget=1500",
        f"--force-device-scale-factor={SCALE}",
        f"--window-size={W},{win_h}", f"--screenshot={out}", url,
    ], check=True, capture_output=True)


def viewport_gap(binary: str, tmp: Path) -> int:
    """How much shorter the viewport is than the window in this Chromium."""
    probe = tmp / "_viewport_probe.html"
    probe.write_text("<!DOCTYPE html><html><body><script>"
                     "document.title='vp'+window.innerHeight+'vp'</script></body></html>")
    dom = subprocess.run([binary, "--headless=new", "--no-sandbox", "--disable-gpu",
                          f"--window-size={W},{H}", "--virtual-time-budget=500",
                          "--dump-dom", f"file://{probe}"],
                         capture_output=True, text=True).stdout
    probe.unlink(missing_ok=True)
    import re
    m = re.search(r"vp(\d+)vp", dom)
    return H - int(m.group(1)) if m else 0


def main() -> None:
    from PIL import Image  # only the build needs it

    OUT.mkdir(parents=True, exist_ok=True)
    binary, total = chrome(), len(SLIDES)
    gap = viewport_gap(binary, HERE)
    for i, (accent, foot, body) in enumerate(SLIDES, 1):
        html = HERE / f"slide-{i:02d}.html"
        png = OUT / f"slide-{i:02d}.png"
        html.write_text(slide_html(i, total, accent, body, foot), encoding="utf-8")
        shoot(binary, f"file://{html}", png, H + gap)
        with Image.open(png) as im:
            im = im.crop((0, 0, W * SCALE, H * SCALE))   # drop the window strip
            # shot at 2x and resampled down: sharper type than rendering at 1x,
            # and 1080 wide is what Instagram serves anyway
            im.resize((W, H), Image.LANCZOS).convert("RGB").save(png, optimize=True)
        print(f"  {png.relative_to(REPO)}")
    print(f"{total} slides → {OUT.relative_to(REPO)}  ({W}x{H})")


if __name__ == "__main__":
    main()

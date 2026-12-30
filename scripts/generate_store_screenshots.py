import json
import os
import html
import shutil
import tempfile
import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE_DIR = Path(r"h:\Antigravtiy\视频文案提取\md-viewer\releases\v1.1.0\store-assets-15lang")
LISTINGS_PATH = BASE_DIR / "store-listings.json"
SHOTS_DIR = BASE_DIR / "screenshots"

FONT_STACK = (
    '"Segoe UI Variable Display", "Segoe UI", "Microsoft YaHei UI", "Yu Gothic UI", '
    '"Malgun Gothic", "Nirmala UI", "Tahoma", sans-serif'
)


def build_slide_html(lang_item: dict, slide_idx: int) -> str:
    code = lang_item["code"]
    direction = lang_item["dir"]
    slide = lang_item["slides"][slide_idx]
    eyebrow = html.escape(slide["eyebrow"])
    title = html.escape(slide["title"])
    sub = html.escape(slide["sub"])

    is_dark = slide_idx == 1
    bg = "#121211" if is_dark else "#f5f4ef"
    surface = "#1b1b19" if is_dark else "#ffffff"
    surface_2 = "#232320" if is_dark else "#f7f6f2"
    ink = "#f2f1ec" if is_dark else "#181816"
    ink_sub = "#a6a59e" if is_dark else "#5a5953"
    border = "#2d2d29" if is_dark else "#e3e1d9"
    badge_bg = "#252521" if is_dark else "#eae8e0"
    accent_bg = "#f2f1ec" if is_dark else "#181816"
    accent_ink = "#121211" if is_dark else "#fafaf8"

    if slide_idx == 0:
        # Scene 1: Light paper minimalist Markdown window
        mockup = f"""
        <div class="win">
          <div class="win-bar">
            <div class="win-left">
              <span class="app-dot">M</span>
              <span class="win-name">README.md</span>
              <span class="win-meta">420 · 2 min</span>
            </div>
            <div class="win-pills">
              <span class="pill">Open</span>
              <span class="pill">Outline</span>
              <span class="pill">Export</span>
              <span class="pill">⚙</span>
            </div>
          </div>
          <div class="win-body">
            <div class="doc-h1">Minimal MD Viewer</div>
            <div class="doc-p">Clean, paper-like typography designed for quiet, distraction-free reading on Windows.</div>
            <div class="doc-quote">Less is more. Good tools stay out of the way until you need them.</div>
            <div class="doc-h2">Core Features</div>
            <div class="doc-checks">
              <div><span class="chk">✓</span> Markdown (.md), PDF &amp; Image formats</div>
              <div><span class="chk">✓</span> 15 languages with automatic system detection</div>
              <div><span class="chk">✓</span> Export to A4 PDF, 2x PNG/JPG &amp; Print</div>
            </div>
            <div class="doc-code"><code>const viewer = open("notes.md", &#123; offline: true &#125;);</code></div>
          </div>
        </div>
        """
    elif slide_idx == 1:
        # Scene 2: Dark mode + Export popover card
        mockup = f"""
        <div class="win dark-win">
          <div class="win-bar">
            <div class="win-left">
              <span class="app-dot">M</span>
              <span class="win-name">Architecture.md</span>
              <span class="win-meta">1,280 · 5 min</span>
            </div>
            <div class="win-pills">
              <span class="pill">Open</span>
              <span class="pill pill-active">Export ▾</span>
              <span class="pill">☀</span>
              <span class="pill">⚙</span>
            </div>
          </div>
          <div class="export-pop">
            <div class="pop-item pop-hi"><span>PDF</span><strong>A4 Print Layout</strong></div>
            <div class="pop-item"><span>PNG / JPG</span><strong>2x High-DPI</strong></div>
            <div class="pop-sep"></div>
            <div class="pop-item"><span>Print</span><strong>Ctrl + P</strong></div>
          </div>
          <div class="win-body">
            <div class="doc-h1">Design Specification</div>
            <div class="doc-p">Automatic Light &amp; Dark themes follow your Windows color scheme with crisp contrast and zero glare.</div>
            <div class="doc-table">
              <div class="tr th"><span>Format</span><span>Output</span><span>Mode</span></div>
              <div class="tr"><span>Markdown</span><span>A4 PDF / PNG</span><span>Offline</span></div>
              <div class="tr"><span>PDF</span><span>Native Print</span><span>Offline</span></div>
              <div class="tr"><span>Images</span><span>Zoom &amp; Rotate</span><span>Offline</span></div>
            </div>
          </div>
        </div>
        """
    else:
        # Scene 3: Multi-format 3-card showcase (Markdown + PDF + Image)
        mockup = f"""
        <div class="cards-grid">
          <div class="mini-card">
            <div class="card-tag">MARKDOWN</div>
            <div class="card-title">.md / .markdown</div>
            <div class="card-lines">
              <div class="line w90"></div>
              <div class="line w75"></div>
              <div class="line w85"></div>
              <div class="line-box"></div>
            </div>
          </div>
          <div class="mini-card card-featured">
            <div class="card-tag">PDF</div>
            <div class="card-title">.pdf</div>
            <div class="pdf-sheet">
              <div class="pdf-bar"></div>
              <div class="line w85"></div>
              <div class="line w70"></div>
              <div class="line w90"></div>
              <div class="line w60"></div>
            </div>
          </div>
          <div class="mini-card">
            <div class="card-tag">IMAGE</div>
            <div class="card-title">PNG · JPG · WebP · SVG</div>
            <div class="img-box">
              <div class="img-sun"></div>
              <div class="img-mtn"></div>
            </div>
            <div class="zoom-pill">− &nbsp; 100% &nbsp; + &nbsp; ↻</div>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="{code}" dir="{direction}">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1920px;
    height: 1080px;
    overflow: hidden;
    background: {bg};
    color: {ink};
    font-family: {FONT_STACK};
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    width: 1920px;
    height: 1080px;
    padding: 88px 112px;
    display: grid;
    grid-template-columns: 740px 1fr;
    gap: 72px;
    align-items: center;
  }}
  .copy {{
    display: flex;
    flex-direction: column;
    gap: 26px;
  }}
  .brand-row {{
    display: inline-flex;
    align-items: center;
    gap: 14px;
  }}
  .brand-icon {{
    width: 48px;
    height: 48px;
    border-radius: 12px;
    background: {accent_bg};
    color: {accent_ink};
    display: grid;
    place-items: center;
    font-weight: 700;
    font-size: 24px;
    letter-spacing: -0.02em;
  }}
  .brand-name {{
    font-size: 24px;
    font-weight: 600;
    color: {ink};
    letter-spacing: -0.01em;
  }}
  .eyebrow {{
    display: inline-block;
    width: fit-content;
    padding: 8px 16px;
    border-radius: 999px;
    background: {badge_bg};
    color: {ink_sub};
    font-size: 18px;
    font-weight: 600;
    letter-spacing: 0.04em;
  }}
  h1 {{
    font-size: 62px;
    line-height: 1.16;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: {ink};
  }}
  .sub {{
    font-size: 26px;
    line-height: 1.55;
    color: {ink_sub};
  }}
  .visual {{
    direction: ltr;
    display: flex;
    align-items: center;
    justify-content: center;
    height: 100%;
  }}
  .win {{
    position: relative;
    width: 100%;
    height: 760px;
    background: {surface};
    border: 1.5px solid {border};
    border-radius: 20px;
    box-shadow: 0 36px 90px rgba(0, 0, 0, {"0.45" if is_dark else "0.10"});
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}
  .win-bar {{
    height: 62px;
    padding: 0 26px;
    border-bottom: 1px solid {border};
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: {surface_2};
  }}
  .win-left {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .app-dot {{
    width: 28px;
    height: 28px;
    border-radius: 7px;
    background: {accent_bg};
    color: {accent_ink};
    font-weight: 700;
    font-size: 15px;
    display: grid;
    place-items: center;
  }}
  .win-name {{ font-size: 17px; font-weight: 600; }}
  .win-meta {{ font-size: 14px; color: {ink_sub}; }}
  .win-pills {{ display: flex; gap: 10px; }}
  .pill {{
    font-size: 14px;
    padding: 6px 13px;
    border-radius: 8px;
    color: {ink_sub};
    background: transparent;
    border: 1px solid {border};
  }}
  .pill-active {{
    background: {accent_bg};
    color: {accent_ink};
    border-color: {accent_bg};
    font-weight: 600;
  }}
  .win-body {{
    padding: 52px 64px;
    display: flex;
    flex-direction: column;
    gap: 22px;
  }}
  .doc-h1 {{
    font-size: 38px;
    font-weight: 700;
    padding-bottom: 14px;
    border-bottom: 1px solid {border};
  }}
  .doc-h2 {{
    font-size: 24px;
    font-weight: 600;
    margin-top: 6px;
  }}
  .doc-p {{
    font-size: 20px;
    line-height: 1.65;
    color: {ink_sub};
  }}
  .doc-quote {{
    border-left: 4px solid {border};
    padding: 6px 0 6px 20px;
    font-size: 19px;
    color: {ink_sub};
    font-style: italic;
  }}
  .doc-checks {{
    display: flex;
    flex-direction: column;
    gap: 12px;
    font-size: 19px;
  }}
  .chk {{
    display: inline-grid;
    place-items: center;
    width: 24px;
    height: 24px;
    border-radius: 6px;
    background: {accent_bg};
    color: {accent_ink};
    font-size: 14px;
    margin-right: 10px;
  }}
  .doc-code {{
    background: {surface_2};
    border: 1px solid {border};
    border-radius: 12px;
    padding: 20px 24px;
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 18px;
    color: {ink};
    margin-top: 8px;
  }}
  .export-pop {{
    position: absolute;
    top: 74px;
    right: 28px;
    width: 290px;
    background: {surface_2};
    border: 1.5px solid {border};
    border-radius: 14px;
    padding: 10px;
    box-shadow: 0 24px 50px rgba(0,0,0,0.45);
    display: flex;
    flex-direction: column;
    gap: 6px;
    z-index: 5;
  }}
  .pop-item {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 14px;
    border-radius: 9px;
    font-size: 16px;
    color: {ink_sub};
  }}
  .pop-item strong {{ color: {ink}; font-weight: 600; }}
  .pop-hi {{ background: rgba(255,255,255,0.07); }}
  .pop-sep {{ height: 1px; background: {border}; margin: 4px 8px; }}
  .doc-table {{
    display: flex;
    flex-direction: column;
    border: 1px solid {border};
    border-radius: 12px;
    overflow: hidden;
    margin-top: 16px;
  }}
  .tr {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    padding: 16px 22px;
    font-size: 18px;
    border-top: 1px solid {border};
    color: {ink_sub};
  }}
  .tr.th {{
    border-top: 0;
    background: {surface_2};
    font-weight: 600;
    color: {ink};
  }}
  .cards-grid {{
    width: 100%;
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 24px;
    align-items: stretch;
  }}
  .mini-card {{
    background: {surface};
    border: 1.5px solid {border};
    border-radius: 20px;
    padding: 28px 24px;
    height: 520px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    box-shadow: 0 22px 54px rgba(0, 0, 0, 0.07);
  }}
  .card-featured {{
    transform: translateY(-22px);
    border-color: #181816;
  }}
  .card-tag {{
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: {ink_sub};
  }}
  .card-title {{
    font-size: 20px;
    font-weight: 700;
    color: {ink};
  }}
  .card-lines, .pdf-sheet {{
    flex: 1;
    background: {surface_2};
    border: 1px solid {border};
    border-radius: 12px;
    padding: 22px 18px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }}
  .pdf-bar {{
    height: 12px;
    width: 55%;
    border-radius: 6px;
    background: {ink};
    margin-bottom: 6px;
  }}
  .line {{
    height: 10px;
    border-radius: 6px;
    background: {border};
  }}
  .w90 {{ width: 90%; }}
  .w85 {{ width: 85%; }}
  .w75 {{ width: 75%; }}
  .w70 {{ width: 70%; }}
  .w60 {{ width: 60%; }}
  .line-box {{
    margin-top: auto;
    height: 90px;
    border-radius: 10px;
    background: {surface};
    border: 1px solid {border};
  }}
  .img-box {{
    flex: 1;
    border-radius: 12px;
    background: linear-gradient(180deg, #e9e7df 0%, #dcd9ce 100%);
    position: relative;
    overflow: hidden;
  }}
  .img-sun {{
    position: absolute;
    top: 34px;
    right: 36px;
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: #fafaf8;
  }}
  .img-mtn {{
    position: absolute;
    bottom: -24px;
    left: -20px;
    width: 140%;
    height: 140px;
    background: #2c2c28;
    border-radius: 55% 45% 0 0;
  }}
  .zoom-pill {{
    align-self: center;
    padding: 8px 18px;
    border-radius: 999px;
    border: 1px solid {border};
    background: {surface_2};
    font-size: 14px;
    color: {ink_sub};
    font-weight: 600;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="copy">
      <div class="brand-row">
        <div class="brand-icon">M</div>
        <div class="brand-name">Minimal MD Viewer</div>
      </div>
      <div class="eyebrow">{eyebrow}</div>
      <h1>{title}</h1>
      <p class="sub">{sub}</p>
    </div>
    <div class="visual">
      {mockup}
    </div>
  </div>
</body>
</html>
"""


def render_language(lang_item: dict) -> tuple[str, int]:
    code = lang_item["code"]
    lang_dir = SHOTS_DIR / code
    lang_dir.mkdir(parents=True, exist_ok=True)
    names = ["01-hero.png", "02-export-dark.png", "03-multiformat.png"]
    tmp_dir = Path(tempfile.mkdtemp(prefix=f"mdv-{code}-"))
    profile_dir = tmp_dir / "profile"
    try:
        for idx, fname in enumerate(names):
            html_file = tmp_dir / f"slide_{idx}.html"
            html_file.write_text(build_slide_html(lang_item, idx), encoding="utf-8")
            out_png = lang_dir / fname
            subprocess.run(
                [
                    CHROME,
                    "--headless=new",
                    "--disable-gpu",
                    "--hide-scrollbars",
                    f"--user-data-dir={profile_dir}",
                    "--window-size=1920,1080",
                    "--force-device-scale-factor=1",
                    f"--screenshot={out_png}",
                    html_file.as_uri(),
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
        return code, len(names)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main():
    listings = json.loads(LISTINGS_PATH.read_text(encoding="utf-8"))
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    total = 0
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(render_language, item) for item in listings]
        for fut in as_completed(futures):
            code, count = fut.result()
            total += count
            print(f"Rendered {code}: {count} PNGs")
    print(f"Done! Total screenshots: {total} in {SHOTS_DIR}")


if __name__ == "__main__":
    main()

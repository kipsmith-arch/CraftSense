"""CraftSense design overview figure for group meeting."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

W, H = 1920, 1080
OUT = Path(__file__).with_name("craftsense-design-overview.png")

# Palette — research-slide ink, not purple/cream defaults
BG = (246, 244, 239)
INK = (28, 35, 43)
MUTED = (90, 98, 108)
LINE = (190, 184, 172)
CARD = (255, 255, 255)
ACCENT = (46, 110, 110)      # deep teal
ACCENT_SOFT = (214, 232, 230)
WARM = (166, 92, 60)         # craft accent
WARM_SOFT = (244, 228, 216)
STEP = (70, 84, 98)

FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_BD = r"C:\Windows\Fonts\msyhbd.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT_BD if bold else FONT, size)


def round_rect(draw, box, r, fill, outline=None, width=2):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def center_text(draw, xy, text, f, fill=INK):
    x, y = xy
    bbox = draw.textbbox((0, 0), text, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((x - tw / 2, y - th / 2), text, font=f, fill=fill)


def arrow(draw, x1, y1, x2, y2, color=MUTED, width=3):
    draw.line((x1, y1, x2, y2), fill=color, width=width)
    if abs(x2 - x1) >= abs(y2 - y1):
        direction = 1 if x2 > x1 else -1
        draw.polygon(
            [
                (x2, y2),
                (x2 - 12 * direction, y2 - 7),
                (x2 - 12 * direction, y2 + 7),
            ],
            fill=color,
        )
    else:
        direction = 1 if y2 > y1 else -1
        draw.polygon(
            [
                (x2, y2),
                (x2 - 7, y2 - 12 * direction),
                (x2 + 7, y2 - 12 * direction),
            ],
            fill=color,
        )


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # Header
    d.text((80, 48), "CraftSense", font=font(54, True), fill=INK)
    d.text((420, 68), "设计总览", font=font(36, True), fill=MUTED)
    d.text(
        (80, 112),
        "构建：材料 → 决策点图（含观测指标/阈值）→ 技能",
        font=font(22),
        fill=MUTED,
    )
    d.text(
        (80, 142),
        "拟合：有数据时只校准观测指标与阈值，不动分支与跳转",
        font=font(22),
        fill=MUTED,
    )
    d.line((80, 178, W - 80, 178), fill=LINE, width=2)

    # ===== Pipeline row（构建）=====
    y0 = 210
    boxes = [
        ("① 材料/意图", "博客·教程·论文", STEP),
        ("② 分岔识别", "普通步骤 ≠ 决策点", ACCENT),
        ("③ 决策点图", "六字段含指标阈值", ACCENT),
        ("④ 写成技能", "SKILL.md + 参考", WARM),
        ("⑤ 试跑迭代", "对照改到能用", WARM),
    ]
    bw, bh, gap = 300, 118, 36
    total = len(boxes) * bw + (len(boxes) - 1) * gap
    x = (W - total) // 2
    for i, (title, sub, color) in enumerate(boxes):
        round_rect(d, (x, y0, x + bw, y0 + bh), 16, CARD, color, 3)
        center_text(d, (x + bw / 2, y0 + 42), title, font(26, True), color)
        center_text(d, (x + bw / 2, y0 + 82), sub, font(18), MUTED)
        if i < len(boxes) - 1:
            arrow(d, x + bw + 4, y0 + bh / 2, x + bw + gap - 4, y0 + bh / 2, MUTED, 3)
        x += bw + gap

    # ===== Middle: decision graph anatomy + runtime =====
    lx, ly, lw, lh = 80, 370, 860, 390
    round_rect(d, (lx, ly, lx + lw, ly + lh), 20, CARD, LINE, 2)
    d.rectangle((lx, ly, lx + 12, ly + lh), fill=ACCENT)
    d.text((lx + 40, ly + 20), "核心：决策点图（构建强制六字段）", font=font(26, True), fill=INK)
    d.text(
        (lx + 40, ly + 58),
        "决策点 = 材料已齐，但仍有多种合理做法，必须判断",
        font=font(18),
        fill=MUTED,
    )

    cells = [
        ("看什么", "材料 / 证据"),
        ("按什么判", "权衡标准"),
        ("观测指标", "可拟合"),
        ("阈值", "可拟合"),
        ("可选做法", "允许分支"),
        ("下一跳", "去哪 / 结束"),
    ]
    cw, ch = 120, 150
    cx0 = lx + 36
    cy0 = ly + 110
    cg = 14
    for i, (t, s) in enumerate(cells):
        cx = cx0 + i * (cw + cg)
        fill = WARM_SOFT if t in ("观测指标", "阈值") else ACCENT_SOFT
        outline = WARM if t in ("观测指标", "阈值") else ACCENT
        round_rect(d, (cx, cy0, cx + cw, cy0 + ch), 12, fill, outline, 2)
        center_text(d, (cx + cw / 2, cy0 + 52), t, font(20, True), outline)
        center_text(d, (cx + cw / 2, cy0 + 100), s, font(16), MUTED)

    d.text(
        (lx + 40, ly + lh - 48),
        "产物：references/decision-graph.md  →  写技能时的参考，不是给用户看的报告",
        font=font(17),
        fill=MUTED,
    )

    # Right card: runtime
    rx, ry, rw, rh = 980, 370, 860, 390
    round_rect(d, (rx, ry, rx + rw, ry + rh), 20, CARD, LINE, 2)
    d.rectangle((rx, ry, rx + 12, ry + rh), fill=WARM)
    d.text((rx + 40, ry + 20), "运行时：判断外置", font=font(26, True), fill=INK)
    d.text(
        (rx + 40, ry + 58),
        "到决策点时，把判断交给 subagent（若环境支持）",
        font=font(18),
        fill=MUTED,
    )

    rboxes = [
        (rx + 48, ry + 130, "主循环", "执行普通步骤"),
        (rx + 300, ry + 130, "决策点", "看材料 · 做选择"),
        (rx + 552, ry + 130, "subagent", "给出选择 + 理由"),
    ]
    for bx, by, t, s in rboxes:
        fill = WARM_SOFT if t == "决策点" else CARD
        outline = WARM if t != "主循环" else STEP
        round_rect(d, (bx, by, bx + 210, by + 110), 14, fill, outline, 3)
        center_text(d, (bx + 105, by + 40), t, font(24, True), outline)
        center_text(d, (bx + 105, by + 78), s, font(17), MUTED)

    arrow(d, rx + 48 + 210 + 4, ry + 185, rx + 300 - 4, ry + 185, MUTED, 3)
    arrow(d, rx + 300 + 210 + 4, ry + 185, rx + 552 - 4, ry + 185, MUTED, 3)

    d.text(
        (rx + 40, ry + rh - 88),
        "主循环只保留判断结论；材料与推敲留在 subagent 侧",
        font=font(17),
        fill=MUTED,
    )
    d.text(
        (rx + 40, ry + rh - 56),
        "不能开 subagent 时：判断就在主循环内完成",
        font=font(17),
        fill=MUTED,
    )

    # ===== Bottom contrast =====
    by = 800
    round_rect(d, (80, by, W - 80, by + 200), 20, CARD, LINE, 2)
    d.text((110, by + 28), "与 skill-creator 的差异", font=font(26, True), fill=INK)

    round_rect(d, (110, by + 80, 900, by + 170), 12, (240, 240, 238), LINE, 1)
    d.text((130, by + 100), "skill-creator", font=font(22, True), fill=STEP)
    d.text(
        (130, by + 136),
        "意图  →  直接写成可执行步骤 / 模板   （说明书）",
        font=font(20),
        fill=MUTED,
    )

    round_rect(d, (940, by + 80, W - 110, by + 170), 12, ACCENT_SOFT, ACCENT, 2)
    d.text((960, by + 100), "CraftSense", font=font(22, True), fill=ACCENT)
    d.text(
        (960, by + 136),
        "构建 → 决策点图 → 技能；有数据再拟合指标/阈值   （手感）",
        font=font(18),
        fill=ACCENT,
    )

    img.save(OUT, "PNG")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()

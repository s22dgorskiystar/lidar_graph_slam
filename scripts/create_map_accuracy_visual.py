import argparse
from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont


def wrap(text: str, width: int = 36) -> str:
    return "\n".join(
        textwrap.wrap(text, width=width, break_long_words=False, replace_whitespace=False)
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--src",
        default=r"D:\lidar\results\maps\wsl_loc30hz_run3_accuracy_20260518_183138.png",
    )
    parser.add_argument(
        "--out",
        default=r"D:\lidar\doc_assets\map_accuracy_visual_example.png",
    )
    parser.add_argument("--label", default="Прогон 3, LiDAR 30 Гц")
    parser.add_argument("--completeness", default="95,46 %")
    parser.add_argument("--precision", default="91,41 %")
    parser.add_argument("--f1", default="88,88 %")
    parser.add_argument("--iou", default="80,91 %")
    args = parser.parse_args()

    src = Path(args.src)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img = Image.open(src).convert("RGB")

    max_map_h = 820
    scale = min(1.0, max_map_h / img.height)
    img = img.resize(
        (int(img.width * scale), int(img.height * scale)),
        Image.Resampling.NEAREST,
    )

    legend_w = 500
    pad = 34
    canvas_h = max(img.height + pad * 2, 720)
    canvas = Image.new("RGB", (img.width + legend_w + pad * 3, canvas_h), "white")
    canvas.paste(img, (pad, pad))
    draw = ImageDraw.Draw(canvas)

    font_regular = r"C:\Windows\Fonts\arial.ttf"
    font_bold = r"C:\Windows\Fonts\arialbd.ttf"
    title_font = ImageFont.truetype(font_bold, 28)
    item_font = ImageFont.truetype(font_bold, 22)
    small_font = ImageFont.truetype(font_regular, 19)
    metric_font = ImageFont.truetype(font_regular, 20)

    mx0, my0 = pad, pad
    mx1, my1 = pad + img.width, pad + img.height
    draw.rectangle([mx0 - 1, my0 - 1, mx1, my1], outline=(40, 40, 40), width=2)

    x0 = pad * 2 + img.width
    y = pad + 2
    draw.text(
        (x0, y),
        "Визуальная оценка\nточности карты",
        fill=(0, 0, 0),
        font=title_font,
        spacing=6,
    )
    y += 92

    items = [
        (
            (0, 160, 70),
            "Совпадение",
            "ячейка карты совпадает с эталонным препятствием",
        ),
        (
            (30, 95, 240),
            "Ложное препятствие",
            "препятствие появилось на карте, но отсутствует в эталоне",
        ),
        (
            (230, 50, 45),
            "Пропуск",
            "элемент сцены есть в эталоне, но не построен на карте",
        ),
        (
            (205, 205, 205),
            "Неизвестная область",
            "область не была уверенно наблюдена датчиком",
        ),
        (
            (245, 245, 245),
            "Свободная область",
            "пространство определено как проходимое",
        ),
    ]

    for color, name, description in items:
        draw.rectangle([x0, y + 5, x0 + 30, y + 35], fill=color, outline=(30, 30, 30))
        draw.text((x0 + 44, y), name, fill=(0, 0, 0), font=item_font)
        draw.text(
            (x0 + 44, y + 29),
            wrap(description, 35),
            fill=(70, 70, 70),
            font=small_font,
            spacing=3,
        )
        y += 106

    metrics_y = y + 8
    draw.line([x0, metrics_y, x0 + legend_w - 30, metrics_y], fill=(180, 180, 180), width=2)
    y = metrics_y + 20
    draw.text((x0, y), args.label, fill=(0, 0, 0), font=item_font)
    y += 36
    for line in [
        f"Полнота карты: {args.completeness}",
        f"Точность занятых ячеек: {args.precision}",
        f"F1: {args.f1}",
        f"IoU: {args.iou}",
    ]:
        draw.text((x0, y), line, fill=(45, 45, 45), font=metric_font)
        y += 29

    canvas.save(out)
    print(out)


if __name__ == "__main__":
    main()

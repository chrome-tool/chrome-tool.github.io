from io import BytesIO
from pathlib import Path
from PIL import Image

INPUT_FOLDER = Path("./images")
OUTPUT_FOLDER = Path("./compressed_images")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def compress_image(image: Image.Image, extension: str) -> bytes:
    output = BytesIO()

    if extension in {".jpg", ".jpeg"}:
        image.save(
            output,
            format="JPEG",
            quality=85,
            optimize=True,
            progressive=True,
        )
    elif extension == ".webp":
        image.save(output, format="WEBP", quality=80, method=6)
    elif extension == ".png":
        lossless = BytesIO()
        image.save(lossless, format="PNG", optimize=True, compress_level=9)

        # Palette quantization reduces PNG color depth while retaining its dimensions.
        quantized = image.quantize(
            colors=256,
            method=Image.Quantize.FASTOCTREE,
        )
        lossy = BytesIO()
        quantized.save(lossy, format="PNG", optimize=True, compress_level=9)

        return min((lossless.getvalue(), lossy.getvalue()), key=len)
    else:
        return b""

    return output.getvalue()


def main() -> None:
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    count = 0

    for file in INPUT_FOLDER.iterdir():
        if not file.is_file() or file.suffix.lower() not in EXTENSIONS:
            continue

        try:
            with Image.open(file) as image:
                original_size = image.size
                compressed = compress_image(image, file.suffix.lower())

            if not compressed or len(compressed) >= file.stat().st_size:
                compressed = file.read_bytes()

            with Image.open(BytesIO(compressed)) as output_image:
                if output_image.size != original_size:
                    raise ValueError("压缩后图片尺寸发生变化")

            output_file = OUTPUT_FOLDER / file.name
            output_file.write_bytes(compressed)
            reduction = file.stat().st_size - output_file.stat().st_size
            size_change = (
                f"减少 {reduction} 字节"
                if reduction > 0
                else "未能缩小，已保留原图数据"
            )
            print(
                f"完成: {file.name} ({original_size[0]}x{original_size[1]}, {size_change})"
            )
            count += 1

        except Exception as error:
            print(f"处理失败: {file.name} - {error}")

    print(f"\n处理完成，共输出 {count} 张图片到 {OUTPUT_FOLDER}。")


if __name__ == "__main__":
    main()

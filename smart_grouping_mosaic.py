import qrcode
from PIL import Image
import os
import random

def load_images_from_folders(dark_folder, light_folder):
    """darkとlightフォルダから画像を読み込み"""
    dark_images = []
    light_images = []

    if os.path.exists(dark_folder):
        for filename in os.listdir(dark_folder):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                dark_images.append(os.path.join(dark_folder, filename))
        print(f"暗い画像: {len(dark_images)}枚 from {dark_folder}")
    else:
        print(f"⚠️ {dark_folder} フォルダが見つかりません")

    if os.path.exists(light_folder):
        for filename in os.listdir(light_folder):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                light_images.append(os.path.join(light_folder, filename))
        print(f"明るい画像: {len(light_images)}枚 from {light_folder}")
    else:
        print(f"⚠️ {light_folder} フォルダが見つかりません")

    return dark_images, light_images

def process_image(image_path, target_size, is_black_cell):
    """画像を処理"""
    try:
        if image_path.lower().endswith('.png'):
            img = Image.open(image_path).convert('RGBA')
            if is_black_cell:
                bg_color = (20, 20, 20, 255)
            else:
                bg_color = (245, 245, 245, 255)
            background = Image.new('RGBA', img.size, bg_color)
            img = Image.alpha_composite(background, img).convert('RGB')
        else:
            img = Image.open(image_path).convert('RGB')

        img = img.resize(target_size, Image.Resampling.LANCZOS)

        # 最小限の調整
        if is_black_cell:
            pixels = list(img.getdata())
            adjusted_pixels = [(int(r * 0.95), int(g * 0.95), int(b * 0.95))
                             for r, g, b in pixels]
            img.putdata(adjusted_pixels)
        else:
            pixels = list(img.getdata())
            adjusted_pixels = [(min(255, int(r * 1.05 + 10)),
                             min(255, int(g * 1.05 + 10)),
                             min(255, int(b * 1.05 + 10)))
                             for r, g, b in pixels]
            img.putdata(adjusted_pixels)

        return img

    except Exception as e:
        print(f"画像処理エラー ({image_path}): {e}")
        color = (60, 60, 60) if is_black_cell else (240, 240, 240)
        return Image.new('RGB', target_size, color)

def identify_qr_regions(qr_matrix):
    """QRコードの領域を識別（ファインダーパターン、タイミングパターンなど）"""
    rows = len(qr_matrix)
    cols = len(qr_matrix[0])

    # 領域をマーク（True = グループ化可能、False = 個別セル）
    groupable = [[True for _ in range(cols)] for _ in range(rows)]

    # ファインダーパターン（7x7）の位置
    # 左上、右上、左下の3箇所
    finder_patterns = [
        (0, 0),      # 左上
        (0, cols-7), # 右上
        (rows-7, 0)  # 左下
    ]

    print(f"\n🔍 QRコード構造解析:")
    print(f"   サイズ: {rows}x{cols}")
    print(f"   ファインダーパターン: 3箇所（各7x7）")

    return groupable, finder_patterns

def create_smart_grouping_mosaic(text: str, dark_folder, light_folder, cell_size=20):
    """スマートグループ化QRモザイク作成"""

    dark_images, light_images = load_images_from_folders(dark_folder, light_folder)

    if not dark_images or not light_images:
        print("❌ 暗い画像または明るい画像が不足しています")
        return None

    # QRコード生成
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L,
                       box_size=1, border=4)
    qr.add_data(text)
    qr.make(fit=True)

    qr_matrix = qr.get_matrix()
    rows, cols = len(qr_matrix), len(qr_matrix[0])

    print(f"QRコードサイズ: {rows}x{cols}")

    # 領域を識別
    groupable, finder_patterns = identify_qr_regions(qr_matrix)

    # 最終画像作成
    final_width = cols * cell_size
    final_height = rows * cell_size
    final_image = Image.new('RGB', (final_width, final_height), 'white')

    print(f"\nスマートグループ化QRモザイク生成中...")

    # 処理済みセルを記録
    processed = [[False for _ in range(cols)] for _ in range(rows)]

    # 画像カウンター
    black_count = 0
    white_count = 0
    grouped_regions = 0

    # まずファインダーパターンを大きな画像として配置
    for fi, (start_row, start_col) in enumerate(finder_patterns):
        print(f"\n📍 ファインダーパターン {fi+1}: ({start_row}, {start_col})")

        # 7x7の領域かチェック
        if start_row + 7 <= rows and start_col + 7 <= cols:
            # この領域の色を判定（ファインダーパターンは主に黒）
            is_dark_region = True  # ファインダーパターンは通常暗い

            # 7x7の大きな画像を配置
            selected_image = dark_images[grouped_regions % len(dark_images)]
            large_image = process_image(selected_image, (cell_size * 7, cell_size * 7), is_dark_region)

            x = start_col * cell_size
            y = start_row * cell_size
            final_image.paste(large_image, (x, y))

            # 処理済みとしてマーク
            for i in range(start_row, start_row + 7):
                for j in range(start_col, start_col + 7):
                    if i < rows and j < cols:
                        processed[i][j] = True

            grouped_regions += 1
            print(f"   → 7x7の大きな画像として配置: {os.path.basename(selected_image)}")

    # 残りのセルを個別に配置
    print(f"\n📦 残りのセルを個別配置中...")

    for i in range(rows):
        for j in range(cols):
            if processed[i][j]:
                continue

            is_black = qr_matrix[i][j]

            # 画像選択
            if is_black:
                selected_image_path = dark_images[black_count % len(dark_images)]
                black_count += 1
            else:
                selected_image_path = light_images[white_count % len(light_images)]
                white_count += 1

            # 画像処理
            cell_image = process_image(selected_image_path, (cell_size, cell_size), is_black)

            # 配置
            x = j * cell_size
            y = i * cell_size
            final_image.paste(cell_image, (x, y))

            processed[i][j] = True

        # 進捗表示
        if (i + 1) % 5 == 0:
            progress = ((i + 1) / rows) * 100
            print(f"   進捗: {i + 1}/{rows} 行完了 ({progress:.1f}%)")

    print(f"\n✅ 完成!")
    print(f"   グループ化された領域: {grouped_regions}箇所")
    print(f"   個別配置（黒セル）: {black_count}個")
    print(f"   個別配置（白セル）: {white_count}個")

    return final_image

def main():
    text = "https://yumesuta.com/"
    dark_folder = "dark"
    light_folder = "light"

    print("スマートグループ化QRフォトモザイク")
    print("=====================================")
    print(f"URL: {text}")
    print(f"\n💡 コンセプト:")
    print(f"   • ファインダーパターン（角の四角）を大きな画像として表示")
    print(f"   • その他のセルは通常通り個別配置")
    print(f"   • 結果: より大きな写真が目立つQRコード\n")

    result = create_smart_grouping_mosaic(text, dark_folder, light_folder, cell_size=20)

    if result:
        filename = 'qr_smart_grouping.png'
        result.save(filename)
        print(f"\n🎉 保存完了: {filename}")
        print(f"   サイズ: {result.width}x{result.height}")

        print(f"\n📱 確認ポイント:")
        print(f"   • 角の3箇所に大きな写真が配置されているか")
        print(f"   • QRコードとして読み取れるか")
        print(f"   • 写真が見やすくなっているか")

if __name__ == "__main__":
    main()
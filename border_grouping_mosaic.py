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

def find_square_groups(qr_matrix, border_size):
    """余白部分で正方形にグループ化できる領域を特定"""
    rows = len(qr_matrix)
    cols = len(qr_matrix[0])

    groups = []

    print(f"\n🔍 余白領域の解析:")
    print(f"   QRコードサイズ: {rows}x{cols}")
    print(f"   ボーダー: {border_size}セル")

    # 上部の余白
    if border_size >= 2:
        # 上部を正方形でグループ化
        for col_start in range(0, cols, border_size):
            if col_start + border_size <= cols:
                groups.append({
                    'type': '上部余白',
                    'row': 0,
                    'col': col_start,
                    'width': border_size,
                    'height': border_size if border_size <= border_size else border_size
                })

        # 下部を正方形でグループ化
        for col_start in range(0, cols, border_size):
            if col_start + border_size <= cols:
                groups.append({
                    'type': '下部余白',
                    'row': rows - border_size,
                    'col': col_start,
                    'width': border_size,
                    'height': border_size
                })

        # 左側を正方形でグループ化（上下の余白を除く）
        for row_start in range(border_size, rows - border_size, border_size):
            if row_start + border_size <= rows - border_size:
                groups.append({
                    'type': '左側余白',
                    'row': row_start,
                    'col': 0,
                    'width': border_size,
                    'height': border_size
                })

        # 右側を正方形でグループ化（上下の余白を除く）
        for row_start in range(border_size, rows - border_size, border_size):
            if row_start + border_size <= rows - border_size:
                groups.append({
                    'type': '右側余白',
                    'row': row_start,
                    'col': cols - border_size,
                    'width': border_size,
                    'height': border_size
                })

    print(f"   検出されたグループ: {len(groups)}箇所")
    for i, g in enumerate(groups):
        print(f"      {i+1}. {g['type']}: ({g['row']}, {g['col']}) {g['width']}x{g['height']}")

    return groups

def create_border_grouping_mosaic(text: str, dark_folder, light_folder, cell_size=20, border_size=4):
    """余白をグループ化したQRモザイク作成"""

    dark_images, light_images = load_images_from_folders(dark_folder, light_folder)

    if not dark_images or not light_images:
        print("❌ 暗い画像または明るい画像が不足しています")
        return None

    # QRコード生成
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L,
                       box_size=1, border=border_size)
    qr.add_data(text)
    qr.make(fit=True)

    qr_matrix = qr.get_matrix()
    rows, cols = len(qr_matrix), len(qr_matrix[0])

    print(f"QRコードサイズ: {rows}x{cols}")

    # 正方形グループを検出
    groups = find_square_groups(qr_matrix, border_size)

    # 最終画像作成
    final_width = cols * cell_size
    final_height = rows * cell_size
    final_image = Image.new('RGB', (final_width, final_height), 'white')

    print(f"\n余白グループ化QRモザイク生成中...")

    # 処理済みセルを記録
    processed = [[False for _ in range(cols)] for _ in range(rows)]

    # グループ化された領域を配置
    grouped_count = 0
    for group in groups:
        row_start = group['row']
        col_start = group['col']
        width = group['width']
        height = group['height']

        # 余白は白（明るい）画像を使用
        selected_image = light_images[grouped_count % len(light_images)]
        group_image = process_image(selected_image, (cell_size * width, cell_size * height), False)

        x = col_start * cell_size
        y = row_start * cell_size
        final_image.paste(group_image, (x, y))

        # 処理済みとしてマーク
        for i in range(row_start, row_start + height):
            for j in range(col_start, col_start + width):
                if i < rows and j < cols:
                    processed[i][j] = True

        grouped_count += 1

    print(f"   グループ化された余白領域: {grouped_count}箇所")

    # 残りのセルを個別に配置
    black_count = 0
    white_count = 0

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
    print(f"   グループ化された領域: {grouped_count}箇所")
    print(f"   個別配置（黒セル）: {black_count}個")
    print(f"   個別配置（白セル）: {white_count}個")

    return final_image

def main():
    text = "https://yumesuta.com/"
    dark_folder = "dark"
    light_folder = "light"

    print("余白グループ化QRフォトモザイク")
    print("=====================================")
    print(f"URL: {text}")
    print(f"\n💡 コンセプト:")
    print(f"   • 余白部分を正方形でグループ化")
    print(f"   • グループ化した部分に大きな画像を配置")
    print(f"   • 使用する画像枚数を削減し、大きな写真を目立たせる\n")

    result = create_border_grouping_mosaic(text, dark_folder, light_folder, cell_size=20, border_size=4)

    if result:
        filename = 'qr_border_grouping.png'
        result.save(filename)
        print(f"\n🎉 保存完了: {filename}")
        print(f"   サイズ: {result.width}x{result.height}")

        print(f"\n📱 確認ポイント:")
        print(f"   • 余白部分に大きな写真が配置されているか")
        print(f"   • QRコードとして読み取れるか")
        print(f"   • 使用画像枚数が減っているか")

if __name__ == "__main__":
    main()
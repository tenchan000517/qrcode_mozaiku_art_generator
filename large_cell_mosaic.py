import qrcode
from PIL import Image
import os
import random

def load_images_from_folders(dark_folder, light_folder):
    """darkとlightフォルダから画像を読み込み"""

    dark_images = []
    light_images = []

    # darkフォルダから読み込み
    if os.path.exists(dark_folder):
        for filename in os.listdir(dark_folder):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                dark_images.append(os.path.join(dark_folder, filename))
        print(f"暗い画像: {len(dark_images)}枚 from {dark_folder}")
    else:
        print(f"⚠️ {dark_folder} フォルダが見つかりません")

    # lightフォルダから読み込み
    if os.path.exists(light_folder):
        for filename in os.listdir(light_folder):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                light_images.append(os.path.join(light_folder, filename))
        print(f"明るい画像: {len(light_images)}枚 from {light_folder}")
    else:
        print(f"⚠️ {light_folder} フォルダが見つかりません")

    return dark_images, light_images

def process_image_minimal(image_path, target_size, is_black_cell, enhancement_level='minimal'):
    """最小限の処理で画像を調整"""

    try:
        # 画像を読み込み
        if image_path.lower().endswith('.png'):
            # PNG: 透過対応
            img = Image.open(image_path).convert('RGBA')

            # 透明部分の背景処理
            if is_black_cell:
                bg_color = (20, 20, 20, 255)  # 濃いグレー
            else:
                bg_color = (245, 245, 245, 255)  # 明るいグレー

            background = Image.new('RGBA', img.size, bg_color)
            img = Image.alpha_composite(background, img).convert('RGB')
        else:
            # JPEGなど
            img = Image.open(image_path).convert('RGB')

        # リサイズ
        img = img.resize(target_size, Image.Resampling.LANCZOS)

        # 最小限の調整
        if enhancement_level == 'minimal':
            # ほぼそのまま
            if is_black_cell:
                # 黒セル: わずかに暗く（95%）
                pixels = list(img.getdata())
                adjusted_pixels = [(int(r * 0.95), int(g * 0.95), int(b * 0.95))
                                 for r, g, b in pixels]
                img.putdata(adjusted_pixels)
            else:
                # 白セル: わずかに明るく（105% + 10）
                pixels = list(img.getdata())
                adjusted_pixels = [(min(255, int(r * 1.05 + 10)),
                                 min(255, int(g * 1.05 + 10)),
                                 min(255, int(b * 1.05 + 10)))
                                 for r, g, b in pixels]
                img.putdata(adjusted_pixels)

        elif enhancement_level == 'none':
            # 完全にそのまま
            pass

        elif enhancement_level == 'subtle':
            # 微調整版
            if is_black_cell:
                # 黒セル: 少し暗く（85%）
                pixels = list(img.getdata())
                adjusted_pixels = [(int(r * 0.85), int(g * 0.85), int(b * 0.85))
                                 for r, g, b in pixels]
                img.putdata(adjusted_pixels)
            else:
                # 白セル: 少し明るく（110% + 20）
                pixels = list(img.getdata())
                adjusted_pixels = [(min(255, int(r * 1.1 + 20)),
                                 min(255, int(g * 1.1 + 20)),
                                 min(255, int(b * 1.1 + 20)))
                                 for r, g, b in pixels]
                img.putdata(adjusted_pixels)

        return img

    except Exception as e:
        print(f"画像処理エラー ({image_path}): {e}")
        # エラー時は単色
        color = (60, 60, 60) if is_black_cell else (240, 240, 240)
        return Image.new('RGB', target_size, color)

def create_large_cell_mosaic(text: str, dark_folder, light_folder,
                              cell_size=30, enhancement='minimal',
                              selection_method='cycle'):
    """大きなセルサイズのQRモザイク作成"""

    # 画像を読み込み
    dark_images, light_images = load_images_from_folders(dark_folder, light_folder)

    if not dark_images or not light_images:
        print("❌ 暗い画像または明るい画像が不足しています")
        return None

    # QRコード生成（最小サイズのバージョン1）
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_H,
                       box_size=1, border=4)
    qr.add_data(text)
    qr.make(fit=True)

    qr_matrix = qr.get_matrix()
    rows, cols = len(qr_matrix), len(qr_matrix[0])

    print(f"QRコードサイズ: {rows}x{cols} (最小バージョン)")
    print(f"セルサイズ: {cell_size}x{cell_size} ピクセル")
    print(f"最終画像サイズ: {cols * cell_size}x{rows * cell_size} ピクセル")
    print(f"必要セル数: 黒{sum(sum(row) for row in qr_matrix)}個, 白{rows*cols - sum(sum(row) for row in qr_matrix)}個")

    # 最終画像作成
    final_width = cols * cell_size
    final_height = rows * cell_size
    final_image = Image.new('RGB', (final_width, final_height), 'white')

    print(f"大きなセルのQRモザイク生成中 (調整レベル: {enhancement})...")

    # 画像選択用カウンター
    black_count = 0
    white_count = 0

    # ランダムシャッフル（選択方法がランダムの場合）
    if selection_method == 'random':
        random.shuffle(dark_images)
        random.shuffle(light_images)

    for i in range(rows):
        for j in range(cols):
            is_black = qr_matrix[i][j]

            # 画像選択
            if is_black:
                if selection_method == 'cycle':
                    selected_image_path = dark_images[black_count % len(dark_images)]
                elif selection_method == 'random':
                    selected_image_path = random.choice(dark_images)
                black_count += 1
            else:
                if selection_method == 'cycle':
                    selected_image_path = light_images[white_count % len(light_images)]
                elif selection_method == 'random':
                    selected_image_path = random.choice(light_images)
                white_count += 1

            # 画像処理
            cell_image = process_image_minimal(
                selected_image_path,
                (cell_size, cell_size),
                is_black,
                enhancement
            )

            # 配置
            x = j * cell_size
            y = i * cell_size
            final_image.paste(cell_image, (x, y))

        # 進捗表示
        if (i + 1) % 5 == 0:
            progress = ((i + 1) / rows) * 100
            print(f"進捗: {i + 1}/{rows} 行完了 ({progress:.1f}%)")

    print(f"✅ 完成: 黒セル{black_count}個, 白セル{white_count}個")
    return final_image

def create_multiple_cell_size_tests(text: str, dark_folder, light_folder):
    """複数のセルサイズをテスト"""

    tests = [
        {'size': 20, 'desc': 'セル20px（やや大きめ）', 'filename': 'qr_cell_20px.png'},
        {'size': 25, 'desc': 'セル25px（大きめ）', 'filename': 'qr_cell_25px.png'},
        {'size': 30, 'desc': 'セル30px（かなり大きい）', 'filename': 'qr_cell_30px.png'},
    ]

    results = []

    for test in tests:
        print(f"\n🎨 {test['desc']}を作成中...")

        result = create_large_cell_mosaic(
            text, dark_folder, light_folder,
            cell_size=test['size'],
            enhancement='minimal',
            selection_method='cycle'
        )

        if result:
            result.save(test['filename'])
            print(f"✅ 保存: {test['filename']} (サイズ: {result.width}x{result.height})")
            results.append({
                'size': test['size'],
                'desc': test['desc'],
                'filename': test['filename'],
                'dimensions': f"{result.width}x{result.height}"
            })

    return results

def main():
    text = "https://yumesuta.com/"
    dark_folder = "dark"
    light_folder = "light"

    print("大きなセルのQRフォトモザイク")
    print("===============================")
    print(f"URL: {text}")
    print(f"暗い画像フォルダ: {dark_folder}")
    print(f"明るい画像フォルダ: {light_folder}")
    print(f"\n目的: 写真を大きく表示してキャラクターを見やすくする")

    # 複数のセルサイズをテスト
    results = create_multiple_cell_size_tests(text, dark_folder, light_folder)

    print(f"\n🎉 完成！生成されたファイル:")
    for result in results:
        print(f"  • {result['filename']} - {result['desc']} ({result['dimensions']})")

    print(f"\n📱 特徴:")
    print(f"  • QRコードは21x21の最小サイズ（441ドット）")
    print(f"  • 各写真が大きく表示されるので、キャラクターがよく見える")
    print(f"  • 画像サイズが大きくなるので、印刷時に有利")

    print(f"\n💡 推奨:")
    print(f"  1. 3つのファイルすべてをスマホでスキャンテスト")
    print(f"  2. 読み取れる中で最も大きいサイズを選択")
    print(f"  3. セルサイズが大きいほど写真が見やすい")

if __name__ == "__main__":
    main()
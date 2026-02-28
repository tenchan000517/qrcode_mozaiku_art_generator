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

def create_minimal_dot_mosaic(text: str, dark_folder, light_folder,
                              cell_size=20, enhancement='minimal',
                              error_correction_level=qrcode.constants.ERROR_CORRECT_L,
                              border_size=4,
                              selection_method='cycle'):
    """最小ドット数のQRモザイク作成"""

    # 画像を読み込み
    dark_images, light_images = load_images_from_folders(dark_folder, light_folder)

    if not dark_images or not light_images:
        print("❌ 暗い画像または明るい画像が不足しています")
        return None

    # QRコード生成（最小ドット数設定）
    qr = qrcode.QRCode(version=1,
                       error_correction=error_correction_level,
                       box_size=1,
                       border=border_size)
    qr.add_data(text)
    qr.make(fit=True)

    qr_matrix = qr.get_matrix()
    rows, cols = len(qr_matrix), len(qr_matrix[0])

    error_level_name = {
        qrcode.constants.ERROR_CORRECT_L: 'L(最低・7%)',
        qrcode.constants.ERROR_CORRECT_M: 'M(中・15%)',
        qrcode.constants.ERROR_CORRECT_Q: 'Q(高・25%)',
        qrcode.constants.ERROR_CORRECT_H: 'H(最高・30%)'
    }

    print(f"QRコードサイズ: {rows}x{cols}")
    print(f"誤り訂正レベル: {error_level_name[error_correction_level]}")
    print(f"バージョン: {qr.version}")
    print(f"ボーダー: {border_size}")
    print(f"総ドット数: {rows * cols}")
    print(f"セルサイズ: {cell_size}x{cell_size} ピクセル")
    print(f"最終画像サイズ: {cols * cell_size}x{rows * cell_size} ピクセル")

    black_dots = sum(sum(row) for row in qr_matrix)
    white_dots = rows * cols - black_dots
    print(f"必要セル数: 黒{black_dots}個, 白{white_dots}個")

    # 最終画像作成
    final_width = cols * cell_size
    final_height = rows * cell_size
    final_image = Image.new('RGB', (final_width, final_height), 'white')

    print(f"最小ドットQRモザイク生成中 (調整レベル: {enhancement})...")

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

def create_comparison_tests(text: str, dark_folder, light_folder):
    """複数の設定を比較テスト"""

    tests = [
        {
            'name': '最小ドット（誤り訂正L・border=0）',
            'error_correction': qrcode.constants.ERROR_CORRECT_L,
            'border': 0,
            'filename': 'qr_minimal_border0.png'
        },
        {
            'name': '最小ドット（誤り訂正L・border=2）',
            'error_correction': qrcode.constants.ERROR_CORRECT_L,
            'border': 2,
            'filename': 'qr_minimal_border2.png'
        },
        {
            'name': '最小ドット（誤り訂正L・border=4）',
            'error_correction': qrcode.constants.ERROR_CORRECT_L,
            'border': 4,
            'filename': 'qr_minimal_border4.png'
        },
        {
            'name': '誤り訂正M（border=4）',
            'error_correction': qrcode.constants.ERROR_CORRECT_M,
            'border': 4,
            'filename': 'qr_medium_border4.png'
        }
    ]

    results = []

    for test in tests:
        print(f"\n🎨 {test['name']}を作成中...")

        result = create_minimal_dot_mosaic(
            text, dark_folder, light_folder,
            cell_size=20,
            enhancement='minimal',
            error_correction_level=test['error_correction'],
            border_size=test['border'],
            selection_method='cycle'
        )

        if result:
            result.save(test['filename'])
            print(f"✅ 保存: {test['filename']} (サイズ: {result.width}x{result.height})")
            results.append({
                'name': test['name'],
                'filename': test['filename'],
                'dimensions': f"{result.width}x{result.height}"
            })

    return results

def main():
    text = "https://yumesuta.com/"
    dark_folder = "dark"
    light_folder = "light"

    print("最小ドット数QRフォトモザイク")
    print("===============================")
    print(f"URL: {text}")
    print(f"暗い画像フォルダ: {dark_folder}")
    print(f"明るい画像フォルダ: {light_folder}")
    print(f"\n目的: 使用する写真の枚数を最小化して、1枚1枚の写真を大きく見せる")

    # 複数の設定をテスト
    results = create_comparison_tests(text, dark_folder, light_folder)

    print(f"\n🎉 完成！生成されたファイル:")
    for result in results:
        print(f"  • {result['filename']} - {result['name']} ({result['dimensions']})")

    print(f"\n📱 テスト推奨順序:")
    print(f"  1. qr_minimal_border4.png - 最も安全（読み取りやすい）")
    print(f"  2. qr_minimal_border2.png - バランス型")
    print(f"  3. qr_minimal_border0.png - 最小ドット（読み取りにくい可能性）")

    print(f"\n💡 ドット数の違い:")
    print(f"  • border=0: 約625ドット（25x25）")
    print(f"  • border=2: 約841ドット（29x29）")
    print(f"  • border=4: 約1089ドット（33x33）")
    print(f"  • 以前（誤り訂正H）: 1369ドット（37x37）")

    print(f"\n✨ 効果:")
    print(f"  • 使用写真枚数が減る = 各写真が繰り返し使われる = より目立つ")
    print(f"  • QRコード全体が小さくなる = 同じ印刷サイズなら写真が大きく見える")

if __name__ == "__main__":
    main()
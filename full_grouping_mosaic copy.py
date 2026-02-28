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

        # コントラスト調整（弱め）
        if is_black_cell:
            # 黒セル: 暗くするが強すぎない（70%に暗化）
            pixels = list(img.getdata())
            adjusted_pixels = [(int(r * 0.7), int(g * 0.7), int(b * 0.7))
                             for r, g, b in pixels]
            img.putdata(adjusted_pixels)
        else:
            # 白セル: かなり軽く明るく
            pixels = list(img.getdata())
            adjusted_pixels = [(min(255, int(r * 1.03 + 5)),
                             min(255, int(g * 1.03 + 5)),
                             min(255, int(b * 1.03 + 5)))
                             for r, g, b in pixels]
            img.putdata(adjusted_pixels)

        return img

    except Exception as e:
        print(f"画像処理エラー ({image_path}): {e}")
        color = (60, 60, 60) if is_black_cell else (240, 240, 240)
        return Image.new('RGB', target_size, color)

def can_form_square(qr_matrix, row, col, size, processed):
    """指定位置から指定サイズの正方形が同じ色で形成できるかチェック"""
    rows = len(qr_matrix)
    cols = len(qr_matrix[0])

    # 範囲チェック
    if row + size > rows or col + size > cols:
        return False

    # すでに処理済みかチェック
    for i in range(row, row + size):
        for j in range(col, col + size):
            if processed[i][j]:
                return False

    # 色が統一されているかチェック
    target_color = qr_matrix[row][col]
    for i in range(row, row + size):
        for j in range(col, col + size):
            if qr_matrix[i][j] != target_color:
                return False

    return True

def is_border_area(row, col, rows, cols, border_size):
    """外枠（ボーダー）領域かどうかを判定"""
    return (row < border_size or row >= rows - border_size or
            col < border_size or col >= cols - border_size)

def find_all_square_groups(qr_matrix, min_size=2, border_size=4, randomize_border=True, force_large_blocks=True):
    """QRコード全体から同じ色の正方形領域を検出（外枠のみランダム化 + 大きなブロック強制配置）"""
    rows = len(qr_matrix)
    cols = len(qr_matrix[0])

    processed = [[False for _ in range(cols)] for _ in range(rows)]
    groups = []

    print(f"\n🔍 正方形グループの検出:")
    print(f"   QRコードサイズ: {rows}x{cols}")
    print(f"   最小グループサイズ: {min_size}x{min_size}")
    print(f"   外枠ランダム化: {'ON' if randomize_border else 'OFF'}")
    print(f"   データ領域: 最大サイズで貪欲法")
    print(f"   大きなブロック強制: {'ON' if force_large_blocks else 'OFF'}")

    # まず16x16の大きなブロックを上、中央、下に配置
    large_block_size = 16
    placed_large_blocks = 0

    if force_large_blocks and large_block_size <= min(rows, cols):
        # 上部（上端の余白内）
        top_row = 0
        top_positions = [(top_row, c) for c in range(0, cols - large_block_size + 1)]
        random.shuffle(top_positions)

        for r, c in top_positions:
            if can_form_square(qr_matrix, r, c, large_block_size, processed):
                is_black = qr_matrix[r][c]
                groups.append({'row': r, 'col': c, 'size': large_block_size, 'is_black': is_black})
                for pi in range(r, r + large_block_size):
                    for pj in range(c, c + large_block_size):
                        processed[pi][pj] = True
                placed_large_blocks += 1
                print(f"   📍 大きなブロック配置: 上部 ({r}, {c})")
                break

        # 中央（横）
        mid_row = rows // 2 - large_block_size // 2
        mid_positions = [(mid_row, c) for c in range(0, cols - large_block_size + 1)]
        random.shuffle(mid_positions)

        for r, c in mid_positions:
            if can_form_square(qr_matrix, r, c, large_block_size, processed):
                is_black = qr_matrix[r][c]
                groups.append({'row': r, 'col': c, 'size': large_block_size, 'is_black': is_black})
                for pi in range(r, r + large_block_size):
                    for pj in range(c, c + large_block_size):
                        processed[pi][pj] = True
                placed_large_blocks += 1
                print(f"   📍 大きなブロック配置: 中央 ({r}, {c})")
                break

        # 下部（下端の余白内）
        bottom_row = rows - large_block_size
        bottom_positions = [(bottom_row, c) for c in range(0, cols - large_block_size + 1)]
        random.shuffle(bottom_positions)

        for r, c in bottom_positions:
            if can_form_square(qr_matrix, r, c, large_block_size, processed):
                is_black = qr_matrix[r][c]
                groups.append({'row': r, 'col': c, 'size': large_block_size, 'is_black': is_black})
                for pi in range(r, r + large_block_size):
                    for pj in range(c, c + large_block_size):
                        processed[pi][pj] = True
                placed_large_blocks += 1
                print(f"   📍 大きなブロック配置: 下部 ({r}, {c})")
                break

        print(f"   配置された大きなブロック: {placed_large_blocks}/3")

    # 探索順序を生成
    positions = [(i, j) for i in range(rows) for j in range(cols)]
    if randomize_border:
        # 外枠領域のみランダム化
        border_positions = [(i, j) for i, j in positions if is_border_area(i, j, rows, cols, border_size)]
        data_positions = [(i, j) for i, j in positions if not is_border_area(i, j, rows, cols, border_size)]
        random.shuffle(border_positions)
        # データ領域は順序通り（貪欲法で最大サイズを優先）
        positions = border_positions + data_positions

    # 位置ごとに探索
    for i, j in positions:
        if processed[i][j]:
            continue

        # この位置から最大サイズの正方形を探す
        max_size = min(rows - i, cols - j)
        found_size = 1

        # 外枠領域かどうかで処理を分ける
        is_border = is_border_area(i, j, rows, cols, border_size)

        if randomize_border and is_border and max_size >= min_size:
            # 外枠: 大きいサイズを優先（重み付けランダム）
            possible_sizes = list(range(min_size, max_size + 1))
            # 大きいサイズを複数回リストに追加して選ばれる確率を上げる
            weighted_sizes = []
            for size in possible_sizes:
                # サイズが大きいほど多く追加（重み = サイズの2乗）
                weight = size * size
                weighted_sizes.extend([size] * weight)

            random.shuffle(weighted_sizes)

            # 試したサイズを記録（重複を避ける）
            tried_sizes = set()
            for size in weighted_sizes:
                if size in tried_sizes:
                    continue
                tried_sizes.add(size)
                if can_form_square(qr_matrix, i, j, size, processed):
                    found_size = size
                    break
        else:
            # データ領域または外枠非ランダム: 最大サイズから探索（貪欲法）
            for size in range(max_size, min_size - 1, -1):
                if can_form_square(qr_matrix, i, j, size, processed):
                    found_size = size
                    break

        if found_size >= min_size:
            # グループとして記録
            is_black = qr_matrix[i][j]
            groups.append({
                'row': i,
                'col': j,
                'size': found_size,
                'is_black': is_black
            })

            # 処理済みとしてマーク
            for pi in range(i, i + found_size):
                for pj in range(j, j + found_size):
                    processed[pi][pj] = True
        else:
            # 1x1セル
            groups.append({
                'row': i,
                'col': j,
                'size': 1,
                'is_black': qr_matrix[i][j]
            })
            processed[i][j] = True

    # 統計
    size_stats = {}
    for g in groups:
        size = g['size']
        size_stats[size] = size_stats.get(size, 0) + 1

    print(f"   検出されたグループ総数: {len(groups)}")
    print(f"   サイズ別統計:")
    for size in sorted(size_stats.keys(), reverse=True):
        count = size_stats[size]
        print(f"      {size}x{size}: {count}個")

    return groups

def create_full_grouping_mosaic(text: str, dark_folder, light_folder, cell_size=20, min_group_size=2):
    """QRコード全体をスマートグループ化したモザイク作成"""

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

    # 正方形グループを検出（外枠のみランダム化、データ領域は最大サイズ、大きなブロック強制）
    groups = find_all_square_groups(qr_matrix, min_group_size, border_size=4, randomize_border=True, force_large_blocks=True)

    # 最終画像作成
    final_width = cols * cell_size
    final_height = rows * cell_size
    final_image = Image.new('RGB', (final_width, final_height), 'white')

    print(f"\nフルグループ化QRモザイク生成中...")

    # グループごとに画像を配置（最近使った画像を避ける）
    dark_count = 0
    light_count = 0

    # 最近使用した画像を記録（履歴サイズ：画像数の1/3または最低5枚）
    dark_history_size = max(5, len(dark_images) // 3)
    light_history_size = max(5, len(light_images) // 3)
    dark_recent = []
    light_recent = []

    # 画像リストをシャッフル
    dark_shuffled = dark_images.copy()
    light_shuffled = light_images.copy()
    random.shuffle(dark_shuffled)
    random.shuffle(light_shuffled)

    for idx, group in enumerate(groups):
        row = group['row']
        col = group['col']
        size = group['size']
        is_black = group['is_black']

        # 画像選択（最近使った画像を避ける）
        if is_black:
            # 最近使っていない画像を選ぶ
            available = [img for img in dark_shuffled if img not in dark_recent]
            if not available:
                # 全部使い切った場合はリセット
                available = dark_shuffled
                dark_recent = []

            selected_image = available[dark_count % len(available)]
            dark_recent.append(selected_image)
            if len(dark_recent) > dark_history_size:
                dark_recent.pop(0)
            dark_count += 1
        else:
            # 最近使っていない画像を選ぶ
            available = [img for img in light_shuffled if img not in light_recent]
            if not available:
                # 全部使い切った場合はリセット
                available = light_shuffled
                light_recent = []

            selected_image = available[light_count % len(available)]
            light_recent.append(selected_image)
            if len(light_recent) > light_history_size:
                light_recent.pop(0)
            light_count += 1

        # 画像処理
        pixel_size = cell_size * size
        group_image = process_image(selected_image, (pixel_size, pixel_size), is_black)

        # 配置
        x = col * cell_size
        y = row * cell_size
        final_image.paste(group_image, (x, y))

        # 進捗表示
        if (idx + 1) % 50 == 0:
            progress = ((idx + 1) / len(groups)) * 100
            print(f"   進捗: {idx + 1}/{len(groups)} グループ配置完了 ({progress:.1f}%)")

    print(f"\n✅ 完成!")
    print(f"   総グループ数: {len(groups)}")
    print(f"   使用画像（黒）: {dark_count}枚")
    print(f"   使用画像（白）: {light_count}枚")
    print(f"   通常方式との比較: {rows * cols}セル → {len(groups)}グループ")
    print(f"   削減率: {(1 - len(groups) / (rows * cols)) * 100:.1f}%")

    return final_image

def main():
    text = "https://yumesuta.com/"
    dark_folder = "dark"
    light_folder = "light"

    print("フルグループ化QRフォトモザイク")
    print("=====================================")
    print(f"URL: {text}")
    print(f"\n💡 コンセプト:")
    print(f"   • QRコード全体から同じ色の正方形領域を検出")
    print(f"   • 2x2以上の領域を1枚の画像としてグループ化")
    print(f"   • 使用画像枚数を大幅に削減し、写真を大きく表示\n")

    result = create_full_grouping_mosaic(text, dark_folder, light_folder, cell_size=20, min_group_size=2)

    if result:
        filename = 'qr_full_grouping.png'
        result.save(filename)
        print(f"\n🎉 保存完了: {filename}")
        print(f"   サイズ: {result.width}x{result.height}")

        print(f"\n📱 確認ポイント:")
        print(f"   • 様々なサイズの写真が配置されているか")
        print(f"   • 大きな写真が目立っているか")
        print(f"   • QRコードとして読み取れるか")

if __name__ == "__main__":
    main()
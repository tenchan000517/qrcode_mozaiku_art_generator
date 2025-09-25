# QRコード フォトモザイク生成ツール

キャラクター画像を使ってQRコードをフォトモザイクで表現するツールです。

## 🎯 完成版の使用方法

### 1. 前準備

#### フォルダ構成
```
qr_project/
├── dark/           # 暗い画像（黒セル用）
├── light/          # 明るい画像（白セル用）
├── folder_based_mosaic.py  # 🎯 メインスクリプト
├── requirements.txt
├── README.md
└── archive/        # 開発履歴
```

#### 仮想環境セットアップ
```bash
# Windows (コマンドプロンプト)
cd C:\qr_project
python -m venv qr_env
qr_env\Scripts\activate
pip install -r requirements.txt

# Git Bash
cd /c/qr_project
source qr_env/Scripts/activate
pip install -r requirements.txt
```

### 2. 画像の準備

- **darkフォルダ**: 暗めの画像を配置（黒セル用）
- **lightフォルダ**: 明るめの画像を配置（白セル用）
- 対応形式: PNG, JPG, JPEG
- PNG透過画像も自動で適切に処理

### 3. 実行

```bash
python folder_based_mosaic.py
```

### 4. 出力

3つのバリエーションが生成されます：

| ファイル名 | 説明 | 特徴 |
|-----------|------|------|
| `qr_folder_none.png` | 無調整版 | 完全オリジナル画像、自然だが読み取り精度△ |
| `qr_folder_minimal.png` | 最小調整版 | 5%程度の微調整、バランス重視 ⭐**推奨** |
| `qr_folder_subtle.png` | 微調整版 | 15%程度の調整、読み取り精度重視 |

## 🎨 特徴

- **自然な仕上がり**: 元画像の質感を最大限保持
- **透過PNG対応**: 背景透明な画像も適切に処理
- **調整レベル選択**: 3段階の明度調整から選択可能
- **高い読み取り精度**: QRコード誤り訂正レベルH使用

## 📱 テスト方法

1. スマートフォンのQRコードリーダーを起動
2. 生成された3つのファイルをそれぞれテスト
3. https://yumesuta.com/ に正しくリンクするか確認

## ⚙️ カスタマイズ

`folder_based_mosaic.py` の `main()` 関数で以下を変更可能：

```python
text = "https://yumesuta.com/"  # QRコードのURL
dark_folder = "dark"            # 暗い画像フォルダ
light_folder = "light"          # 明るい画像フォルダ
```

## 🗂️ アーカイブ

開発過程で作成したスクリプトは `archive/` フォルダに保存：

- `brightness_analyzer.py` - 輝度分析ツール
- `precision_qr_mosaic.py` - 精密QRモザイク
- `improved_qr_mosaic.py` - 改善版QRモザイク
- `transparent_aware_mosaic.py` - 透過対応版
- `qr_coordinate_analyzer.py` - 座標解析ツール
- その他開発用ファイル

## 🚀 推奨ワークフロー

1. `dark/` と `light/` フォルダに画像を分類
2. `python folder_based_mosaic.py` を実行
3. `qr_folder_minimal.png` をテスト
4. 読み取りが困難な場合は `qr_folder_subtle.png` を試用
5. 自然な見た目を重視する場合は `qr_folder_none.png` を選択

---

🎯 **最終更新**: 2024年9月 - フォルダベース方式で完成
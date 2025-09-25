@echo off
echo QRコードフォトモザイク環境セットアップ
echo =======================================

echo 仮想環境を作成中...
python -m venv qr_env

echo 仮想環境をアクティベート中...
call qr_env\Scripts\activate

echo 必要なパッケージをインストール中...
pip install qrcode[pil] pillow numpy

echo セットアップ完了!
echo.
echo 実行方法:
echo 1. qr_env\Scripts\activate
echo 2. python qr_mosaic.py
echo.
pause
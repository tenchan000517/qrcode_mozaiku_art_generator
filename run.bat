@echo off
echo QRコードフォトモザイク実行中...
call qr_env\Scripts\activate
python qr_mosaic.py
pause
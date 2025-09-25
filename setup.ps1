Write-Host "QRコードフォトモザイク環境セットアップ" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan

Write-Host "仮想環境を作成中..." -ForegroundColor Yellow
python -m venv qr_env

Write-Host "仮想環境をアクティベート中..." -ForegroundColor Yellow
& ".\qr_env\Scripts\Activate.ps1"

Write-Host "必要なパッケージをインストール中..." -ForegroundColor Yellow
pip install qrcode[pil] pillow numpy

Write-Host "セットアップ完了!" -ForegroundColor Green
Write-Host ""
Write-Host "実行方法:" -ForegroundColor Cyan
Write-Host "1. .\qr_env\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "2. python qr_mosaic.py" -ForegroundColor White
Write-Host ""
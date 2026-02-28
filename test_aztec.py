import treepoem
from PIL import Image
import qrcode

def test_aztec_code():
    url = 'https://yumesuta.com/'

    print('=== Aztec Code サイズ確認 ===')
    print(f'URL: {url} ({len(url)}文字)\n')

    # Aztec Code生成
    print('Aztec Code を生成中...')
    aztec_image = treepoem.generate_barcode(
        barcode_type='azteccode',
        data=url,
    )

    print(f'Aztec Code 画像サイズ: {aztec_image.size[0]}x{aztec_image.size[1]} ピクセル')
    aztec_image.save('test_aztec.png')
    print('✅ test_aztec.png に保存しました\n')

    # QRコードと比較
    print('=== QRコードとの比較 ===')
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=1, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    qr_matrix = qr.get_matrix()
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_img.save('test_qr.png')

    print(f'QRコード: {len(qr_matrix)}x{len(qr_matrix[0])} = {len(qr_matrix) * len(qr_matrix[0])}ドット')
    print(f'Aztec Code: {aztec_image.size[0]}x{aztec_image.size[1]} ピクセル')
    print('✅ test_qr.png に保存しました\n')

    print('📱 見た目の確認:')
    print('  • test_aztec.png - Aztec Code（中心に四角いターゲット）')
    print('  • test_qr.png - QRコード（角に3つの四角）')
    print('\n両方の画像を開いて、サイズと見た目を比較してください！')

if __name__ == "__main__":
    test_aztec_code()
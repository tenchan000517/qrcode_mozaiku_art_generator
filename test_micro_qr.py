import segno

def test_micro_qr():
    url = 'https://yumesuta.com/'

    print('=== マイクロQRコード テスト ===')
    print(f'URL: {url} ({len(url)}文字)\n')

    # 通常のQRコード
    print('1. 通常のQRコード（誤り訂正L）')
    qr_normal = segno.make(url, error='l', micro=False)
    qr_normal.save('test_normal_qr.png', scale=10)
    normal_size = 21 + (qr_normal.version - 1) * 4
    print(f'   バージョン: {qr_normal.version}')
    print(f'   マトリクス: {normal_size}x{normal_size} = {normal_size * normal_size}セル')
    print(f'   保存: test_normal_qr.png\n')

    # マイクロQRコードを試す
    print('2. マイクロQRコード（自動選択）')
    try:
        qr_micro = segno.make(url, error='l', micro=True)
        qr_micro.save('test_micro_qr.png', scale=10)
        print(f'   バージョン: M{qr_micro.version}')

        # マイクロQRのサイズ計算: M1=11x11, M2=13x13, M3=15x15, M4=17x17
        micro_size = 11 + (qr_micro.version - 1) * 2
        print(f'   マトリクス: {micro_size}x{micro_size} = {micro_size * micro_size}セル')
        print(f'   保存: test_micro_qr.png\n')
        print('✅ マイクロQRコード生成成功！')

    except Exception as e:
        print(f'   ❌ エラー: {e}')
        print('   このURLはマイクロQRコードには長すぎる可能性があります\n')

    # 短縮URLでのテスト
    print('3. 短いURL（bit.ly形式）でマイクロQRテスト')
    short_url = 'https://bit.ly/abc'
    try:
        qr_micro_short = segno.make(short_url, error='l', micro=True)
        qr_micro_short.save('test_micro_qr_short.png', scale=10)
        print(f'   URL: {short_url} ({len(short_url)}文字)')
        print(f'   バージョン: M{qr_micro_short.version}')
        micro_size_short = 11 + (qr_micro_short.version - 1) * 2
        print(f'   マトリクス: {micro_size_short}x{micro_size_short} = {micro_size_short * micro_size_short}セル')
        print(f'   保存: test_micro_qr_short.png\n')
        print('✅ 短縮URLでマイクロQRコード生成成功！')
    except Exception as e:
        print(f'   ❌ エラー: {e}\n')

    print('\n📊 結論:')
    print('   生成されたファイルを確認してください')
    print('   マイクロQRコードが生成できていれば、通常のQRより小さいはずです')

if __name__ == "__main__":
    test_micro_qr()
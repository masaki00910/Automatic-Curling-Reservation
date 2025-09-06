#!/usr/bin/env python3
"""
ChromeDriverの動作テスト
"""
import sys

def test_chrome_driver():
    try:
        print("🔍 ChromeDriverのテストを開始...")
        
        # 必要なライブラリのインポートテスト
        print("1. ライブラリのインポートテスト...")
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        from webdriver_manager.chrome import ChromeDriverManager
        print("   ✅ ライブラリのインポート成功")
        
        # ChromeDriverのダウンロード・取得テスト
        print("2. ChromeDriverのダウンロード・取得テスト...")
        driver_path = ChromeDriverManager().install()
        print(f"   ✅ ChromeDriverのパス: {driver_path}")
        
        # Chromeオプションの設定
        print("3. Chromeオプションの設定テスト...")
        options = Options()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        print("   ✅ Chromeオプション設定成功")
        
        # ChromeDriverサービスの作成
        print("4. ChromeDriverサービスの作成テスト...")
        service = Service(driver_path)
        print("   ✅ ChromeDriverサービス作成成功")
        
        # ブラウザの起動テスト
        print("5. ブラウザの起動テスト...")
        driver = webdriver.Chrome(service=service, options=options)
        print("   ✅ ブラウザ起動成功")
        
        # 簡単なページアクセステスト
        print("6. ページアクセステスト...")
        driver.get("https://www.google.com")
        title = driver.title
        print(f"   ✅ ページアクセス成功: {title}")
        
        # ブラウザを閉じる
        print("7. ブラウザを閉じる...")
        driver.quit()
        print("   ✅ ブラウザ終了成功")
        
        print("\n🎉 ChromeDriverのテスト完了 - すべて正常!")
        return True
        
    except Exception as e:
        print(f"\n❌ ChromeDriverテストエラー: {e}")
        print(f"エラータイプ: {type(e).__name__}")
        
        # よくあるエラーの対処法を表示
        if "chromedriver" in str(e).lower():
            print("\n💡 ChromeDriver関連のエラーです:")
            print("  - Chromeブラウザがインストールされているか確認してください")
            print("  - Chromeのバージョンとの互換性を確認してください")
        elif "permission" in str(e).lower():
            print("\n💡 権限関連のエラーです:")
            print("  - macOSのセキュリティ設定を確認してください")
        
        return False

if __name__ == "__main__":
    success = test_chrome_driver()
    sys.exit(0 if success else 1)
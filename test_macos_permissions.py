#!/usr/bin/env python3
"""
macOSのセキュリティ設定確認テスト
"""
import subprocess
import os

def check_macos_permissions():
    print("🔍 macOSのセキュリティ設定をチェック...")
    
    # 1. Chromeの存在確認
    print("1. Google Chromeの存在確認...")
    chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if os.path.exists(chrome_path):
        try:
            result = subprocess.run([chrome_path, "--version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"   ✅ Google Chrome: {result.stdout.strip()}")
            else:
                print(f"   ❌ Chrome実行エラー: {result.stderr}")
        except subprocess.TimeoutExpired:
            print("   ⚠️  Chromeの起動がタイムアウトしました")
        except Exception as e:
            print(f"   ❌ Chrome確認エラー: {e}")
    else:
        print("   ❌ Google Chromeがインストールされていません")
        print("   💡 https://www.google.com/chrome/ からダウンロードしてください")
    
    # 2. Pythonの実行権限確認
    print("2. Pythonの実行権限確認...")
    try:
        import tempfile
        with tempfile.NamedTemporaryFile(delete=True) as f:
            print("   ✅ ファイルシステムアクセス: OK")
    except Exception as e:
        print(f"   ❌ ファイルシステムアクセスエラー: {e}")
    
    # 3. ネットワークアクセス確認
    print("3. ネットワークアクセス確認...")
    try:
        import urllib.request
        with urllib.request.urlopen('https://www.google.com', timeout=5) as response:
            if response.getcode() == 200:
                print("   ✅ ネットワークアクセス: OK")
            else:
                print(f"   ❌ ネットワークアクセス: HTTP {response.getcode()}")
    except Exception as e:
        print(f"   ❌ ネットワークアクセスエラー: {e}")
    
    # 4. セキュリティ設定のアドバイス
    print("\n💡 macOSでSeleniumを使用する際の設定:")
    print("   1. システム環境設定 → セキュリティとプライバシー")
    print("   2. プライバシータブで以下を確認:")
    print("      - アクセシビリティ: ターミナル or Python を許可")
    print("      - 画面収録: ターミナル or Python を許可（スクリーンショット用）")
    print("      - フルディスクアクセス: 必要に応じて許可")
    print("   3. 初回実行時にダイアログが表示されたら「許可」をクリック")

if __name__ == "__main__":
    check_macos_permissions()
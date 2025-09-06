"""
デバッグ用メイン実行ファイル
段階的にシステムをテスト・デバッグするためのファイル
"""
import sys
from config import Config
from src.utils import DriverManager, setup_logger
from src.utils.debug_helper import DebugHelper
from src.auth import LoginManager
from src.monitoring import AvailabilityChecker
from src.reservation import ReservationExecutor

# ロガーの設定
logger = None

class DebugRunner:
    """
    デバッグ実行クラス
    """
    
    def __init__(self):
        global logger
        
        # 設定の検証（必須項目は一旦緩和）
        logger = setup_logger(Config)
        
        self.config = Config
        # デバッグ用設定の調整
        self.config.HEADLESS_MODE = False  # デバッグ用にヘッドレスモード無効
        self.config.PAGE_LOAD_TIMEOUT = 60  # タイムアウトを延長
        self.driver_manager = None
        self.driver = None
        self.debug_helper = None
        
    def setup_debug_environment(self):
        """
        デバッグ環境のセットアップ
        """
        try:
            logger.info("🔧 デバッグ環境のセットアップを開始")
            
            # ドライバーマネージャーの作成
            self.driver_manager = DriverManager(self.config)
            self.driver = self.driver_manager.create_driver()
            
            # デバッグヘルパーの作成
            self.debug_helper = DebugHelper(self.driver, self.config)
            
            logger.info("✅ デバッグ環境のセットアップ完了")
            
            # 初期ページ情報を表示
            self.debug_helper.log_page_info()
            
        except Exception as e:
            logger.error(f"デバッグ環境セットアップエラー: {e}")
            raise
    
    def cleanup(self):
        """
        クリーンアップ
        """
        try:
            if self.driver_manager:
                self.driver_manager.quit_driver()
            logger.info("🔧 デバッグ環境クリーンアップ完了")
        except Exception as e:
            logger.error(f"クリーンアップエラー: {e}")
    
    def test_basic_navigation(self):
        """
        基本的なナビゲーションをテスト
        """
        try:
            self.debug_helper.debug_step("basic_navigation", "基本的なナビゲーションをテスト")
            
            # 設定されたサイトURLへのアクセステスト
            logger.info(f"🌐 サイトURLへアクセス: {self.config.SITE_URL}")
            
            # より長いタイムアウトを設定（既に60秒に設定済み）
            logger.info("ページ読み込みタイムアウト: 60秒")
            
            try:
                self.driver.get(self.config.SITE_URL)
                self.debug_helper.debug_step("site_loaded", "サイトが読み込まれました")
                self.debug_helper.log_page_info()
            except Exception as nav_error:
                logger.warning(f"ページ読み込みエラー: {nav_error}")
                logger.info("現在のページ状態を確認します...")
                self.debug_helper.log_page_info()
                
                # 404ページの場合は警告として処理
                current_url = self.driver.current_url
                if "Error/404" in current_url or "404" in self.driver.title.lower():
                    logger.warning("404エラーページにリダイレクトされました")
                    logger.info(f"現在のURL: {current_url}")
                else:
                    raise nav_error
            
        except Exception as e:
            logger.error(f"基本ナビゲーションテストエラー: {e}")
            # デバッグ情報を取得
            try:
                self.debug_helper.take_screenshot("navigation_error")
                self.debug_helper.log_page_info()
            except:
                pass
            raise
    
    def test_login_page_access(self):
        """
        ログインページへのアクセスをテスト
        """
        try:
            self.debug_helper.debug_step("login_page_access", "ログインページへのアクセスをテスト")
            
            logger.info(f"🔑 ログインページへアクセス: {self.config.LOGIN_URL}")
            self.driver.get(self.config.LOGIN_URL)
            
            self.debug_helper.debug_step("login_page_loaded", "ログインページが読み込まれました")
            self.debug_helper.log_page_info()
            
        except Exception as e:
            logger.error(f"ログインページアクセステストエラー: {e}")
            raise
    
    def analyze_login_form(self):
        """
        ログインフォームの要素を分析
        """
        try:
            self.debug_helper.debug_step("analyze_login_form", "ログインフォーム要素を分析")
            
            # 入力フィールドを検索
            logger.info("🔍 入力フィールドの検索開始")
            
            # テキスト入力フィールド
            text_inputs = self.debug_helper.find_elements_debug(
                "css selector", "input[type='text']", "Text inputs"
            )
            
            # パスワード入力フィールド
            password_inputs = self.debug_helper.find_elements_debug(
                "css selector", "input[type='password']", "Password inputs"
            )
            
            # すべての入力フィールド
            all_inputs = self.debug_helper.find_elements_debug(
                "css selector", "input", "All inputs"
            )
            
            # フォーム要素
            forms = self.debug_helper.find_elements_debug(
                "css selector", "form", "Forms"
            )
            
            # ボタン要素
            buttons = self.debug_helper.find_elements_debug(
                "css selector", "button", "Buttons"
            )
            
            # Submit要素
            submits = self.debug_helper.find_elements_debug(
                "css selector", "input[type='submit']", "Submit inputs"
            )
            
            self.debug_helper.debug_step("login_analysis_complete", "ログインフォーム分析完了")
            
        except Exception as e:
            logger.error(f"ログインフォーム分析エラー: {e}")
    
    def test_login_process(self):
        """
        ログインプロセスをテスト
        """
        try:
            if not self.config.LOGIN_ID or not self.config.LOGIN_PASSWORD:
                logger.warning("⚠️ ログイン情報が設定されていません。ログインテストをスキップします。")
                return
            
            self.debug_helper.debug_step("test_login", "ログインプロセステスト開始")
            
            # ログインマネージャーの作成
            login_manager = LoginManager(self.driver, self.config)
            
            # ログイン実行
            logger.info("🔑 ログイン実行")
            success = login_manager.login()
            
            if success:
                self.debug_helper.debug_step("login_success", "ログイン成功")
                logger.info("✅ ログインに成功しました")
            else:
                self.debug_helper.debug_step("login_failed", "ログイン失敗")
                logger.error("❌ ログインに失敗しました")
            
        except Exception as e:
            logger.error(f"ログインテストエラー: {e}")
    
    def test_availability_check(self):
        """
        空き状況チェックをテスト
        """
        try:
            self.debug_helper.debug_step("availability_check", "空き状況チェックテスト開始")
            
            # AvailabilityCheckerの作成
            availability_checker = AvailabilityChecker(self.driver, self.config)
            
            # カレンダー全体をスキャン
            logger.info("📅 カレンダー全体をスキャンして空きを探します")
            available_dates = availability_checker.scan_calendar_for_availability()
            
            if available_dates:
                logger.info(f"✅ {len(available_dates)}個の空き日を発見しました:")
                for date_info in available_dates:
                    logger.info(f"  - {date_info['day']}日: {date_info['text']}")
                    
                self.debug_helper.debug_step("availability_found", f"{len(available_dates)}個の空きを発見")
            else:
                logger.info("❌ 空きは見つかりませんでした")
                self.debug_helper.debug_step("no_availability", "空きなし")
            
        except Exception as e:
            logger.error(f"空き状況チェックテストエラー: {e}")
    
    def test_full_workflow(self):
        """
        ログイン → 空き状況チェックの完全なワークフローをテスト
        """
        try:
            self.debug_helper.debug_step("full_workflow", "完全ワークフローテスト開始")
            
            # ログインテスト
            logger.info("1️⃣ ログインテストを実行")
            if self.config.LOGIN_ID and self.config.LOGIN_PASSWORD:
                login_manager = LoginManager(self.driver, self.config)
                login_success = login_manager.login()
                
                if not login_success:
                    logger.error("ログインに失敗したため、ワークフローを終了します")
                    return
            else:
                logger.warning("ログイン情報が設定されていません")
                return
            
            # 空き状況チェックテスト
            logger.info("2️⃣ 空き状況チェックを実行")
            availability_checker = AvailabilityChecker(self.driver, self.config)
            available_dates = availability_checker.scan_calendar_for_availability()
            
            # 結果サマリー
            logger.info("🎯 === ワークフロー実行結果 ===")
            logger.info(f"✅ ログイン: 成功")
            logger.info(f"📊 空き状況: {len(available_dates)}個の空き日を発見")
            
            if available_dates:
                logger.info("📅 発見された空き日:")
                for date_info in available_dates[:5]:  # 最大5件表示
                    logger.info(f"  - {date_info['day']}日: {date_info['text']}")
                if len(available_dates) > 5:
                    logger.info(f"  - （他 {len(available_dates)-5}件）")
            
            self.debug_helper.debug_step("workflow_complete", "ワークフロー完了")
            
        except Exception as e:
            logger.error(f"ワークフローテストエラー: {e}")
    
    def interactive_debug_session(self):
        """
        対話的デバッグセッション
        """
        try:
            logger.info("🎮 対話的デバッグセッションを開始")
            self.debug_helper.interactive_element_selector()
        except Exception as e:
            logger.error(f"対話的デバッグセッションエラー: {e}")
    
    def run_debug_menu(self):
        """
        デバッグメニューを実行
        """
        try:
            print("\n🔍 === デバッグメニュー ===")
            print("1. 基本ナビゲーションテスト")
            print("2. ログインページアクセステスト")
            print("3. ログインフォーム分析")
            print("4. ログインプロセステスト")
            print("5. 空き状況チェックテスト")
            print("6. 完全ワークフローテスト（ログイン→空き確認）")
            print("7. 対話的デバッグセッション")
            print("8. 全テスト実行")
            print("9. 終了")
            
            while True:
                choice = input("\n選択してください (1-9): ").strip()
                
                if choice == '1':
                    self.test_basic_navigation()
                    
                elif choice == '2':
                    self.test_login_page_access()
                    
                elif choice == '3':
                    # まずログインページに移動
                    if self.driver.current_url != self.config.LOGIN_URL:
                        self.test_login_page_access()
                    self.analyze_login_form()
                    
                elif choice == '4':
                    # まずログインページに移動
                    if self.driver.current_url != self.config.LOGIN_URL:
                        self.test_login_page_access()
                    self.test_login_process()
                    
                elif choice == '5':
                    # まずログインしてから空き状況をチェック
                    if self.driver.current_url != self.config.LOGIN_URL:
                        self.test_login_page_access()
                    self.test_login_process()
                    self.test_availability_check()
                    
                elif choice == '6':
                    self.test_full_workflow()
                    
                elif choice == '7':
                    self.interactive_debug_session()
                    
                elif choice == '8':
                    # 全テスト実行
                    self.test_basic_navigation()
                    self.test_login_page_access()
                    self.analyze_login_form()
                    self.test_full_workflow()
                    
                elif choice == '9':
                    print("デバッグセッションを終了します")
                    break
                    
                else:
                    print("無効な選択です")
                    
        except KeyboardInterrupt:
            print("\nデバッグセッションを終了します")
        except Exception as e:
            logger.error(f"デバッグメニュー実行エラー: {e}")

def main():
    """
    デバッグメイン関数
    """
    debug_runner = DebugRunner()
    
    try:
        # デバッグ環境セットアップ
        debug_runner.setup_debug_environment()
        
        # コマンドライン引数の処理
        if len(sys.argv) > 1:
            test_name = sys.argv[1].lower()
            
            if test_name == 'nav':
                debug_runner.test_basic_navigation()
            elif test_name == 'login_page':
                debug_runner.test_login_page_access()
            elif test_name == 'analyze':
                debug_runner.test_login_page_access()
                debug_runner.analyze_login_form()
            elif test_name == 'login':
                debug_runner.test_login_page_access()
                debug_runner.test_login_process()
            elif test_name == 'interactive':
                debug_runner.interactive_debug_session()
            else:
                print(f"不明なテスト: {test_name}")
                print("使用可能なテスト: nav, login_page, analyze, login, interactive")
        else:
            # デバッグメニューを表示
            debug_runner.run_debug_menu()
            
    except Exception as e:
        logger.error(f"デバッグ実行エラー: {e}")
    finally:
        debug_runner.cleanup()

if __name__ == "__main__":
    main()
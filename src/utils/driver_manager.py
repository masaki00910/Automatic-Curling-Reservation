"""
Seleniumドライバー管理モジュール
ブラウザドライバーの初期化と管理
"""
import logging
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

logger = logging.getLogger(__name__)

class DriverManager:
    """
    Seleniumドライバーを管理するクラス
    """
    
    def __init__(self, config):
        """
        初期化
        
        Args:
            config: 設定クラスインスタンス
        """
        self.config = config
        self.driver = None
        
    def create_driver(self):
        """
        Chromeドライバーを作成する
        
        Returns:
            webdriver.Chrome: Chromeドライバーインスタンス
        """
        try:
            logger.info("Chromeドライバーの初期化を開始")
            
            # Chrome オプションの設定
            options = self._get_chrome_options()
            
            # ChromeDriverの自動管理
            service = Service(ChromeDriverManager().install())
            
            # ドライバーの作成
            self.driver = webdriver.Chrome(service=service, options=options)
            
            # タイムアウトの設定
            self.driver.set_page_load_timeout(self.config.PAGE_LOAD_TIMEOUT)
            self.driver.implicitly_wait(self.config.WAIT_TIMEOUT)
            
            logger.info("Chromeドライバーの初期化完了")
            return self.driver
            
        except Exception as e:
            logger.error(f"ドライバー作成エラー: {e}")
            raise
    
    def _get_chrome_options(self):
        """
        Chromeオプションを設定
        
        Returns:
            Options: Chromeオプション
        """
        options = Options()
        
        # ヘッドレスモードの設定
        if self.config.HEADLESS_MODE:
            options.add_argument('--headless')
            options.add_argument('--disable-gpu')
            logger.info("ヘッドレスモードで起動")
        
        # Docker環境用の設定
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        # その他の基本設定
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # ウィンドウサイズの設定
        options.add_argument('--window-size=1920,1080')
        
        # 言語設定
        options.add_argument('--lang=ja')
        
        # ログレベルの設定
        options.add_argument('--log-level=3')  # Fatal以上のみ表示
        
        # プロキシ設定（必要な場合）
        if hasattr(self.config, 'PROXY_URL') and self.config.PROXY_URL:
            options.add_argument(f'--proxy-server={self.config.PROXY_URL}')
        
        return options
    
    def quit_driver(self):
        """
        ドライバーを終了する
        """
        try:
            if self.driver:
                logger.info("ドライバーを終了します")
                self.driver.quit()
                self.driver = None
                logger.info("ドライバーを終了しました")
        except Exception as e:
            logger.error(f"ドライバー終了エラー: {e}")
    
    def restart_driver(self):
        """
        ドライバーを再起動する
        
        Returns:
            webdriver.Chrome: 新しいドライバーインスタンス
        """
        try:
            logger.info("ドライバーを再起動します")
            self.quit_driver()
            return self.create_driver()
        except Exception as e:
            logger.error(f"ドライバー再起動エラー: {e}")
            raise
    
    def take_screenshot(self, filename="screenshot.png"):
        """
        スクリーンショットを撮る
        
        Args:
            filename: 保存ファイル名
            
        Returns:
            bool: 成功時True
        """
        try:
            if self.driver:
                filepath = f"logs/{filename}"
                self.driver.save_screenshot(filepath)
                logger.info(f"スクリーンショットを保存: {filepath}")
                return True
            return False
        except Exception as e:
            logger.error(f"スクリーンショット保存エラー: {e}")
            return False
    
    def get_page_source(self):
        """
        現在のページソースを取得
        
        Returns:
            str: ページソース
        """
        try:
            if self.driver:
                return self.driver.page_source
            return None
        except Exception as e:
            logger.error(f"ページソース取得エラー: {e}")
            return None
    
    def __enter__(self):
        """
        with文での使用をサポート
        """
        self.create_driver()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        with文終了時の処理
        """
        self.quit_driver()
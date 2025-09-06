"""
設定ファイル
環境変数や定数の管理を行う
"""
import os
from dotenv import load_dotenv

# .envファイルを読み込み
load_dotenv()

class Config:
    """
    アプリケーション全体の設定を管理するクラス
    """
    
    # サイトの基本情報
    SITE_URL = os.getenv('SITE_URL', 'https://example.com')
    LOGIN_URL = os.getenv('LOGIN_URL', 'https://example.com/login')
    
    # ログイン認証情報
    LOGIN_ID = os.getenv('LOGIN_ID', '')
    LOGIN_PASSWORD = os.getenv('LOGIN_PASSWORD', '')
    
    # 予約設定
    RESERVATION_DAY = int(os.getenv('RESERVATION_DAY', '1'))  # 毎月の予約日（1-31）
    RESERVATION_TIME = os.getenv('RESERVATION_TIME', '09:00')  # 予約実行時刻
    TARGET_DATE_OFFSET = int(os.getenv('TARGET_DATE_OFFSET', '30'))  # 何日先の予約を取るか
    
    # 監視設定
    CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '300'))  # 空き状況チェック間隔（秒）
    MONITOR_START_TIME = os.getenv('MONITOR_START_TIME', '08:00')  # 監視開始時刻
    MONITOR_END_TIME = os.getenv('MONITOR_END_TIME', '22:00')  # 監視終了時刻
    
    # Selenium設定
    HEADLESS_MODE = os.getenv('HEADLESS_MODE', 'true').lower() == 'true'
    WAIT_TIMEOUT = int(os.getenv('WAIT_TIMEOUT', '10'))  # 要素待機タイムアウト（秒）
    PAGE_LOAD_TIMEOUT = int(os.getenv('PAGE_LOAD_TIMEOUT', '30'))  # ページ読み込みタイムアウト（秒）
    
    # ログ設定
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/reservation.log')
    
    # リトライ設定
    MAX_RETRY = int(os.getenv('MAX_RETRY', '3'))  # 最大リトライ回数
    RETRY_DELAY = int(os.getenv('RETRY_DELAY', '5'))  # リトライ間隔（秒）
    
    # デバッグ設定
    DEBUG_MODE = os.getenv('DEBUG_MODE', 'false').lower() == 'true'
    STEP_BY_STEP = os.getenv('STEP_BY_STEP', 'false').lower() == 'true'  # ステップ実行モード
    SAVE_SCREENSHOTS = os.getenv('SAVE_SCREENSHOTS', 'false').lower() == 'true'
    SAVE_PAGE_SOURCE = os.getenv('SAVE_PAGE_SOURCE', 'false').lower() == 'true'
    
    @classmethod
    def validate(cls):
        """
        設定値の検証を行う
        必須項目が設定されているかチェック
        """
        errors = []
        
        if not cls.LOGIN_ID:
            errors.append("LOGIN_ID is not set")
        if not cls.LOGIN_PASSWORD:
            errors.append("LOGIN_PASSWORD is not set")
        if not cls.SITE_URL:
            errors.append("SITE_URL is not set")
        
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
        
        return True
"""
予約システムメイン実行ファイル
カーリング場の自動予約システムを実行
"""
import sys
import time
import schedule
from datetime import datetime, date, timedelta
from config import Config
from src.utils import DriverManager, setup_logger
from src.auth import LoginManager
from src.monitoring import AvailabilityChecker
from src.reservation import ReservationExecutor

# ロガーの設定
logger = None

class ReservationBot:
    """
    予約ボットのメインクラス
    """
    
    def __init__(self):
        """
        初期化処理
        """
        global logger
        
        # 設定の検証
        Config.validate()
        
        # ログの設定
        logger = setup_logger(Config)
        
        self.config = Config
        self.driver_manager = None
        self.login_manager = None
        self.availability_checker = None
        self.reservation_executor = None
        
        logger.info("予約ボットを初期化しました")
    
    def setup(self):
        """
        システムのセットアップ
        各マネージャーのインスタンスを作成
        """
        try:
            logger.info("システムのセットアップを開始")
            
            # ドライバーマネージャーの作成
            self.driver_manager = DriverManager(self.config)
            driver = self.driver_manager.create_driver()
            
            # 各マネージャーの作成
            self.login_manager = LoginManager(driver, self.config)
            self.availability_checker = AvailabilityChecker(driver, self.config)
            self.reservation_executor = ReservationExecutor(driver, self.config)
            
            logger.info("システムのセットアップ完了")
            
        except Exception as e:
            logger.error(f"システムのセットアップに失敗: {e}")
            raise
    
    def cleanup(self):
        """
        システムのクリーンアップ
        """
        try:
            if self.driver_manager:
                self.driver_manager.quit_driver()
            logger.info("システムのクリーンアップ完了")
        except Exception as e:
            logger.error(f"クリーンアップエラー: {e}")
    
    def login(self):
        """
        サイトにログイン
        
        Returns:
            bool: ログイン成功時True
        """
        try:
            logger.info("ログイン処理開始")
            
            # 既にログイン済みかチェック
            if self.login_manager.is_logged_in():
                logger.info("既にログイン済みです")
                return True
            
            # ログイン実行
            success = self.login_manager.login()
            
            if success:
                logger.info("ログインに成功しました")
            else:
                logger.error("ログインに失敗しました")
                
            return success
            
        except Exception as e:
            logger.error(f"ログイン処理エラー: {e}")
            return False
    
    def check_availability_once(self):
        """
        空き状況を一度だけチェック
        """
        try:
            logger.info("空き状況の単発チェック開始")
            
            # ログイン
            if not self.login():
                return
            
            # チェック対象日の計算
            target_date = date.today() + timedelta(days=self.config.TARGET_DATE_OFFSET)
            
            # 空き状況チェック
            result = self.availability_checker.check_availability(target_date)
            
            logger.info(f"チェック結果: {result}")
            
            if result['available']:
                logger.info(f"空きを検出: {len(result['slots'])}件")
                for slot in result['slots']:
                    logger.info(f"  - {slot}")
            else:
                logger.info("空きなし")
                
        except Exception as e:
            logger.error(f"空き状況チェックエラー: {e}")
    
    def monitor_availability(self):
        """
        空き状況を継続的に監視
        """
        try:
            logger.info("空き状況の継続監視開始")
            
            # ログイン
            if not self.login():
                return
            
            # 監視対象日のリスト
            target_dates = []
            for i in range(self.config.TARGET_DATE_OFFSET, self.config.TARGET_DATE_OFFSET + 7):
                target_dates.append(date.today() + timedelta(days=i))
            
            logger.info(f"監視対象日: {target_dates}")
            
            # 空き検出時のコールバック
            def on_availability_found(result):
                logger.info(f"空きを検出しました: {result}")
                
                # 自動予約が有効な場合は予約を実行
                if hasattr(self.config, 'AUTO_RESERVE') and self.config.AUTO_RESERVE:
                    self.make_reservation_from_availability(result)
            
            # 監視開始
            self.availability_checker.monitor_availability(
                target_dates, 
                callback=on_availability_found
            )
            
        except Exception as e:
            logger.error(f"空き状況監視エラー: {e}")
    
    def make_reservation_from_availability(self, availability_result):
        """
        空き情報から予約を実行
        
        Args:
            availability_result: 空き状況チェックの結果
        """
        try:
            if not availability_result['available'] or not availability_result['slots']:
                logger.warning("予約可能な枠がありません")
                return
            
            # 最初の空き枠で予約を実行
            slot = availability_result['slots'][0]
            target_date = datetime.strptime(availability_result['date'], '%Y-%m-%d').date()
            time_slot = slot.get('time', '')
            
            logger.info(f"予約を実行します: {target_date} {time_slot}")
            
            # 追加情報の準備
            additional_info = {
                'num_people': getattr(self.config, 'DEFAULT_NUM_PEOPLE', 1),
                'purpose': getattr(self.config, 'DEFAULT_PURPOSE', 'カーリング'),
                'notes': getattr(self.config, 'DEFAULT_NOTES', '')
            }
            
            # 予約実行
            result = self.reservation_executor.make_reservation(
                target_date, time_slot, additional_info
            )
            
            if result['success']:
                logger.info(f"予約成功: {result}")
            else:
                logger.error(f"予約失敗: {result}")
                
        except Exception as e:
            logger.error(f"予約実行エラー: {e}")
    
    def scheduled_reservation(self):
        """
        スケジュール予約（月1回の定期予約）
        """
        try:
            logger.info("定期予約を開始")
            
            # ログイン
            if not self.login():
                return
            
            # 予約対象日の計算（指定日数先）
            target_date = date.today() + timedelta(days=self.config.TARGET_DATE_OFFSET)
            
            # まず空き状況をチェック
            availability = self.availability_checker.check_availability(target_date)
            
            if not availability['available']:
                logger.warning(f"{target_date} に空きがありません")
                return
            
            # 利用可能な最初の枠で予約
            slot = availability['slots'][0]
            time_slot = slot.get('time', '')
            
            # 予約実行
            additional_info = {
                'num_people': getattr(self.config, 'DEFAULT_NUM_PEOPLE', 1),
                'purpose': getattr(self.config, 'DEFAULT_PURPOSE', 'カーリング'),
                'notes': getattr(self.config, 'DEFAULT_NOTES', '')
            }
            
            result = self.reservation_executor.make_reservation(
                target_date, time_slot, additional_info
            )
            
            if result['success']:
                logger.info(f"定期予約成功: {result}")
            else:
                logger.error(f"定期予約失敗: {result}")
                
        except Exception as e:
            logger.error(f"定期予約エラー: {e}")
    
    def run_interactive(self):
        """
        対話型モードで実行
        """
        try:
            print("=== カーリング場予約システム ===")
            print("1. 空き状況チェック")
            print("2. 空き状況監視")
            print("3. 定期予約のスケジュール開始")
            print("4. 終了")
            
            while True:
                choice = input("\n選択してください (1-4): ").strip()
                
                if choice == '1':
                    self.setup()
                    self.check_availability_once()
                    self.cleanup()
                    
                elif choice == '2':
                    self.setup()
                    try:
                        self.monitor_availability()
                    except KeyboardInterrupt:
                        logger.info("監視を停止しました")
                    finally:
                        self.cleanup()
                        
                elif choice == '3':
                    print(f"定期予約スケジュール開始")
                    print(f"毎月{self.config.RESERVATION_DAY}日の{self.config.RESERVATION_TIME}に実行")
                    self.run_scheduled()
                    
                elif choice == '4':
                    print("システムを終了します")
                    break
                    
                else:
                    print("無効な選択です")
                    
        except KeyboardInterrupt:
            print("\nシステムを終了します")
        except Exception as e:
            logger.error(f"対話型モード実行エラー: {e}")
    
    def run_scheduled(self):
        """
        スケジュールモードで実行
        定期的な予約を実行
        """
        try:
            logger.info("スケジュールモードを開始")
            
            # 毎月指定日の指定時刻にスケジュール
            schedule_time = f"{self.config.RESERVATION_TIME}"
            
            # テスト用：毎分実行（本番では削除）
            # schedule.every().minute.do(self._scheduled_job)
            
            # 毎月実行のスケジュール設定
            schedule.every().month.do(self._scheduled_job)
            
            logger.info(f"スケジュール設定完了: 毎月{self.config.RESERVATION_DAY}日 {schedule_time}")
            
            # スケジュール実行ループ
            while True:
                schedule.run_pending()
                time.sleep(60)  # 1分間隔でチェック
                
        except KeyboardInterrupt:
            logger.info("スケジュール実行を停止しました")
        except Exception as e:
            logger.error(f"スケジュール実行エラー: {e}")
    
    def _scheduled_job(self):
        """
        スケジュール実行ジョブ
        """
        try:
            logger.info("スケジュールジョブを実行")
            
            # 今日が指定日かチェック
            today = date.today()
            if today.day != self.config.RESERVATION_DAY:
                logger.info(f"今日({today.day}日)は予約実行日({self.config.RESERVATION_DAY}日)ではありません")
                return
            
            # システムセットアップ
            self.setup()
            
            try:
                # 定期予約実行
                self.scheduled_reservation()
            finally:
                # クリーンアップ
                self.cleanup()
                
        except Exception as e:
            logger.error(f"スケジュールジョブエラー: {e}")

def main():
    """
    メイン関数
    """
    try:
        bot = ReservationBot()
        
        # コマンドライン引数の処理
        if len(sys.argv) > 1:
            mode = sys.argv[1].lower()
            
            if mode == 'check':
                # 空き状況チェックモード
                bot.setup()
                try:
                    bot.check_availability_once()
                finally:
                    bot.cleanup()
                    
            elif mode == 'monitor':
                # 監視モード
                bot.setup()
                try:
                    bot.monitor_availability()
                except KeyboardInterrupt:
                    logger.info("監視を停止しました")
                finally:
                    bot.cleanup()
                    
            elif mode == 'schedule':
                # スケジュールモード
                bot.run_scheduled()
                
            else:
                print(f"不明なモード: {mode}")
                print("使用可能なモード: check, monitor, schedule")
                
        else:
            # 対話型モード
            bot.run_interactive()
            
    except Exception as e:
        if logger:
            logger.error(f"メイン実行エラー: {e}")
        else:
            print(f"エラー: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
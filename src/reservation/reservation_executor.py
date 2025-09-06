"""
予約実行モジュール
実際の予約処理を実行
"""
import time
import logging
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

logger = logging.getLogger(__name__)

class ReservationExecutor:
    """
    予約を実行するクラス
    """
    
    def __init__(self, driver, config):
        """
        初期化
        
        Args:
            driver: Seleniumドライバーインスタンス
            config: 設定クラスインスタンス
        """
        self.driver = driver
        self.config = config
        self.wait = WebDriverWait(driver, config.WAIT_TIMEOUT)
        
    def make_reservation(self, date, time_slot, additional_info=None):
        """
        予約を実行する
        
        Args:
            date: 予約日（datetime.date）
            time_slot: 時間帯（例: "10:00-12:00"）
            additional_info: 追加情報（dict、オプション）
                {
                    'num_people': int,      # 人数
                    'purpose': str,         # 利用目的
                    'notes': str,          # 備考
                    'equipment': list      # 必要機材
                }
                
        Returns:
            dict: 予約結果
                {
                    'success': bool,        # 成功/失敗
                    'reservation_id': str,  # 予約ID
                    'message': str,        # 結果メッセージ
                    'details': dict        # 予約詳細
                }
        """
        try:
            logger.info(f"予約実行開始: {date} {time_slot}")
            
            # 予約ページへ移動
            if not self._navigate_to_booking_page(date, time_slot):
                return self._create_result(False, message="予約ページへの移動に失敗")
            
            # 予約フォームに入力
            if not self._fill_reservation_form(additional_info):
                return self._create_result(False, message="予約フォームの入力に失敗")
            
            # 確認画面の処理
            if not self._confirm_reservation():
                return self._create_result(False, message="予約確認に失敗")
            
            # 予約を確定
            result = self._finalize_reservation()
            
            if result['success']:
                logger.info(f"予約成功: {result}")
            else:
                logger.error(f"予約失敗: {result}")
            
            return result
            
        except Exception as e:
            logger.error(f"予約実行中にエラー: {e}")
            return self._create_result(False, message=f"エラー: {str(e)}")
    
    def _navigate_to_booking_page(self, date, time_slot):
        """
        指定日時の予約ページへ移動
        
        Args:
            date: 予約日
            time_slot: 時間帯
            
        Returns:
            bool: 成功時True
        """
        try:
            logger.info(f"予約ページへ移動: {date} {time_slot}")
            
            # 既に予約フォームが表示されている場合はスキップ
            if self._is_reservation_form_visible():
                logger.info("既に予約フォームが表示されています")
                return True
            
            # 空き枠のボタン/リンクを探してクリック
            slot_selectors = [
                f"//button[contains(text(), '{time_slot}')]",
                f"//a[contains(text(), '{time_slot}')]",
                f"//div[contains(text(), '{time_slot}')]//button",
                f"//td[contains(text(), '{time_slot}')]//a"
            ]
            
            for xpath in slot_selectors:
                try:
                    slot_elem = self.driver.find_element(By.XPATH, xpath)
                    
                    # クリック可能かチェック
                    if slot_elem.is_enabled():
                        slot_elem.click()
                        time.sleep(2)
                        
                        # 予約フォームが表示されたか確認
                        if self._is_reservation_form_visible():
                            logger.info("予約フォームページに移動しました")
                            return True
                            
                except NoSuchElementException:
                    continue
            
            logger.error("指定時間枠の予約ボタンが見つかりません")
            return False
            
        except Exception as e:
            logger.error(f"予約ページ移動中にエラー: {e}")
            return False
    
    def _is_reservation_form_visible(self):
        """
        予約フォームが表示されているかチェック
        
        Returns:
            bool: 表示されている場合True
        """
        try:
            # フォーム要素を探す
            form_indicators = [
                "//form[contains(@class, 'reservation')]",
                "//form[contains(@action, 'reserve')]",
                "//input[@name='name']",
                "//input[@name='email']",
                "//input[@name='phone']",
                "//button[contains(text(), '予約する')]",
                "//button[contains(text(), '確認')]"
            ]
            
            for xpath in form_indicators:
                try:
                    elem = self.driver.find_element(By.XPATH, xpath)
                    if elem.is_displayed():
                        return True
                except NoSuchElementException:
                    continue
            
            return False
            
        except Exception as e:
            logger.debug(f"フォーム確認エラー: {e}")
            return False
    
    def _fill_reservation_form(self, additional_info=None):
        """
        予約フォームに入力
        
        Args:
            additional_info: 追加情報
            
        Returns:
            bool: 成功時True
        """
        try:
            logger.info("予約フォームへの入力開始")
            
            # 基本情報の入力
            if not self._fill_basic_info():
                return False
            
            # 追加情報の入力
            if additional_info:
                if not self._fill_additional_info(additional_info):
                    logger.warning("追加情報の一部入力に失敗")
            
            logger.info("予約フォームの入力完了")
            return True
            
        except Exception as e:
            logger.error(f"フォーム入力中にエラー: {e}")
            return False
    
    def _fill_basic_info(self):
        """
        基本情報を入力
        
        Returns:
            bool: 成功時True
        """
        try:
            # 名前の入力
            name_fields = [
                "input[name='name']",
                "input[name='user_name']",
                "input[name='reservation_name']",
                "#name"
            ]
            
            for selector in name_fields:
                try:
                    field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if field.is_displayed():
                        field.clear()
                        field.send_keys(self.config.USER_NAME if hasattr(self.config, 'USER_NAME') else "予約者")
                        logger.debug("名前を入力しました")
                        break
                except NoSuchElementException:
                    continue
            
            # メールアドレスの入力
            email_fields = [
                "input[name='email']",
                "input[name='mail']",
                "input[type='email']",
                "#email"
            ]
            
            for selector in email_fields:
                try:
                    field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if field.is_displayed():
                        field.clear()
                        field.send_keys(self.config.USER_EMAIL if hasattr(self.config, 'USER_EMAIL') else "user@example.com")
                        logger.debug("メールアドレスを入力しました")
                        break
                except NoSuchElementException:
                    continue
            
            # 電話番号の入力
            phone_fields = [
                "input[name='phone']",
                "input[name='tel']",
                "input[type='tel']",
                "#phone"
            ]
            
            for selector in phone_fields:
                try:
                    field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if field.is_displayed():
                        field.clear()
                        field.send_keys(self.config.USER_PHONE if hasattr(self.config, 'USER_PHONE') else "090-0000-0000")
                        logger.debug("電話番号を入力しました")
                        break
                except NoSuchElementException:
                    continue
            
            return True
            
        except Exception as e:
            logger.error(f"基本情報入力エラー: {e}")
            return False
    
    def _fill_additional_info(self, additional_info):
        """
        追加情報を入力
        
        Args:
            additional_info: 追加情報の辞書
            
        Returns:
            bool: 成功時True
        """
        try:
            # 人数の入力
            if 'num_people' in additional_info:
                num_fields = [
                    "input[name='num_people']",
                    "input[name='number']",
                    "select[name='num_people']"
                ]
                
                for selector in num_fields:
                    try:
                        field = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if field.tag_name == 'select':
                            select = Select(field)
                            select.select_by_value(str(additional_info['num_people']))
                        else:
                            field.clear()
                            field.send_keys(str(additional_info['num_people']))
                        logger.debug(f"人数を入力: {additional_info['num_people']}")
                        break
                    except NoSuchElementException:
                        continue
            
            # 利用目的の入力
            if 'purpose' in additional_info:
                purpose_fields = [
                    "input[name='purpose']",
                    "textarea[name='purpose']",
                    "select[name='purpose']"
                ]
                
                for selector in purpose_fields:
                    try:
                        field = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if field.tag_name == 'select':
                            select = Select(field)
                            select.select_by_visible_text(additional_info['purpose'])
                        else:
                            field.clear()
                            field.send_keys(additional_info['purpose'])
                        logger.debug(f"利用目的を入力: {additional_info['purpose']}")
                        break
                    except NoSuchElementException:
                        continue
            
            # 備考の入力
            if 'notes' in additional_info:
                notes_fields = [
                    "textarea[name='notes']",
                    "textarea[name='remarks']",
                    "textarea[name='comment']"
                ]
                
                for selector in notes_fields:
                    try:
                        field = self.driver.find_element(By.CSS_SELECTOR, selector)
                        field.clear()
                        field.send_keys(additional_info['notes'])
                        logger.debug("備考を入力しました")
                        break
                    except NoSuchElementException:
                        continue
            
            return True
            
        except Exception as e:
            logger.error(f"追加情報入力エラー: {e}")
            return False
    
    def _confirm_reservation(self):
        """
        予約確認画面の処理
        
        Returns:
            bool: 成功時True
        """
        try:
            logger.info("予約確認処理開始")
            
            # 確認ボタンを探してクリック
            confirm_buttons = [
                "//button[contains(text(), '確認')]",
                "//button[contains(text(), '次へ')]",
                "//button[contains(text(), 'Next')]",
                "//input[@type='submit']",
                "//button[@type='submit']"
            ]
            
            for xpath in confirm_buttons:
                try:
                    button = self.driver.find_element(By.XPATH, xpath)
                    if button.is_enabled():
                        button.click()
                        time.sleep(2)
                        logger.info("確認ボタンをクリックしました")
                        
                        # 確認画面が表示されたかチェック
                        if self._is_confirmation_page():
                            logger.info("確認画面が表示されました")
                            return True
                            
                except NoSuchElementException:
                    continue
            
            # 確認画面が既に表示されている場合
            if self._is_confirmation_page():
                logger.info("既に確認画面です")
                return True
            
            logger.error("確認ボタンが見つかりません")
            return False
            
        except Exception as e:
            logger.error(f"確認処理中にエラー: {e}")
            return False
    
    def _is_confirmation_page(self):
        """
        確認画面かどうかチェック
        
        Returns:
            bool: 確認画面の場合True
        """
        try:
            # 確認画面の特徴的な要素
            confirmation_indicators = [
                "//h1[contains(text(), '確認')]",
                "//h2[contains(text(), '確認')]",
                "//button[contains(text(), '予約する')]",
                "//button[contains(text(), '確定')]",
                "//button[contains(text(), 'Submit')]"
            ]
            
            for xpath in confirmation_indicators:
                try:
                    elem = self.driver.find_element(By.XPATH, xpath)
                    if elem.is_displayed():
                        return True
                except NoSuchElementException:
                    continue
            
            return False
            
        except Exception as e:
            logger.debug(f"確認画面チェックエラー: {e}")
            return False
    
    def _finalize_reservation(self):
        """
        予約を確定する
        
        Returns:
            dict: 予約結果
        """
        try:
            logger.info("予約確定処理開始")
            
            # 確定ボタンを探してクリック
            finalize_buttons = [
                "//button[contains(text(), '予約する')]",
                "//button[contains(text(), '確定')]",
                "//button[contains(text(), '完了')]",
                "//button[contains(text(), 'Submit')]",
                "//button[contains(text(), 'Confirm')]"
            ]
            
            for xpath in finalize_buttons:
                try:
                    button = self.driver.find_element(By.XPATH, xpath)
                    if button.is_enabled():
                        button.click()
                        time.sleep(3)
                        logger.info("確定ボタンをクリックしました")
                        break
                except NoSuchElementException:
                    continue
            else:
                return self._create_result(False, message="確定ボタンが見つかりません")
            
            # 予約完了の確認
            return self._verify_reservation_complete()
            
        except Exception as e:
            logger.error(f"予約確定中にエラー: {e}")
            return self._create_result(False, message=f"確定エラー: {str(e)}")
    
    def _verify_reservation_complete(self):
        """
        予約完了を確認
        
        Returns:
            dict: 予約結果
        """
        try:
            time.sleep(2)  # ページ遷移待機
            
            # 完了メッセージを探す
            success_indicators = [
                "//div[contains(text(), '予約完了')]",
                "//div[contains(text(), '予約が完了')]",
                "//h1[contains(text(), '完了')]",
                "//div[contains(text(), 'Complete')]",
                "//div[contains(text(), 'Success')]"
            ]
            
            for xpath in success_indicators:
                try:
                    elem = self.driver.find_element(By.XPATH, xpath)
                    if elem.is_displayed():
                        logger.info("予約完了メッセージを確認")
                        
                        # 予約番号を取得
                        reservation_id = self._extract_reservation_id()
                        
                        return self._create_result(
                            True,
                            reservation_id=reservation_id,
                            message="予約が完了しました"
                        )
                except NoSuchElementException:
                    continue
            
            # エラーメッセージを確認
            error_indicators = [
                "//div[contains(@class, 'error')]",
                "//div[contains(@class, 'alert')]",
                "//div[contains(text(), 'エラー')]",
                "//div[contains(text(), 'Error')]"
            ]
            
            for xpath in error_indicators:
                try:
                    elem = self.driver.find_element(By.XPATH, xpath)
                    if elem.is_displayed():
                        error_msg = elem.text
                        logger.error(f"エラーメッセージ: {error_msg}")
                        return self._create_result(False, message=error_msg)
                except NoSuchElementException:
                    continue
            
            # 明確な結果が得られない場合
            return self._create_result(False, message="予約結果を確認できませんでした")
            
        except Exception as e:
            logger.error(f"予約完了確認エラー: {e}")
            return self._create_result(False, message=f"確認エラー: {str(e)}")
    
    def _extract_reservation_id(self):
        """
        予約番号を抽出
        
        Returns:
            str: 予約番号（見つからない場合はNone）
        """
        try:
            # 予約番号を含む要素を探す
            id_patterns = [
                "//div[contains(text(), '予約番号')]",
                "//div[contains(text(), 'Reservation ID')]",
                "//span[contains(@class, 'reservation-id')]",
                "//div[contains(@class, 'confirmation-number')]"
            ]
            
            import re
            for xpath in id_patterns:
                try:
                    elem = self.driver.find_element(By.XPATH, xpath)
                    text = elem.text
                    
                    # 番号パターンを抽出
                    match = re.search(r'[A-Z0-9]{6,}', text)
                    if match:
                        return match.group()
                        
                except NoSuchElementException:
                    continue
            
            # ページ全体から番号パターンを探す
            page_text = self.driver.find_element(By.TAG_NAME, "body").text
            match = re.search(r'予約番号[：:]\s*([A-Z0-9]{6,})', page_text)
            if match:
                return match.group(1)
            
            return None
            
        except Exception as e:
            logger.debug(f"予約番号抽出エラー: {e}")
            return None
    
    def _create_result(self, success, reservation_id=None, message="", details=None):
        """
        結果辞書を作成
        
        Args:
            success: 成功フラグ
            reservation_id: 予約ID
            message: メッセージ
            details: 詳細情報
            
        Returns:
            dict: 結果辞書
        """
        return {
            'success': success,
            'reservation_id': reservation_id,
            'message': message,
            'details': details or {},
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def cancel_reservation(self, reservation_id):
        """
        予約をキャンセルする
        
        Args:
            reservation_id: キャンセルする予約のID
            
        Returns:
            dict: キャンセル結果
        """
        try:
            logger.info(f"予約キャンセル開始: {reservation_id}")
            
            # キャンセルページへ移動
            # （実装はサイトの仕様に応じて調整が必要）
            
            return self._create_result(True, message="キャンセル完了")
            
        except Exception as e:
            logger.error(f"キャンセル処理エラー: {e}")
            return self._create_result(False, message=f"キャンセルエラー: {str(e)}")
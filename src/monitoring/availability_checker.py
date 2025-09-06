"""
空き状況監視モジュール
予約サイトの空き状況を定期的にチェック
"""
import time
import logging
from datetime import datetime, timedelta
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

logger = logging.getLogger(__name__)

class AvailabilityChecker:
    """
    空き状況を監視するクラス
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
        
    def check_availability(self, target_date, target_time_slot=None):
        """
        指定日時の空き状況をチェック
        
        Args:
            target_date: チェック対象日（datetime.date）
            target_time_slot: チェック対象時間帯（文字列、例："10:00-12:00"）
            
        Returns:
            dict: 空き状況情報
                {
                    'available': bool,  # 空きありの場合True
                    'date': str,       # 対象日
                    'time_slot': str,  # 時間帯
                    'slots': list,     # 利用可能な枠のリスト
                    'message': str     # 詳細メッセージ
                }
        """
        try:
            logger.info(f"空き状況チェック開始: {target_date} {target_time_slot or '全時間帯'}")
            
            # 予約ページ（お気に入り→カーリングスタジアム）へ移動
            logger.info("お気に入りページ経由でカーリングスタジアムページへ移動します...")
            if not self._navigate_to_reservation_page():
                return self._create_result(False, target_date, target_time_slot, 
                                         message="予約ページへの移動に失敗")
            
            # カレンダーで対象日を選択
            if not self._select_date(target_date):
                return self._create_result(False, target_date, target_time_slot,
                                         message="日付の選択に失敗")
            
            # 空き状況を取得
            available_slots = self._get_available_slots(target_date, target_time_slot)
            
            if available_slots:
                logger.info(f"空き枠を検出: {len(available_slots)}件")
                return self._create_result(True, target_date, target_time_slot,
                                         slots=available_slots,
                                         message=f"{len(available_slots)}件の空き枠があります")
            else:
                logger.info("空き枠なし")
                return self._create_result(False, target_date, target_time_slot,
                                         message="空き枠がありません")
                
        except Exception as e:
            logger.error(f"空き状況チェック中にエラー: {e}")
            return self._create_result(False, target_date, target_time_slot,
                                     message=f"エラー: {str(e)}")
    
    def _navigate_to_reservation_page(self):
        """
        予約ページへ移動（お気に入り → どうぎんカーリングスタジアム）
        
        Returns:
            bool: 成功時True、失敗時False
        """
        try:
            logger.info("🔍 お気に入りページへ移動します")
            
            # まずポップアップをスキップ
            self._skip_popups()
            
            # お気に入りページへ移動
            if not self._navigate_to_favorites():
                return False
            
            # どうぎんカーリングスタジアムを選択
            if not self._select_curling_stadium():
                return False
                
            logger.info("✅ カーリングスタジアムページに移動完了")
            return True
            
        except Exception as e:
            logger.error(f"予約ページへの移動中にエラー: {e}")
            return False
    
    def _skip_popups(self):
        """
        使用方法などのポップアップをスキップ
        """
        try:
            # 一般的なポップアップの閉じるボタンを探す
            popup_close_selectors = [
                "//button[contains(text(), '閉じる')]",
                "//button[contains(text(), 'Close')]",
                "//button[contains(text(), '×')]",
                "//a[contains(text(), '閉じる')]",
                "//div[@class='close']//button",
                "//span[@class='close']",
                ".modal-close",
                ".popup-close",
                ".dialog-close"
            ]
            
            for selector in popup_close_selectors:
                try:
                    if selector.startswith("//"):
                        elements = self.driver.find_elements(By.XPATH, selector)
                    else:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    for element in elements:
                        if element.is_displayed():
                            element.click()
                            time.sleep(1)
                            logger.info("ポップアップを閉じました")
                            break
                except:
                    continue
                    
        except Exception as e:
            logger.debug(f"ポップアップスキップエラー: {e}")
    
    def _navigate_to_favorites(self):
        """
        お気に入りページへ移動
        
        Returns:
            bool: 成功時True、失敗時False
        """
        try:
            # お気に入りのリンクを探す
            favorites_selectors = [
                "//a[contains(text(), 'お気に入り')]",
                "//a[contains(text(), 'Favorites')]",
                "//a[contains(text(), 'Favourite')]",
                "//a[contains(@href, 'favorite')]",
                "//a[contains(@href, 'bookmark')]",
                "//li[contains(@class, 'favorite')]//a",
                "//nav//a[contains(text(), 'お気に入り')]"
            ]
            
            for xpath in favorites_selectors:
                try:
                    favorite_link = self.driver.find_element(By.XPATH, xpath)
                    if favorite_link.is_displayed():
                        favorite_link.click()
                        time.sleep(2)
                        logger.info("✅ お気に入りページに移動しました")
                        return True
                except NoSuchElementException:
                    continue
            
            logger.error("❌ お気に入りページへのリンクが見つかりません")
            return False
            
        except Exception as e:
            logger.error(f"お気に入りページへの移動エラー: {e}")
            return False
    
    def _select_curling_stadium(self):
        """
        どうぎんカーリングスタジアムを選択
        
        Returns:
            bool: 成功時True、失敗時False
        """
        try:
            logger.info("🔍 どうぎんカーリングスタジアムを探しています...")
            
            # どうぎんカーリングスタジアムのリンクを探す
            stadium_selectors = [
                "//a[contains(text(), 'どうぎんカーリングスタジアム')]",
                "//a[contains(text(), 'カーリングスタジアム')]",
                "//a[contains(text(), 'カーリング')]",
                "//a[contains(text(), 'Curling')]",
                "//a[contains(@href, 'curling')]",
                "//div[contains(text(), 'どうぎんカーリングスタジアム')]//parent::*//a",
                "//li[contains(text(), 'カーリング')]//a"
            ]
            
            for xpath in stadium_selectors:
                try:
                    stadium_link = self.driver.find_element(By.XPATH, xpath)
                    if stadium_link.is_displayed():
                        logger.info(f"見つかった要素: {stadium_link.text}")
                        stadium_link.click()
                        time.sleep(2)
                        
                        # ポップアップがあればスキップ
                        self._skip_popups()
                        
                        logger.info("✅ どうぎんカーリングスタジアムを選択しました")
                        return True
                except NoSuchElementException:
                    continue
            
            # テキストでより詳細に検索
            all_links = self.driver.find_elements(By.TAG_NAME, "a")
            for link in all_links:
                try:
                    link_text = link.text.strip()
                    if ('カーリング' in link_text or 'curling' in link_text.lower()) and link.is_displayed():
                        logger.info(f"カーリング関連リンクを発見: {link_text}")
                        link.click()
                        time.sleep(2)
                        self._skip_popups()
                        logger.info("✅ カーリング関連施設を選択しました")
                        return True
                except:
                    continue
                    
            logger.error("❌ どうぎんカーリングスタジアムが見つかりません")
            return False
            
        except Exception as e:
            logger.error(f"カーリングスタジアム選択エラー: {e}")
            return False
    
    def _select_date(self, target_date):
        """
        カレンダーで日付を選択
        
        Args:
            target_date: 選択する日付（datetime.date）
            
        Returns:
            bool: 成功時True、失敗時False
        """
        try:
            # 日付文字列のフォーマット
            date_str = target_date.strftime("%Y-%m-%d")
            date_display = target_date.strftime("%Y年%m月%d日")
            
            # カレンダー要素を探す
            calendar_selectors = [
                f"//td[@data-date='{date_str}']",
                f"//div[@data-date='{date_str}']",
                f"//a[contains(@href, '{date_str}')]",
                f"//td[contains(text(), '{target_date.day}')]",
                f"//div[contains(text(), '{target_date.day}')]"
            ]
            
            for xpath in calendar_selectors:
                try:
                    date_elem = self.driver.find_element(By.XPATH, xpath)
                    
                    # 選択可能かチェック（disabled属性など）
                    if date_elem.get_attribute('disabled'):
                        logger.warning(f"{date_display}は選択できません")
                        return False
                    
                    date_elem.click()
                    time.sleep(1)
                    logger.info(f"{date_display}を選択しました")
                    return True
                    
                except NoSuchElementException:
                    continue
            
            # 日付入力フィールドがある場合
            date_input_selectors = [
                "input[type='date']",
                "input[name='date']",
                "input[name='reservation_date']"
            ]
            
            for selector in date_input_selectors:
                try:
                    date_input = self.driver.find_element(By.CSS_SELECTOR, selector)
                    date_input.clear()
                    date_input.send_keys(date_str)
                    logger.info(f"日付入力フィールドに{date_display}を入力しました")
                    return True
                except NoSuchElementException:
                    continue
            
            logger.error("日付選択要素が見つかりません")
            return False
            
        except Exception as e:
            logger.error(f"日付選択中にエラー: {e}")
            return False
    
    def _get_available_slots(self, target_date, target_time_slot=None):
        """
        利用可能な時間枠を取得
        
        Args:
            target_date: 対象日（datetime.date）
            target_time_slot: 特定の時間帯（省略可）
            
        Returns:
            list: 利用可能な時間枠のリスト
        """
        available_slots = []
        
        try:
            # 時間枠の要素を探す
            slot_selectors = [
                "//div[@class='time-slot']",
                "//td[@class='available']",
                "//button[contains(@class, 'reservation')]",
                "//a[contains(@class, 'book')]",
                "//div[contains(@class, 'slot')]"
            ]
            
            for xpath in slot_selectors:
                try:
                    slots = self.driver.find_elements(By.XPATH, xpath)
                    if slots:
                        break
                except:
                    continue
            else:
                slots = []
            
            for slot in slots:
                try:
                    # スロットの情報を取得
                    slot_info = self._extract_slot_info(slot)
                    
                    if not slot_info:
                        continue
                    
                    # 特定の時間帯指定がある場合はフィルタリング
                    if target_time_slot and target_time_slot not in slot_info.get('time', ''):
                        continue
                    
                    # 利用可能かチェック
                    if self._is_slot_available(slot):
                        available_slots.append(slot_info)
                        
                except Exception as e:
                    logger.debug(f"スロット情報の取得エラー: {e}")
                    continue
            
            return available_slots
            
        except Exception as e:
            logger.error(f"空き枠取得中にエラー: {e}")
            return []
    
    def _extract_slot_info(self, slot_element):
        """
        スロット要素から情報を抽出
        
        Args:
            slot_element: スロットのWebElement
            
        Returns:
            dict: スロット情報
        """
        try:
            info = {}
            
            # テキスト情報を取得
            text = slot_element.text.strip()
            if not text:
                return None
            
            # 時間情報を抽出（例: "10:00-12:00"）
            import re
            time_pattern = r'(\d{1,2}:\d{2})\s*[-~]\s*(\d{1,2}:\d{2})'
            time_match = re.search(time_pattern, text)
            
            if time_match:
                info['time'] = f"{time_match.group(1)}-{time_match.group(2)}"
                info['start_time'] = time_match.group(1)
                info['end_time'] = time_match.group(2)
            else:
                info['time'] = text
            
            # その他の属性を取得
            info['element_id'] = slot_element.get_attribute('id')
            info['class'] = slot_element.get_attribute('class')
            info['full_text'] = text
            
            return info
            
        except Exception as e:
            logger.debug(f"スロット情報抽出エラー: {e}")
            return None
    
    def _is_slot_available(self, slot_element):
        """
        スロットが利用可能かチェック（カレンダーの「○」マーク優先）
        
        Args:
            slot_element: チェック対象のWebElement
            
        Returns:
            bool: 利用可能な場合True
        """
        try:
            # まず「○」マークの存在をチェック（最優先）
            text = slot_element.text.strip()
            if '○' in text:
                logger.debug(f"空きマーク「○」を検出: {text}")
                return True
            
            # 「×」や「満」があれば利用不可
            if any(mark in text for mark in ['×', '満', '予約済']):
                logger.debug(f"満席マークを検出: {text}")
                return False
            
            # クラス名でチェック
            class_name = slot_element.get_attribute('class') or ''
            if any(word in class_name.lower() for word in ['unavailable', 'disabled', 'booked', 'full']):
                return False
            if any(word in class_name.lower() for word in ['available', 'free', 'open']):
                return True
            
            # disabled属性チェック
            if slot_element.get_attribute('disabled'):
                return False
            
            # その他のテキストパターンでチェック
            text_lower = text.lower()
            if any(word in text_lower for word in ['full', '不可']):
                return False
            if any(word in text_lower for word in ['空', 'available', '可', '予約可']):
                return True
            
            # リンクまたはクリック可能な要素は予約可能と判断
            tag_name = slot_element.tag_name.lower()
            if tag_name in ['a', 'button'] and slot_element.is_enabled():
                return True
            
            return False
            
        except Exception as e:
            logger.debug(f"利用可能チェックエラー: {e}")
            return False
    
    def scan_calendar_for_availability(self, month_offset=0):
        """
        カレンダー全体をスキャンして「○」マークのある日付を探す
        
        Args:
            month_offset: 何ヶ月先まで確認するか（0=今月、1=来月）
            
        Returns:
            list: 空きがある日付のリスト
        """
        available_dates = []
        
        try:
            logger.info(f"📅 カレンダーをスキャンします（{month_offset}ヶ月先）")
            
            # まず予約ページ（お気に入り→カーリングスタジアム）へ移動
            logger.info("予約ページへ移動します...")
            if not self._navigate_to_reservation_page():
                logger.error("予約ページへの移動に失敗しました")
                return available_dates
            
            # 月移動が必要な場合
            if month_offset > 0:
                self._navigate_to_month(month_offset)
            
            # カレンダーの全ての日付セルを取得
            calendar_selectors = [
                "//td[contains(@class, 'calendar')]",
                "//div[contains(@class, 'calendar-day')]",
                "//div[contains(@class, 'day')]",
                "//td[@class]",  # クラス属性を持つtd要素
                "//table//td"   # テーブル内の全td要素
            ]
            
            calendar_cells = []
            for selector in calendar_selectors:
                try:
                    cells = self.driver.find_elements(By.XPATH, selector)
                    if cells:
                        calendar_cells = cells
                        logger.info(f"カレンダーセルを発見: {len(cells)}個")
                        break
                except:
                    continue
            
            if not calendar_cells:
                logger.warning("カレンダーセルが見つかりません")
                return available_dates
            
            # 各セルをチェック
            for i, cell in enumerate(calendar_cells):
                try:
                    cell_text = cell.text.strip()
                    
                    # 日付らしい数字があるかチェック
                    if not any(char.isdigit() for char in cell_text):
                        continue
                    
                    # 「○」マークがあるかチェック
                    if '○' in cell_text:
                        # 日付を抽出
                        date_number = ''.join(filter(str.isdigit, cell_text.split('\n')[0]))
                        if date_number:
                            logger.info(f"✅ 空きを発見: {date_number}日 - {cell_text}")
                            
                            # セルをハイライト（デバッグ用）
                            try:
                                self._highlight_element(cell)
                            except:
                                pass
                            
                            available_dates.append({
                                'day': int(date_number),
                                'text': cell_text,
                                'element': cell
                            })
                    else:
                        # デバッグ用：全てのセルの内容をログ出力
                        if cell_text and any(char.isdigit() for char in cell_text):
                            logger.debug(f"日付セル {i}: {cell_text}")
                            
                except Exception as e:
                    logger.debug(f"セル {i} の処理エラー: {e}")
                    continue
            
            logger.info(f"📊 スキャン完了: {len(available_dates)}個の空き日を発見")
            return available_dates
            
        except Exception as e:
            logger.error(f"カレンダースキャンエラー: {e}")
            return available_dates
    
    def _navigate_to_month(self, month_offset):
        """
        指定した月に移動
        
        Args:
            month_offset: 移動する月数
        """
        try:
            for _ in range(month_offset):
                # 次月ボタンを探してクリック
                next_selectors = [
                    "//a[contains(text(), '次月')]",
                    "//button[contains(text(), '次月')]",
                    "//a[contains(text(), '→')]",
                    "//button[contains(text(), '→')]",
                    "//a[contains(@class, 'next')]",
                    "//button[contains(@class, 'next')]"
                ]
                
                clicked = False
                for selector in next_selectors:
                    try:
                        next_btn = self.driver.find_element(By.XPATH, selector)
                        if next_btn.is_displayed():
                            next_btn.click()
                            time.sleep(1)
                            clicked = True
                            break
                    except:
                        continue
                
                if not clicked:
                    logger.warning("次月ボタンが見つかりません")
                    break
                    
        except Exception as e:
            logger.error(f"月移動エラー: {e}")
    
    def _highlight_element(self, element):
        """
        要素をハイライト（デバッグ用）
        """
        try:
            self.driver.execute_script(
                "arguments[0].style.backgroundColor = 'yellow'; arguments[0].style.border = '3px solid red';",
                element
            )
            time.sleep(0.5)
        except:
            pass
    
    def _create_result(self, available, date, time_slot, slots=None, message=""):
        """
        結果辞書を作成
        
        Args:
            available: 空きありフラグ
            date: 対象日
            time_slot: 時間帯
            slots: 空き枠リスト
            message: メッセージ
            
        Returns:
            dict: 結果辞書
        """
        return {
            'available': available,
            'date': str(date),
            'time_slot': time_slot,
            'slots': slots or [],
            'message': message,
            'checked_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def monitor_availability(self, target_dates, callback=None):
        """
        複数の日付の空き状況を継続的に監視
        
        Args:
            target_dates: 監視対象の日付リスト
            callback: 空きを検出した時のコールバック関数
            
        Returns:
            None
        """
        try:
            logger.info(f"空き状況監視を開始: {len(target_dates)}日分")
            
            while True:
                # 監視時間帯のチェック
                if not self._is_monitoring_time():
                    logger.info("監視時間外です。待機中...")
                    time.sleep(60)
                    continue
                
                # 各日付をチェック
                for target_date in target_dates:
                    result = self.check_availability(target_date)
                    
                    if result['available']:
                        logger.info(f"空きを検出しました: {result}")
                        
                        # コールバック実行
                        if callback:
                            callback(result)
                    
                    # 次のチェックまで少し待機
                    time.sleep(5)
                
                # 設定された間隔で待機
                logger.info(f"{self.config.CHECK_INTERVAL}秒後に次のチェックを実行")
                time.sleep(self.config.CHECK_INTERVAL)
                
        except KeyboardInterrupt:
            logger.info("監視を終了します")
        except Exception as e:
            logger.error(f"監視中にエラー: {e}")
            raise
    
    def _is_monitoring_time(self):
        """
        現在時刻が監視時間帯内かチェック
        
        Returns:
            bool: 監視時間内の場合True
        """
        try:
            now = datetime.now()
            start_time = datetime.strptime(self.config.MONITOR_START_TIME, "%H:%M").time()
            end_time = datetime.strptime(self.config.MONITOR_END_TIME, "%H:%M").time()
            current_time = now.time()
            
            if start_time <= end_time:
                return start_time <= current_time <= end_time
            else:
                # 日をまたぐ場合
                return current_time >= start_time or current_time <= end_time
                
        except Exception as e:
            logger.error(f"監視時間チェックエラー: {e}")
            return True  # エラー時は監視を続行
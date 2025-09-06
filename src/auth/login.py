"""
ログイン機能モジュール
サイトへのログイン処理を管理
"""
import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

logger = logging.getLogger(__name__)

class LoginManager:
    """
    ログイン処理を管理するクラス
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
        
    def login(self):
        """
        サイトにログインする
        
        Returns:
            bool: ログイン成功時True、失敗時False
        """
        try:
            logger.info("ログイン処理を開始します")
            
            # ログインページへ移動
            self.driver.get(self.config.LOGIN_URL)
            logger.info(f"ログインページにアクセス: {self.config.LOGIN_URL}")
            
            # ページ読み込み待機
            time.sleep(2)
            
            # ログインIDとパスワードの入力
            if not self._input_credentials():
                return False
            
            # ログインボタンをクリック
            if not self._click_login_button():
                return False
            
            # ログイン成功の確認
            if self._verify_login():
                logger.info("ログインに成功しました")
                return True
            else:
                logger.error("ログイン後の確認に失敗しました")
                return False
                
        except Exception as e:
            logger.error(f"ログイン処理中にエラーが発生: {e}")
            return False
    
    def _input_credentials(self):
        """
        ログインIDとパスワードを入力する
        
        Returns:
            bool: 入力成功時True、失敗時False
        """
        try:
            # IDフィールドを探して入力（複数のセレクタを試行）
            id_selectors = [
                "input[name='login_id']",
                "input[name='username']",
                "input[name='user_id']",
                "input[type='text']",
                "#login_id",
                "#username"
            ]
            
            id_field = None
            for selector in id_selectors:
                try:
                    id_field = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not id_field:
                logger.error("ログインIDフィールドが見つかりません")
                return False
            
            id_field.clear()
            id_field.send_keys(self.config.LOGIN_ID)
            logger.info("ログインIDを入力しました")
            
            # パスワードフィールドを探して入力
            password_selectors = [
                "input[name='password']",
                "input[name='pass']",
                "input[type='password']",
                "#password"
            ]
            
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if not password_field:
                logger.error("パスワードフィールドが見つかりません")
                return False
            
            password_field.clear()
            password_field.send_keys(self.config.LOGIN_PASSWORD)
            logger.info("パスワードを入力しました")
            
            return True
            
        except Exception as e:
            logger.error(f"認証情報の入力中にエラー: {e}")
            return False
    
    def _click_login_button(self):
        """
        ログインボタンをクリックする
        
        Returns:
            bool: クリック成功時True、失敗時False
        """
        try:
            # まず全ての可能なボタン要素を詳しく調査
            logger.info("🔍 ログインボタンを探しています...")
            
            # 全てのボタンとinput要素を取得
            all_buttons = self.driver.find_elements(By.TAG_NAME, "button")
            all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
            all_links = self.driver.find_elements(By.TAG_NAME, "a")
            
            logger.info(f"見つかった要素: ボタン {len(all_buttons)}個, Input {len(all_inputs)}個, リンク {len(all_links)}個")
            
            # 各要素を詳しく調査
            candidates = []
            
            # ボタン要素の調査
            for i, button in enumerate(all_buttons):
                try:
                    text = button.text.strip()
                    button_type = button.get_attribute('type')
                    class_name = button.get_attribute('class')
                    id_attr = button.get_attribute('id')
                    
                    logger.info(f"Button {i+1}: text='{text}', type='{button_type}', class='{class_name}', id='{id_attr}'")
                    
                    # ログインらしいボタンを特定
                    if (text and ('ログイン' in text or 'login' in text.lower() or '送信' in text)) or \
                       (button_type == 'submit') or \
                       (class_name and ('login' in class_name.lower() or 'submit' in class_name.lower())):
                        candidates.append(('button', button, f"Button: {text}"))
                except Exception as e:
                    logger.debug(f"Button {i+1} analysis error: {e}")
            
            # Input要素の調査
            for i, input_elem in enumerate(all_inputs):
                try:
                    input_type = input_elem.get_attribute('type')
                    value = input_elem.get_attribute('value')
                    class_name = input_elem.get_attribute('class')
                    id_attr = input_elem.get_attribute('id')
                    
                    logger.info(f"Input {i+1}: type='{input_type}', value='{value}', class='{class_name}', id='{id_attr}'")
                    
                    # ログインらしいinputを特定
                    if input_type == 'submit' or \
                       (value and ('ログイン' in value or 'login' in value.lower() or '送信' in value)):
                        candidates.append(('input', input_elem, f"Input: {value}"))
                except Exception as e:
                    logger.debug(f"Input {i+1} analysis error: {e}")
            
            # 候補が見つからない場合はより広範囲に検索
            if not candidates:
                logger.info("🔍 標準的なログインボタンが見つかりません。より広範囲に検索します...")
                
                # フォーム内の全ての要素を確認
                try:
                    forms = self.driver.find_elements(By.TAG_NAME, "form")
                    for form_idx, form in enumerate(forms):
                        logger.info(f"Form {form_idx+1} 内の要素を調査...")
                        form_buttons = form.find_elements(By.TAG_NAME, "button")
                        form_inputs = form.find_elements(By.TAG_NAME, "input")
                        
                        for btn in form_buttons:
                            try:
                                if btn.is_displayed():
                                    candidates.append(('form_button', btn, f"Form button: {btn.text}"))
                            except:
                                pass
                                
                        for inp in form_inputs:
                            try:
                                if inp.is_displayed() and inp.get_attribute('type') in ['submit', 'button']:
                                    candidates.append(('form_input', inp, f"Form input: {inp.get_attribute('value')}"))
                            except:
                                pass
                except Exception as e:
                    logger.debug(f"Form analysis error: {e}")
            
            if not candidates:
                logger.error("❌ ログインボタンの候補が見つかりませんでした")
                # デバッグ情報をより詳細に出力
                logger.info("現在のページのHTML構造をチェックしてください")
                return False
            
            # 最初の候補をクリック
            logger.info(f"✅ ログインボタンの候補を発見: {len(candidates)}個")
            for i, (elem_type, element, description) in enumerate(candidates):
                logger.info(f"  候補 {i+1}: {description}")
            
            # 最も可能性の高い候補を選択
            login_button = candidates[0][1]  # 最初の候補
            logger.info(f"候補1を使用: {candidates[0][2]}")
            
            login_button.click()
            logger.info("✅ ログインボタンをクリックしました")
            
            # ログイン処理の完了を待つ
            time.sleep(3)
            
            return True
            
        except Exception as e:
            logger.error(f"ログインボタンのクリック中にエラー: {e}")
            return False
    
    def _verify_login(self):
        """
        ログイン成功を確認する
        
        Returns:
            bool: ログイン成功時True、失敗時False
        """
        try:
            # URLの変化を確認
            current_url = self.driver.current_url
            if self.config.LOGIN_URL not in current_url:
                logger.info("ログインページから遷移しました")
                return True
            
            # ログイン後の要素を確認（ログアウトボタンなど）
            logout_indicators = [
                "a:contains('ログアウト')",
                "button:contains('ログアウト')",
                "a:contains('Logout')",
                ".logout",
                "#logout"
            ]
            
            for selector in logout_indicators:
                try:
                    if ':contains' in selector:
                        quote_chars = '"\''
                        text = selector.split('contains(')[1].split(')')[0].strip(quote_chars)
                        xpath = f"//a[contains(text(), '{text}')]"
                        self.driver.find_element(By.XPATH, xpath)
                    else:
                        self.driver.find_element(By.CSS_SELECTOR, selector)
                    return True
                except NoSuchElementException:
                    continue
            
            # エラーメッセージの確認
            error_selectors = [".error", ".alert", ".message"]
            for selector in error_selectors:
                try:
                    error_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if error_elem.is_displayed():
                        logger.error(f"エラーメッセージを検出: {error_elem.text}")
                        return False
                except NoSuchElementException:
                    continue
            
            # デフォルトでTrueを返す（明確なエラーがない場合）
            return True
            
        except Exception as e:
            logger.error(f"ログイン確認中にエラー: {e}")
            return False
    
    def is_logged_in(self):
        """
        現在ログイン状態かを確認する
        
        Returns:
            bool: ログイン中True、未ログインFalse
        """
        try:
            # 現在のURLを確認
            current_url = self.driver.current_url
            
            # ログインページにいる場合は未ログイン
            if self.config.LOGIN_URL in current_url:
                return False
            
            # ログアウトボタンなどの存在確認
            logout_indicators = [
                "//a[contains(text(), 'ログアウト')]",
                "//button[contains(text(), 'ログアウト')]",
                "//a[contains(text(), 'Logout')]"
            ]
            
            for xpath in logout_indicators:
                try:
                    self.driver.find_element(By.XPATH, xpath)
                    return True
                except NoSuchElementException:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"ログイン状態の確認中にエラー: {e}")
            return False
    
    def logout(self):
        """
        ログアウトする
        
        Returns:
            bool: ログアウト成功時True、失敗時False
        """
        try:
            logger.info("ログアウト処理を開始します")
            
            # ログアウトリンク/ボタンを探す
            logout_selectors = [
                "//a[contains(text(), 'ログアウト')]",
                "//button[contains(text(), 'ログアウト')]",
                "//a[contains(text(), 'Logout')]"
            ]
            
            for xpath in logout_selectors:
                try:
                    logout_elem = self.driver.find_element(By.XPATH, xpath)
                    logout_elem.click()
                    logger.info("ログアウトしました")
                    return True
                except NoSuchElementException:
                    continue
            
            logger.warning("ログアウトボタンが見つかりません")
            return False
            
        except Exception as e:
            logger.error(f"ログアウト処理中にエラー: {e}")
            return False
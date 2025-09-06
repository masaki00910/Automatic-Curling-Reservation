"""
デバッグ支援モジュール
デバッグ時のスクリーンショット保存、ページソース保存、ステップ実行などを提供
"""
import os
import time
import logging
from datetime import datetime
from selenium.webdriver.common.by import By

logger = logging.getLogger(__name__)

class DebugHelper:
    """
    デバッグ支援クラス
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
        self.step_counter = 0
        
        # デバッグ用ディレクトリの作成
        self.debug_dir = "debug"
        self.screenshots_dir = os.path.join(self.debug_dir, "screenshots")
        self.pagesource_dir = os.path.join(self.debug_dir, "pagesource")
        
        for dir_path in [self.debug_dir, self.screenshots_dir, self.pagesource_dir]:
            if not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)
    
    def debug_step(self, step_name, description=""):
        """
        デバッグステップを実行
        ステップごとにスクリーンショットとページソースを保存
        
        Args:
            step_name: ステップ名
            description: ステップの説明
        """
        self.step_counter += 1
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        logger.info(f"🔍 DEBUG STEP {self.step_counter}: {step_name}")
        if description:
            logger.info(f"   📝 {description}")
        
        # スクリーンショット保存
        if self.config.SAVE_SCREENSHOTS:
            screenshot_filename = f"step_{self.step_counter:02d}_{timestamp}_{step_name}.png"
            self.save_screenshot(screenshot_filename)
        
        # ページソース保存
        if self.config.SAVE_PAGE_SOURCE:
            pagesource_filename = f"step_{self.step_counter:02d}_{timestamp}_{step_name}.html"
            self.save_page_source(pagesource_filename)
        
        # 現在のURL表示
        logger.info(f"   🔗 Current URL: {self.driver.current_url}")
        
        # ステップバイステップモードの場合は一時停止
        if self.config.STEP_BY_STEP:
            input(f"   ⏸️  Press Enter to continue from step '{step_name}'...")
    
    def save_screenshot(self, filename):
        """
        スクリーンショットを保存
        
        Args:
            filename: ファイル名
        """
        try:
            filepath = os.path.join(self.screenshots_dir, filename)
            self.driver.save_screenshot(filepath)
            logger.debug(f"📸 Screenshot saved: {filepath}")
        except Exception as e:
            logger.error(f"Screenshot save error: {e}")
    
    def save_page_source(self, filename):
        """
        ページソースを保存
        
        Args:
            filename: ファイル名
        """
        try:
            filepath = os.path.join(self.pagesource_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(self.driver.page_source)
            logger.debug(f"📄 Page source saved: {filepath}")
        except Exception as e:
            logger.error(f"Page source save error: {e}")
    
    def highlight_element(self, element):
        """
        要素をハイライト表示（デバッグ用）
        
        Args:
            element: ハイライトするWebElement
        """
        try:
            # 元のスタイルを保存
            original_style = element.get_attribute("style")
            
            # ハイライト用スタイルを適用
            self.driver.execute_script(
                "arguments[0].setAttribute('style', arguments[1]);",
                element,
                "border: 3px solid red; background-color: yellow;"
            )
            
            time.sleep(1)  # ハイライト表示時間
            
            # 元のスタイルに戻す
            if original_style:
                self.driver.execute_script(
                    "arguments[0].setAttribute('style', arguments[1]);",
                    element,
                    original_style
                )
            else:
                self.driver.execute_script(
                    "arguments[0].removeAttribute('style');",
                    element
                )
                
        except Exception as e:
            logger.debug(f"Element highlight error: {e}")
    
    def log_element_info(self, element, element_name="Element"):
        """
        要素の詳細情報をログに出力
        
        Args:
            element: 調査するWebElement
            element_name: 要素の名前
        """
        try:
            logger.info(f"🔍 {element_name} Information:")
            logger.info(f"   Tag: {element.tag_name}")
            logger.info(f"   Text: '{element.text}'")
            logger.info(f"   Displayed: {element.is_displayed()}")
            logger.info(f"   Enabled: {element.is_enabled()}")
            
            # 主要な属性を取得
            attributes = ['id', 'class', 'name', 'value', 'href', 'src', 'type']
            for attr in attributes:
                value = element.get_attribute(attr)
                if value:
                    logger.info(f"   {attr}: '{value}'")
                    
        except Exception as e:
            logger.error(f"Element info logging error: {e}")
    
    def find_elements_debug(self, by, value, element_name="Elements"):
        """
        要素検索のデバッグ版
        見つかった要素の詳細を表示
        
        Args:
            by: 検索方法
            value: 検索値
            element_name: 要素名
            
        Returns:
            list: 見つかった要素のリスト
        """
        try:
            logger.info(f"🔍 Searching for {element_name}: {by}='{value}'")
            elements = self.driver.find_elements(by, value)
            
            logger.info(f"   Found {len(elements)} elements")
            
            for i, element in enumerate(elements):
                logger.info(f"   [{i}] {element.tag_name}: '{element.text[:50]}...'")
                if self.config.DEBUG_MODE:
                    self.log_element_info(element, f"Element[{i}]")
            
            return elements
            
        except Exception as e:
            logger.error(f"Element search error: {e}")
            return []
    
    def interactive_element_selector(self):
        """
        対話的要素選択
        ページ上の要素を手動で調査する
        """
        try:
            print("\n🔍 Interactive Element Selector")
            print("Available commands:")
            print("  find <selector> - Find elements by CSS selector")
            print("  xpath <xpath>   - Find elements by XPath")
            print("  url             - Show current URL")
            print("  title           - Show page title")
            print("  screenshot      - Take screenshot")
            print("  source          - Save page source")
            print("  quit            - Exit selector")
            
            while True:
                command = input("\nEnter command: ").strip()
                
                if command.startswith("find "):
                    selector = command[5:]
                    elements = self.find_elements_debug(By.CSS_SELECTOR, selector)
                    
                elif command.startswith("xpath "):
                    xpath = command[6:]
                    elements = self.find_elements_debug(By.XPATH, xpath)
                    
                elif command == "url":
                    print(f"Current URL: {self.driver.current_url}")
                    
                elif command == "title":
                    print(f"Page Title: {self.driver.title}")
                    
                elif command == "screenshot":
                    filename = f"interactive_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    self.save_screenshot(filename)
                    print(f"Screenshot saved: {filename}")
                    
                elif command == "source":
                    filename = f"interactive_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
                    self.save_page_source(filename)
                    print(f"Page source saved: {filename}")
                    
                elif command == "quit":
                    break
                    
                else:
                    print("Unknown command")
                    
        except KeyboardInterrupt:
            print("\nExiting interactive selector")
    
    def wait_for_user_input(self, message="Press Enter to continue..."):
        """
        ユーザーの入力を待つ
        
        Args:
            message: 表示するメッセージ
        """
        if self.config.STEP_BY_STEP:
            input(f"⏸️  {message}")
    
    def log_page_info(self):
        """
        現在のページ情報をログに出力
        """
        try:
            logger.info("📄 Current Page Information:")
            logger.info(f"   Title: {self.driver.title}")
            logger.info(f"   URL: {self.driver.current_url}")
            logger.info(f"   Window Size: {self.driver.get_window_size()}")
        except Exception as e:
            logger.error(f"Page info logging error: {e}")
"""
ロギング設定モジュール
アプリケーション全体のログ設定を管理
"""
import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler

def setup_logger(config):
    """
    ロガーをセットアップする
    
    Args:
        config: 設定クラスインスタンス
        
    Returns:
        logging.Logger: 設定済みのロガー
    """
    # ログディレクトリの作成
    log_dir = os.path.dirname(config.LOG_FILE)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    
    # ルートロガーの設定
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, config.LOG_LEVEL.upper()))
    
    # 既存のハンドラをクリア
    logger.handlers.clear()
    
    # ファイルハンドラの設定
    file_handler = RotatingFileHandler(
        config.LOG_FILE,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # コンソールハンドラの設定
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # Seleniumのログレベルを下げる
    logging.getLogger('selenium').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    
    return logger

def get_logger(name):
    """
    モジュール用のロガーを取得
    
    Args:
        name: ロガー名（通常は__name__）
        
    Returns:
        logging.Logger: ロガーインスタンス
    """
    return logging.getLogger(name)
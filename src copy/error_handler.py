"""
エラーハンドリングシステム

このモジュールは、アプリケーション全体のエラーハンドリングを統一的に処理する
ErrorHandlerクラスを提供します。
"""

import logging
from typing import Dict, Optional, Tuple
from enum import Enum
from src.localization import get_localizer, MessageCategory


class ErrorType(Enum):
    """エラータイプの列挙"""
    INPUT_VALIDATION = "input_validation"
    QR_GENERATION = "qr_generation"
    CLIPBOARD_OPERATION = "clipboard_operation"
    GUI_OPERATION = "gui_operation"
    SYSTEM_ERROR = "system_error"


class ErrorSeverity(Enum):
    """エラーの重要度レベル"""
    LOW = "low"          # 軽微なエラー（ユーザーが簡単に修正可能）
    MEDIUM = "medium"    # 中程度のエラー（機能の一部が利用不可）
    HIGH = "high"        # 重要なエラー（主要機能が利用不可）
    CRITICAL = "critical" # 致命的エラー（アプリケーション継続困難）


class ErrorHandler:
    """アプリケーション全体のエラーハンドリングを管理するクラス"""
    
    def __init__(self, enable_logging: bool = True):
        """
        ErrorHandlerを初期化
        
        Args:
            enable_logging: ログ記録を有効にするかどうか
        """
        self.enable_logging = enable_logging
        self._setup_logging()
        
        # ローカライザーの取得
        self.localizer = get_localizer()
        
        # エラーメッセージのマッピング（後方互換性のため保持）
        self._error_messages = self._initialize_error_messages()
    
    def _setup_logging(self):
        """ログ設定を初期化"""
        if self.enable_logging:
            logging.basicConfig(
                level=logging.INFO,
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                handlers=[
                    logging.FileHandler('qr_generator.log', encoding='utf-8'),
                    logging.StreamHandler()
                ]
            )
            self.logger = logging.getLogger(__name__)
        else:
            self.logger = None
    
    def _initialize_error_messages(self) -> Dict[str, Dict[str, str]]:
        """エラーメッセージのマッピングを初期化"""
        return {
            # 入力検証エラー
            "empty_input": {
                "user_message": "テキストを入力してください。QRコードを生成するにはテキストが必要です。",
                "technical_message": "入力テキストが空です",
                "suggestion": "テキスト入力フィールドに内容を入力してから、もう一度お試しください。"
            },
            "input_too_long": {
                "user_message": "入力テキストが長すぎます。もう少し短くしてください。",
                "technical_message": "入力テキストが最大長を超えています",
                "suggestion": "テキストを7000文字以下に短縮してください。"
            },
            "invalid_characters": {
                "user_message": "入力に使用できない文字が含まれています。",
                "technical_message": "入力に無効な制御文字が含まれています",
                "suggestion": "特殊文字や制御文字を削除してお試しください。"
            },
            "invalid_input_type": {
                "user_message": "有効なテキストを入力してください。",
                "technical_message": "入力がテキスト形式ではありません",
                "suggestion": "文字列形式のテキストを入力してください。"
            },
            
            # QR生成エラー
            "qr_library_error": {
                "user_message": "QRコードの生成中に問題が発生しました。もう一度お試しください。",
                "technical_message": "QRコードライブラリでエラーが発生しました",
                "suggestion": "アプリケーションを再起動するか、入力内容を変更してお試しください。"
            },
            "qr_config_error": {
                "user_message": "QRコード設定に問題があります。",
                "technical_message": "QRコード設定が無効です",
                "suggestion": "設定をデフォルトに戻してお試しください。"
            },
            "image_processing_error": {
                "user_message": "画像の処理中に問題が発生しました。",
                "technical_message": "画像処理でエラーが発生しました",
                "suggestion": "もう一度QRコードを生成してお試しください。"
            },
            "memory_error": {
                "user_message": "メモリが不足しています。他のアプリケーションを閉じてお試しください。",
                "technical_message": "メモリ不足エラーが発生しました",
                "suggestion": "不要なアプリケーションを終了してから再度お試しください。"
            },
            
            # クリップボードエラー
            "clipboard_unavailable": {
                "user_message": "クリップボード機能が利用できません。",
                "technical_message": "システムクリップボードにアクセスできません",
                "suggestion": "システムの設定を確認するか、アプリケーションを管理者権限で実行してください。"
            },
            "clipboard_access_denied": {
                "user_message": "クリップボードへのアクセスが拒否されました。",
                "technical_message": "クリップボードアクセス権限がありません",
                "suggestion": "アプリケーションにクリップボードアクセス権限を付与してください。"
            },
            "clipboard_format_error": {
                "user_message": "画像をクリップボードにコピーできませんでした。",
                "technical_message": "クリップボード形式変換エラー",
                "suggestion": "画像を再生成してからもう一度コピーをお試しください。"
            },
            "clipboard_operation_failed": {
                "user_message": "クリップボードへのコピーに失敗しました。",
                "technical_message": "クリップボード操作が失敗しました",
                "suggestion": "しばらく待ってから再度お試しください。"
            },
            
            # システムエラー
            "unknown_error": {
                "user_message": "予期しないエラーが発生しました。",
                "technical_message": "不明なエラーが発生しました",
                "suggestion": "アプリケーションを再起動してお試しください。"
            }
        }
    
    def handle_generation_error(self, error: Exception) -> Tuple[str, ErrorSeverity]:
        """
        QRコード生成エラーを処理
        
        Args:
            error: 発生したエラー
            
        Returns:
            Tuple[str, ErrorSeverity]: ユーザー向けエラーメッセージと重要度
        """
        error_type = type(error).__name__
        error_message = str(error)
        
        # ログ記録
        if self.logger:
            self.logger.error(f"QR生成エラー: {error_type} - {error_message}")
        
        # エラータイプに基づいて処理（ローカライズされたメッセージを使用）
        if isinstance(error, ValueError):
            # 入力検証エラー
            if "空です" in error_message or "empty" in error_message.lower():
                user_message = self.localizer.get_error_message("empty_input")
                severity = ErrorSeverity.LOW
            elif "長すぎます" in error_message or "too long" in error_message.lower():
                user_message = self.localizer.get_error_message("input_too_long")
                severity = ErrorSeverity.LOW
            elif "無効な制御文字" in error_message or "invalid" in error_message.lower():
                user_message = self.localizer.get_error_message("invalid_characters")
                severity = ErrorSeverity.LOW
            elif "文字列" in error_message or "string" in error_message.lower():
                user_message = self.localizer.get_error_message("invalid_input_type")
                severity = ErrorSeverity.LOW
            elif "エンコーディング" in error_message or "encoding" in error_message.lower():
                user_message = self.localizer.get_error_message("encoding_error")
                severity = ErrorSeverity.LOW
            else:
                user_message = self.localizer.get_error_message("qr_config_error")
                severity = ErrorSeverity.MEDIUM
        
        elif isinstance(error, RuntimeError):
            # QR生成ランタイムエラー
            if "生成中" in error_message or "generation" in error_message.lower():
                user_message = self.localizer.get_error_message("qr_generation_failed")
                severity = ErrorSeverity.MEDIUM
            elif "ライブラリ" in error_message or "library" in error_message.lower():
                user_message = self.localizer.get_error_message("qr_library_error")
                severity = ErrorSeverity.MEDIUM
            else:
                user_message = self.localizer.get_error_message("image_processing_error")
                severity = ErrorSeverity.MEDIUM
        
        elif isinstance(error, MemoryError):
            # メモリエラー
            user_message = self.localizer.get_error_message("memory_error")
            severity = ErrorSeverity.HIGH
        
        elif isinstance(error, PermissionError):
            # 権限エラー
            user_message = self.localizer.get_error_message("permission_error")
            severity = ErrorSeverity.HIGH
        
        else:
            # その他のエラー
            user_message = self.localizer.get_error_message("unknown_error")
            severity = ErrorSeverity.MEDIUM
        
        return user_message, severity
    
    def handle_clipboard_error(self, error: Exception) -> Tuple[str, ErrorSeverity]:
        """
        クリップボード操作エラーを処理
        
        Args:
            error: 発生したエラー
            
        Returns:
            Tuple[str, ErrorSeverity]: ユーザー向けエラーメッセージと重要度
        """
        error_type = type(error).__name__
        error_message = str(error)
        
        # ログ記録
        if self.logger:
            self.logger.error(f"クリップボードエラー: {error_type} - {error_message}")
        
        # エラータイプに基づいて処理（ローカライズされたメッセージを使用）
        if isinstance(error, RuntimeError):
            if "利用できません" in error_message or "unavailable" in error_message.lower():
                user_message = self.localizer.get_error_message("clipboard_unavailable")
                severity = ErrorSeverity.MEDIUM
            elif "アクセス" in error_message or "access" in error_message.lower():
                user_message = self.localizer.get_error_message("clipboard_access_denied")
                severity = ErrorSeverity.MEDIUM
            elif "タイムアウト" in error_message or "timeout" in error_message.lower():
                user_message = self.localizer.get_error_message("clipboard_timeout")
                severity = ErrorSeverity.MEDIUM
            else:
                user_message = self.localizer.get_error_message("clipboard_operation_failed")
                severity = ErrorSeverity.MEDIUM
        
        elif isinstance(error, ValueError):
            # 無効な画像データエラー
            user_message = self.localizer.get_error_message("clipboard_format_error")
            severity = ErrorSeverity.LOW
        
        elif isinstance(error, PermissionError):
            # 権限エラー
            user_message = self.localizer.get_error_message("clipboard_access_denied")
            severity = ErrorSeverity.MEDIUM
        
        else:
            # その他のクリップボードエラー
            user_message = self.localizer.get_error_message("clipboard_operation_failed")
            severity = ErrorSeverity.MEDIUM
        
        return user_message, severity
    
    def handle_gui_error(self, error: Exception) -> Tuple[str, ErrorSeverity]:
        """
        GUI操作エラーを処理
        
        Args:
            error: 発生したエラー
            
        Returns:
            Tuple[str, ErrorSeverity]: ユーザー向けエラーメッセージと重要度
        """
        error_type = type(error).__name__
        error_message = str(error)
        
        # ログ記録
        if self.logger:
            self.logger.error(f"GUIエラー: {error_type} - {error_message}")
        
        # GUIエラーの詳細な分類
        if "初期化" in error_message or "initialization" in error_message.lower():
            user_message = self.localizer.get_error_message("gui_initialization_error")
            severity = ErrorSeverity.HIGH
        elif "表示" in error_message or "display" in error_message.lower():
            user_message = self.localizer.get_error_message("display_error")
            severity = ErrorSeverity.MEDIUM
        elif "ウィジェット" in error_message or "widget" in error_message.lower():
            user_message = self.localizer.get_error_message("widget_error")
            severity = ErrorSeverity.MEDIUM
        elif "テーマ" in error_message or "theme" in error_message.lower():
            user_message = self.localizer.get_error_message("theme_error")
            severity = ErrorSeverity.LOW
        else:
            user_message = self.localizer.get_error_message("display_error")
            severity = ErrorSeverity.MEDIUM
        
        return user_message, severity
    
    def get_error_info(self, error_key: str) -> Optional[Dict[str, str]]:
        """
        エラーキーに対応するエラー情報を取得
        
        Args:
            error_key: エラーキー
            
        Returns:
            Optional[Dict[str, str]]: エラー情報辞書、存在しない場合はNone
        """
        return self._error_messages.get(error_key)
    
    def log_info(self, message: str):
        """情報ログを記録"""
        if self.logger:
            self.logger.info(message)
    
    def log_warning(self, message: str):
        """警告ログを記録"""
        if self.logger:
            self.logger.warning(message)
    
    def log_error(self, message: str):
        """エラーログを記録"""
        if self.logger:
            self.logger.error(message)
    
    def format_error_for_display(self, user_message: str, severity: ErrorSeverity) -> str:
        """
        表示用にエラーメッセージをフォーマット
        
        Args:
            user_message: ユーザー向けメッセージ
            severity: エラーの重要度
            
        Returns:
            str: フォーマットされたエラーメッセージ
        """
        severity_labels = {
            ErrorSeverity.LOW: "注意",
            ErrorSeverity.MEDIUM: "エラー",
            ErrorSeverity.HIGH: "重要なエラー",
            ErrorSeverity.CRITICAL: "致命的エラー"
        }
        
        severity_label = severity_labels.get(severity, "エラー")
        return f"【{severity_label}】\n{user_message}"
"""
日本語ローカライゼーション

このモジュールは、QRコードジェネレーターアプリケーションの
すべてのテキストとメッセージの日本語化を管理します。
"""

from typing import Dict, Optional
from enum import Enum


class MessageCategory(Enum):
    """メッセージカテゴリの列挙"""
    UI_LABELS = "ui_labels"
    BUTTON_TEXT = "button_text"
    ERROR_MESSAGES = "error_messages"
    SUCCESS_MESSAGES = "success_messages"
    INFO_MESSAGES = "info_messages"
    TOOLTIPS = "tooltips"
    PLACEHOLDERS = "placeholders"


class JapaneseLocalizer:
    """日本語ローカライゼーションを管理するクラス"""
    
    def __init__(self):
        """JapaneseLocalizerを初期化"""
        self._messages = self._initialize_all_messages()
    
    def _initialize_all_messages(self) -> Dict[str, Dict[str, str]]:
        """すべてのメッセージを初期化"""
        return {
            # UIラベル
            MessageCategory.UI_LABELS.value: {
                "app_title": "Private Simple QR Generator",
                "window_title": "QRコードジェネレーター",
                "input_label": "QRコードに変換するテキストを入力してください:",
                "display_label": "生成されたQRコード:",
                "status_ready": "準備完了",
                "status_generating": "QRコードを生成中...",
                "status_copying": "クリップボードにコピー中...",
                "version_info": "バージョン 1.0",
                "copyright": "© 2024 Private Simple QR Generator"
            },
            
            # ボタンテキスト
            MessageCategory.BUTTON_TEXT.value: {
                "generate": "🔲 QRコードを生成",
                "generate_simple": "QRコードを生成",
                "copy": "📋 クリップボードにコピー",
                "copy_simple": "クリップボードにコピー",
                "clear": "🗑️ クリア",
                "clear_simple": "クリア",
                "refresh": "🔄 リフレッシュ",
                "help": "❓ ヘルプ",
                "about": "ℹ️ このアプリについて",
                "exit": "❌ 終了"
            },
            
            # エラーメッセージ
            MessageCategory.ERROR_MESSAGES.value: {
                # 入力検証エラー
                "empty_input": "テキストを入力してください。QRコードを生成するにはテキストが必要です。",
                "input_too_long": "入力テキストが長すぎます。7000文字以下に短縮してください。",
                "invalid_characters": "入力に使用できない文字が含まれています。特殊文字や制御文字を削除してください。",
                "invalid_input_type": "有効なテキストを入力してください。文字列形式のテキストが必要です。",
                "encoding_error": "テキストのエンコーディングに問題があります。文字を確認してください。",
                
                # QR生成エラー
                "qr_generation_failed": "QRコードの生成に失敗しました。入力内容を確認してください。",
                "qr_library_error": "QRコードライブラリでエラーが発生しました。アプリケーションを再起動してください。",
                "qr_config_error": "QRコード設定に問題があります。設定をデフォルトに戻してください。",
                "image_processing_error": "画像の処理中に問題が発生しました。もう一度お試しください。",
                "memory_error": "メモリが不足しています。他のアプリケーションを閉じてお試しください。",
                "size_error": "指定されたサイズでQRコードを生成できません。サイズを調整してください。",
                
                # クリップボードエラー
                "clipboard_unavailable": "クリップボード機能が利用できません。システム設定を確認してください。",
                "clipboard_access_denied": "クリップボードへのアクセスが拒否されました。権限を確認してください。",
                "clipboard_format_error": "画像をクリップボードにコピーできませんでした。形式に問題があります。",
                "clipboard_operation_failed": "クリップボードへのコピーに失敗しました。しばらく待ってから再度お試しください。",
                "clipboard_timeout": "クリップボード操作がタイムアウトしました。もう一度お試しください。",
                
                # システムエラー
                "file_system_error": "ファイルシステムエラーが発生しました。ディスク容量を確認してください。",
                "permission_error": "必要な権限がありません。管理者権限で実行してください。",
                "network_error": "ネットワークエラーが発生しました。接続を確認してください。",
                "unknown_error": "予期しないエラーが発生しました。アプリケーションを再起動してください。",
                "critical_error": "致命的なエラーが発生しました。アプリケーションを終了します。",
                
                # GUI エラー
                "gui_initialization_error": "画面の初期化に失敗しました。システム要件を確認してください。",
                "display_error": "画面表示に問題が発生しました。解像度設定を確認してください。",
                "widget_error": "画面コンポーネントでエラーが発生しました。アプリケーションを再起動してください。",
                "theme_error": "テーマの読み込みに失敗しました。デフォルトテーマを使用します。"
            },
            
            # 成功メッセージ
            MessageCategory.SUCCESS_MESSAGES.value: {
                "qr_generated": "QRコードが正常に生成されました",
                "copied_to_clipboard": "QRコードをクリップボードにコピーしました",
                "input_cleared": "入力がクリアされました",
                "app_refreshed": "アプリケーションがリフレッシュされました",
                "settings_saved": "設定が保存されました",
                "export_success": "QRコードが正常にエクスポートされました",
                "validation_passed": "入力検証が完了しました"
            },
            
            # 情報メッセージ
            MessageCategory.INFO_MESSAGES.value: {
                "app_starting": "QRコードジェネレーターを起動しています...",
                "app_ready": "アプリケーションの準備が完了しました",
                "input_valid": "入力が有効です",
                "processing": "処理中です...",
                "please_wait": "しばらくお待ちください",
                "operation_cancelled": "操作がキャンセルされました",
                "no_qr_to_copy": "コピーするQRコードがありません",
                "clipboard_ready": "クリップボードが利用可能です",
                "high_contrast_mode": "ハイコントラストモードが有効です",
                "accessibility_enabled": "アクセシビリティ機能が有効です"
            },
            
            # ツールチップ
            MessageCategory.TOOLTIPS.value: {
                "text_input": "QRコードに変換したいテキストを入力してください。URL、テキスト、数字など様々な形式に対応しています。",
                "generate_button": "入力されたテキストからQRコードを生成します。Enterキーでも実行できます。",
                "copy_button": "生成されたQRコードをクリップボードにコピーします。他のアプリケーションに貼り付けることができます。",
                "clear_button": "入力フィールドをクリアし、QRコード表示をリセットします。",
                "qr_display": "生成されたQRコードがここに表示されます。画像をクリックして詳細を確認できます。",
                "status_bar": "現在の操作状況とメッセージが表示されます。",
                "window_title": "QRコードジェネレーター - シンプルで使いやすいQRコード生成ツール"
            },
            
            # プレースホルダー
            MessageCategory.PLACEHOLDERS.value: {
                "text_input": "例: https://example.com または テキストメッセージ",
                "text_input_url": "例: https://www.example.com",
                "text_input_text": "例: こんにちは、世界！",
                "text_input_email": "例: example@email.com",
                "text_input_phone": "例: 090-1234-5678",
                "text_input_wifi": "例: WIFI:T:WPA;S:ネットワーク名;P:パスワード;;"
            }
        }
    
    def get_message(self, category: MessageCategory, key: str, default: Optional[str] = None) -> str:
        """
        指定されたカテゴリとキーのメッセージを取得
        
        Args:
            category: メッセージカテゴリ
            key: メッセージキー
            default: デフォルトメッセージ（見つからない場合）
            
        Returns:
            str: ローカライズされたメッセージ
        """
        category_messages = self._messages.get(category.value, {})
        message = category_messages.get(key, default or f"[{category.value}.{key}]")
        return message
    
    def get_ui_label(self, key: str) -> str:
        """UIラベルを取得"""
        return self.get_message(MessageCategory.UI_LABELS, key)
    
    def get_button_text(self, key: str, simple: bool = False) -> str:
        """ボタンテキストを取得"""
        if simple and f"{key}_simple" in self._messages[MessageCategory.BUTTON_TEXT.value]:
            return self.get_message(MessageCategory.BUTTON_TEXT, f"{key}_simple")
        return self.get_message(MessageCategory.BUTTON_TEXT, key)
    
    def get_error_message(self, key: str) -> str:
        """エラーメッセージを取得"""
        return self.get_message(MessageCategory.ERROR_MESSAGES, key)
    
    def get_success_message(self, key: str) -> str:
        """成功メッセージを取得"""
        return self.get_message(MessageCategory.SUCCESS_MESSAGES, key)
    
    def get_info_message(self, key: str) -> str:
        """情報メッセージを取得"""
        return self.get_message(MessageCategory.INFO_MESSAGES, key)
    
    def get_tooltip(self, key: str) -> str:
        """ツールチップを取得"""
        return self.get_message(MessageCategory.TOOLTIPS, key)
    
    def get_placeholder(self, key: str) -> str:
        """プレースホルダーを取得"""
        return self.get_message(MessageCategory.PLACEHOLDERS, key)
    
    def format_error_with_suggestion(self, error_key: str, suggestion_key: Optional[str] = None) -> str:
        """
        エラーメッセージと提案を組み合わせてフォーマット
        
        Args:
            error_key: エラーメッセージキー
            suggestion_key: 提案メッセージキー（オプション）
            
        Returns:
            str: フォーマットされたエラーメッセージ
        """
        error_message = self.get_error_message(error_key)
        
        if suggestion_key:
            suggestion = self.get_info_message(suggestion_key)
            return f"{error_message}\n\n💡 {suggestion}"
        
        return error_message
    
    def get_contextual_help(self, context: str) -> str:
        """
        コンテキストに応じたヘルプメッセージを取得
        
        Args:
            context: コンテキスト（例: "input", "generation", "clipboard"）
            
        Returns:
            str: コンテキストヘルプメッセージ
        """
        help_messages = {
            "input": "テキスト入力のヒント:\n• URL、テキスト、数字など様々な形式に対応\n• 最大7000文字まで入力可能\n• 特殊文字は避けることを推奨",
            "generation": "QRコード生成のヒント:\n• 短いテキストほど読み取りやすいQRコードになります\n• 複雑な内容は大きなQRコードになる場合があります",
            "clipboard": "クリップボード機能のヒント:\n• コピーしたQRコードは他のアプリケーションに貼り付け可能\n• 画像形式でコピーされます",
            "error_recovery": "エラー回復のヒント:\n• 入力内容を確認してください\n• アプリケーションの再起動を試してください\n• F5キーでリフレッシュできます"
        }
        
        return help_messages.get(context, "ヘルプ情報が見つかりません")
    
    def get_keyboard_shortcuts_help(self) -> str:
        """キーボードショートカットのヘルプを取得"""
        return """キーボードショートカット:
• Enter: QRコードを生成
• Ctrl+C: クリップボードにコピー
• Ctrl+L: 入力をクリア
• F5: アプリケーションをリフレッシュ
• Escape: アプリケーションを終了
• Tab: 次の要素にフォーカス移動"""
    
    def get_about_message(self) -> str:
        """アプリケーションについてのメッセージを取得"""
        return """Private Simple QR Generator

シンプルで使いやすいQRコード生成ツールです。

主な機能:
• テキストからQRコードを生成
• クリップボードへのコピー
• リアルタイム入力検証
• 日本語完全対応
• アクセシビリティ対応

バージョン: 1.0
© 2024 Private Simple QR Generator"""
    
    def validate_all_messages(self) -> Dict[str, list]:
        """
        すべてのメッセージの整合性を検証
        
        Returns:
            Dict[str, list]: 検証結果（問題があるキーのリスト）
        """
        issues = {
            "missing_keys": [],
            "empty_messages": [],
            "encoding_issues": []
        }
        
        for category_name, messages in self._messages.items():
            for key, message in messages.items():
                # 空のメッセージをチェック
                if not message or not message.strip():
                    issues["empty_messages"].append(f"{category_name}.{key}")
                
                # エンコーディング問題をチェック
                try:
                    message.encode('utf-8')
                except UnicodeEncodeError:
                    issues["encoding_issues"].append(f"{category_name}.{key}")
        
        return issues


# グローバルローカライザーインスタンス
_localizer = JapaneseLocalizer()


def get_localizer() -> JapaneseLocalizer:
    """グローバルローカライザーインスタンスを取得"""
    return _localizer


def localize(category: MessageCategory, key: str, default: Optional[str] = None) -> str:
    """
    メッセージをローカライズ（便利関数）
    
    Args:
        category: メッセージカテゴリ
        key: メッセージキー
        default: デフォルトメッセージ
        
    Returns:
        str: ローカライズされたメッセージ
    """
    return _localizer.get_message(category, key, default)


def localize_error(key: str) -> str:
    """エラーメッセージをローカライズ（便利関数）"""
    return _localizer.get_error_message(key)


def localize_ui(key: str) -> str:
    """UIラベルをローカライズ（便利関数）"""
    return _localizer.get_ui_label(key)


def localize_button(key: str, simple: bool = False) -> str:
    """ボタンテキストをローカライズ（便利関数）"""
    return _localizer.get_button_text(key, simple)
"""
アプリケーションコントローラー

このモジュールは、GUIとサービス間を調整するメインコントローラークラスを提供します。
MVCパターンに従い、ビジネスロジックとプレゼンテーション層を分離します。
"""

from typing import Optional, Callable, Tuple
from PIL import Image

from src.models import QRConfig, AppState
from src.qr_generator import QRCodeGenerator
from src.clipboard_service import ClipboardService
from src.error_handler import ErrorHandler, ErrorSeverity


class AppController:
    """GUIとサービス間を調整するメインコントローラークラス"""
    
    def __init__(self, 
                 qr_config: Optional[QRConfig] = None,
                 app_state: Optional[AppState] = None):
        """
        AppControllerを初期化
        
        Args:
            qr_config: QRコード生成設定。Noneの場合はデフォルト設定を使用
            app_state: アプリケーション状態。Noneの場合は新しい状態を作成
        """
        # アプリケーション状態とサービスの初期化
        self.app_state = app_state or AppState()
        self.qr_config = qr_config or QRConfig()
        
        # サービスの初期化
        self.qr_generator = QRCodeGenerator(self.qr_config)
        self.clipboard_service = ClipboardService()
        self.error_handler = ErrorHandler()
        
        # GUIコールバック関数の参照
        self._on_qr_generated: Optional[Callable[[Image.Image], None]] = None
        self._on_status_update: Optional[Callable[[str, str], None]] = None
        self._on_error_occurred: Optional[Callable[[str, ErrorSeverity], None]] = None
        self._on_button_state_change: Optional[Callable[[bool, bool], None]] = None
        
        self.error_handler.log_info("アプリケーションコントローラーを初期化しました")
    
    def set_gui_callbacks(self,
                         on_qr_generated: Optional[Callable[[Image.Image], None]] = None,
                         on_status_update: Optional[Callable[[str, str], None]] = None,
                         on_error_occurred: Optional[Callable[[str, ErrorSeverity], None]] = None,
                         on_button_state_change: Optional[Callable[[bool, bool], None]] = None):
        """
        GUIコールバック関数を設定
        
        Args:
            on_qr_generated: QRコード生成時のコールバック
            on_status_update: ステータス更新時のコールバック (message, status_type)
            on_error_occurred: エラー発生時のコールバック (message, severity)
            on_button_state_change: ボタン状態変更時のコールバック (generate_enabled, copy_enabled)
        """
        self._on_qr_generated = on_qr_generated
        self._on_status_update = on_status_update
        self._on_error_occurred = on_error_occurred
        self._on_button_state_change = on_button_state_change
    
    def handle_generate_qr(self, input_text: str, size: Optional[Tuple[int, int]] = None) -> bool:
        """
        QR生成処理を制御
        
        Args:
            input_text: QRコードに変換するテキスト
            size: 出力画像のサイズ（幅, 高さ）。Noneの場合は自動サイズ
            
        Returns:
            bool: 生成が成功した場合True、失敗した場合False
        """
        try:
            # 入力検証
            if not input_text or not input_text.strip():
                self._notify_error("テキストを入力してください", ErrorSeverity.LOW)
                return False
            
            # ステータス更新
            self._notify_status_update("QRコードを生成中...", "loading")
            
            # QRコード生成
            qr_image = self.qr_generator.generate_qr_code(input_text.strip(), size)
            
            # アプリケーション状態を更新
            self.app_state.set_qr_generated(qr_image, input_text.strip())
            
            # GUIに結果を通知
            if self._on_qr_generated:
                self._on_qr_generated(qr_image)
            
            # ボタン状態を更新
            self._update_button_states()
            
            # 成功メッセージ
            self._notify_status_update("QRコードが生成されました", "success")
            
            self.error_handler.log_info(f"QRコード生成成功: テキスト長={len(input_text)}")
            return True
            
        except Exception as e:
            # エラーハンドリング
            user_message, severity = self.error_handler.handle_generation_error(e)
            self._notify_error(user_message, severity)
            
            # アプリケーション状態をリセット
            self.app_state.set_error(user_message)
            self._update_button_states()
            
            return False
    
    def handle_copy_to_clipboard(self) -> bool:
        """
        クリップボード処理を制御
        
        Returns:
            bool: コピーが成功した場合True、失敗した場合False
        """
        try:
            # QRコードが生成されているかチェック
            if not self.app_state.is_qr_generated or not self.app_state.current_qr_image:
                self._notify_error("コピーするQRコードがありません", ErrorSeverity.LOW)
                return False
            
            # クリップボードが利用可能かチェック
            if not self.clipboard_service.is_clipboard_available():
                self._notify_error("クリップボード機能が利用できません", ErrorSeverity.MEDIUM)
                return False
            
            # ステータス更新
            self._notify_status_update("クリップボードにコピー中...", "loading")
            
            # クリップボードにコピー
            success = self.clipboard_service.copy_image_to_clipboard(self.app_state.current_qr_image)
            
            if success:
                self._notify_status_update("クリップボードにコピーしました", "success")
                self.error_handler.log_info("QRコードをクリップボードにコピー成功")
                return True
            else:
                self._notify_error("クリップボードへのコピーに失敗しました", ErrorSeverity.MEDIUM)
                return False
                
        except Exception as e:
            # エラーハンドリング
            user_message, severity = self.error_handler.handle_clipboard_error(e)
            self._notify_error(user_message, severity)
            return False
    
    def validate_input(self, text: str) -> bool:
        """
        入力テキストを検証
        
        Args:
            text: 検証するテキスト
            
        Returns:
            bool: 入力が有効な場合True、無効な場合False
        """
        try:
            return self.qr_generator.validate_input(text)
        except ValueError as e:
            self._notify_error(str(e), ErrorSeverity.LOW)
            return False
    
    def get_button_states(self) -> Tuple[bool, bool]:
        """
        現在のボタン状態を取得
        
        Returns:
            Tuple[bool, bool]: (生成ボタン有効, コピーボタン有効)
        """
        # 生成ボタンは常に有効（入力検証は実行時に行う）
        generate_enabled = True
        
        # コピーボタンはQRコードが生成されており、クリップボードが利用可能な場合のみ有効
        copy_enabled = (self.app_state.is_qr_generated and 
                       self.clipboard_service.is_clipboard_available())
        
        return generate_enabled, copy_enabled
    
    def _update_button_states(self):
        """ボタンの有効/無効状態を更新"""
        generate_enabled, copy_enabled = self.get_button_states()
        
        if self._on_button_state_change:
            self._on_button_state_change(generate_enabled, copy_enabled)
    
    def _notify_status_update(self, message: str, status_type: str):
        """ステータス更新をGUIに通知"""
        if self._on_status_update:
            self._on_status_update(message, status_type)
    
    def _notify_error(self, message: str, severity: ErrorSeverity):
        """エラー発生をGUIに通知"""
        if self._on_error_occurred:
            self._on_error_occurred(message, severity)
    
    def get_app_state(self) -> AppState:
        """
        現在のアプリケーション状態を取得
        
        Returns:
            AppState: 現在のアプリケーション状態
        """
        return self.app_state
    
    def get_qr_config(self) -> QRConfig:
        """
        現在のQRコード設定を取得
        
        Returns:
            QRConfig: 現在のQRコード設定
        """
        return self.qr_config
    
    def update_qr_config(self, config: QRConfig):
        """
        QRコード設定を更新
        
        Args:
            config: 新しいQRコード設定
        """
        self.qr_config = config
        self.qr_generator.update_config(config)
        self.error_handler.log_info("QRコード設定を更新しました")
    
    def reset_state(self):
        """アプリケーション状態をリセット"""
        self.app_state.reset_qr_state()
        self._update_button_states()
        self.error_handler.log_info("アプリケーション状態をリセットしました")
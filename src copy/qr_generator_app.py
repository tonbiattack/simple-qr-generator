"""
QRジェネレーターGUIアプリケーション

このモジュールは、QRコード生成アプリケーションのメインGUIクラスを提供します。
TkinterベースのユーザーインターフェースとMVCパターンを実装します。
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from PIL import Image, ImageTk

from src.models import QRConfig, AppState
from src.qr_generator import QRCodeGenerator
from src.clipboard_service import ClipboardService
from src.error_handler import ErrorHandler, ErrorSeverity
from src.qr_display import QRDisplayComponent
from src.status_feedback import StatusFeedbackSystem, StatusType
from src.ui_polish import UIPolishManager
from src.localization import get_localizer, MessageCategory
from src.performance_optimizer import get_performance_optimizer, get_memory_monitor, measure_performance


class QRGeneratorApp:
    """QRコード生成アプリケーションのメインGUIクラス"""
    
    def __init__(self):
        """QRGeneratorAppを初期化"""
        # アプリケーション状態とサービスの初期化
        self.app_state = AppState()
        self.qr_config = QRConfig()
        self.qr_generator = QRCodeGenerator(self.qr_config)
        self.clipboard_service = ClipboardService()
        self.error_handler = ErrorHandler()
        self.localizer = get_localizer()
        self.performance_optimizer = get_performance_optimizer()
        self.memory_monitor = get_memory_monitor()
        
        # GUI要素の参照を保持
        self.root: Optional[tk.Tk] = None
        self.text_input: Optional[tk.Entry] = None
        self.generate_button: Optional[tk.Button] = None
        self.copy_button: Optional[tk.Button] = None
        self.clear_button: Optional[tk.Button] = None
        self.qr_display: Optional[QRDisplayComponent] = None
        self.status_system: Optional[StatusFeedbackSystem] = None
        self.ui_polish: Optional[UIPolishManager] = None
        
        # アプリケーションの初期化
        self._initialize_app()
    
    def _initialize_app(self):
        """アプリケーションの初期化処理"""
        self.error_handler.log_info("QRジェネレーターアプリケーションを初期化中...")
        
        # メインウィンドウの作成
        self.root = tk.Tk()
        self.root.title(self.localizer.get_ui_label("app_title"))
        self.root.geometry("500x600")
        self.root.resizable(True, True)
        
        # ウィンドウの最小サイズを設定
        self.root.minsize(400, 500)
        
        # ウィンドウクローズイベントの設定
        self.root.protocol("WM_DELETE_WINDOW", self._on_window_close)
        
        # UI調整マネージャーの初期化
        self.ui_polish = UIPolishManager(self.root)
        
        # GUIコンポーネントのセットアップ
        self._setup_ui()
        
        # 初期状態の設定
        self._update_button_states()
        
        # UIの最終調整を適用
        self._apply_ui_polish()
        
        # パフォーマンス最適化を適用
        self._apply_performance_optimizations()
        
        # 起動完了を記録
        self.performance_optimizer.record_startup_complete()
        
        self.error_handler.log_info("アプリケーションの初期化が完了しました")
    
    def _setup_ui(self):
        """GUIコンポーネントの作成とレイアウト設定"""
        # メインフレームの作成
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # グリッドの重みを設定（リサイズ対応）
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # タイトルラベル
        title_label = ttk.Label(
            main_frame, 
            text="QRコードジェネレーター", 
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 20), sticky=tk.W)
        
        # テキスト入力セクション
        self._create_input_section(main_frame)
        
        # ボタンセクション
        self._create_button_section(main_frame)
        
        # QRコード表示セクション
        self._create_display_section(main_frame)
        
        # ステータスセクション
        self._create_status_section(main_frame)
        
        # キーボードショートカットの設定
        self._setup_keyboard_shortcuts()
        
        # GUI統合の最終設定
        self._finalize_gui_integration()
    
    def _create_input_section(self, parent):
        """テキスト入力セクションを作成"""
        # 入力ラベル
        input_label = ttk.Label(parent, text="QRコードに変換するテキストを入力してください:")
        input_label.grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        
        # テキスト入力フィールド
        self.text_input = ttk.Entry(
            parent, 
            font=("Arial", 11),
            width=50
        )
        self.text_input.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        
        # プレースホルダーテキストの設定
        self._set_placeholder_text()
        
        # 入力フィールドのイベントバインディング
        self.text_input.bind('<KeyRelease>', self._on_text_change)
        self.text_input.bind('<FocusIn>', self._on_focus_in)
        self.text_input.bind('<FocusOut>', self._on_focus_out)
    
    def _create_button_section(self, parent):
        """ボタンセクションを作成"""
        # ボタンフレーム
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=3, column=0, pady=(0, 20), sticky=(tk.W, tk.E))
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        button_frame.columnconfigure(2, weight=1)
        
        # QR生成ボタン
        self.generate_button = ttk.Button(
            button_frame,
            text="QRコードを生成",
            command=self._handle_generate_qr,
            style="Accent.TButton"
        )
        self.generate_button.grid(row=0, column=0, padx=(0, 5), sticky=(tk.W, tk.E))
        
        # クリップボードコピーボタン
        self.copy_button = ttk.Button(
            button_frame,
            text="クリップボードにコピー",
            command=self._handle_copy_to_clipboard,
            state=tk.DISABLED
        )
        self.copy_button.grid(row=0, column=1, padx=(5, 5), sticky=(tk.W, tk.E))
        
        # クリアボタン（エラー回復用）
        self.clear_button = ttk.Button(
            button_frame,
            text="クリア",
            command=self._clear_input_and_reset
        )
        self.clear_button.grid(row=0, column=2, padx=(5, 0), sticky=(tk.W, tk.E))
    
    def _create_display_section(self, parent):
        """QRコード表示セクションを作成"""
        # 表示ラベル
        display_label = ttk.Label(parent, text="生成されたQRコード:")
        display_label.grid(row=4, column=0, sticky=tk.W, pady=(0, 10))
        
        # QRDisplayComponentを使用してQRコード表示を作成
        self.qr_display = QRDisplayComponent(parent, width=300, height=300)
        self.qr_display.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 20))
        
        # 表示セクションの重みを設定（リサイズ時に拡張）
        parent.rowconfigure(5, weight=1)
    
    def _create_status_section(self, parent):
        """ステータスセクションを作成"""
        # 強化されたステータスフィードバックシステムを作成
        self.status_system = StatusFeedbackSystem(parent)
        self.status_system.grid(row=6, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def _setup_keyboard_shortcuts(self):
        """キーボードショートカットの設定"""
        # EnterキーでQR生成（入力フィールドとウィンドウ全体の両方で有効）
        self.root.bind('<Return>', lambda event: self._handle_generate_qr())
        self.text_input.bind('<Return>', lambda event: self._handle_generate_qr())
        
        # Ctrl+Cでクリップボードコピー
        self.root.bind('<Control-c>', lambda event: self._handle_copy_to_clipboard())
        
        # Ctrl+Lでクリア（エラー回復用）
        self.root.bind('<Control-l>', lambda event: self._clear_input_and_reset())
        
        # F5でリフレッシュ（エラー回復用）
        self.root.bind('<F5>', lambda event: self._refresh_application())
        
        # Escapeキーでアプリケーション終了
        self.root.bind('<Escape>', lambda event: self.root.quit())
        
        # ウィンドウリサイズ処理のバインド
        self.root.bind('<Configure>', self._on_window_resize)
    
    def _set_placeholder_text(self):
        """プレースホルダーテキストを設定"""
        placeholder_text = "例: https://example.com または テキストメッセージ"
        self.text_input.insert(0, placeholder_text)
        self.text_input.configure(foreground="gray")
        
        # プレースホルダー状態を追跡
        self._is_placeholder_active = True
    
    def _on_text_change(self, event):
        """テキスト変更時のイベントハンドラー - リアルタイム入力検証を含む"""
        # プレースホルダーがアクティブな場合は検証をスキップ
        if self._is_placeholder_active:
            self._update_button_states()
            return
        
        # 現在の入力テキストを取得
        current_text = self._get_input_text()
        
        # リアルタイム入力検証を実行
        self._perform_realtime_validation(current_text)
        
        # ボタン状態を更新
        self._update_button_states()
        
        # 以前のエラーをクリア（新しい入力があった場合）
        if self.app_state.last_error and current_text:
            if self.status_system:
                self.status_system.clear_status()
            self.app_state.last_error = None
    
    def _on_focus_in(self, event):
        """入力フィールドフォーカス取得時のイベントハンドラー - エラー回復機能を含む"""
        if self._is_placeholder_active:
            self.text_input.delete(0, tk.END)
            self.text_input.configure(foreground="black")
            self._is_placeholder_active = False
        
        # エラー状態からの回復を支援
        self._handle_input_recovery_on_focus()
    
    def _on_focus_out(self, event):
        """入力フィールドフォーカス喪失時のイベントハンドラー"""
        current_text = self.text_input.get().strip()
        if not current_text:
            self._set_placeholder_text()
        else:
            # フォーカスが外れた時に最終検証を実行
            self._perform_final_validation(current_text)
    
    @measure_performance("QRコード生成")
    def _handle_generate_qr(self):
        """QRコード生成ボタンのイベントハンドラー"""
        try:
            # メモリ使用量を記録
            self.memory_monitor.record_sample()
            # 入力テキストを取得
            input_text = self._get_input_text()
            
            # 入力検証（空入力チェックを含む）
            if not self._validate_input_for_generation(input_text):
                return
            
            # ステータス更新
            if self.status_system:
                self.status_system.show_loading("QRコードを生成中...")
            self.root.update()  # UI更新を強制
            
            # キャッシュから画像を取得を試行
            cache_key = f"qr_{hash(input_text)}_{300}_{300}"
            qr_image = self.performance_optimizer.get_cached_image(cache_key)
            
            if qr_image is None:
                # QRコード生成
                qr_image = self.qr_generator.generate_qr_code(input_text, size=(300, 300))
                
                # 画像処理を最適化
                qr_image = self.performance_optimizer.optimize_image_processing(qr_image)
                
                # キャッシュに保存
                self.performance_optimizer.cache_image(cache_key, qr_image)
            
            # アプリケーション状態を更新
            self.app_state.set_qr_generated(qr_image, input_text)
            
            # QRコードを表示
            self._display_qr_code(qr_image)
            
            # ボタン状態を更新
            self._update_button_states()
            
            # 成功メッセージ
            if self.status_system:
                self.status_system.show_success("QRコードが生成されました", auto_clear_seconds=3)
            
            self.error_handler.log_info(f"QRコード生成成功: テキスト長={len(input_text)}")
            
        except Exception as e:
            # エラーハンドリング
            user_message, severity = self.error_handler.handle_generation_error(e)
            self._show_error_message(user_message, severity)
            
            # アプリケーション状態をリセット
            self.app_state.set_error(user_message)
            self._update_button_states()
    
    @measure_performance("クリップボードコピー")
    def _handle_copy_to_clipboard(self):
        """クリップボードコピーボタンのイベントハンドラー"""
        try:
            # QRコードが生成されているかチェック
            if not self.app_state.is_qr_generated or not self.app_state.current_qr_image:
                if self.status_system:
                    self.status_system.show_warning("コピーするQRコードがありません", auto_clear_seconds=5)
                return
            
            # クリップボードが利用可能かチェック
            if not self.clipboard_service.is_clipboard_available():
                if self.status_system:
                    self.status_system.show_error("クリップボード機能が利用できません")
                return
            
            # ステータス更新
            if self.status_system:
                self.status_system.show_loading("クリップボードにコピー中...")
            self.root.update()  # UI更新を強制
            
            # クリップボードにコピー
            success = self.clipboard_service.copy_image_to_clipboard(self.app_state.current_qr_image)
            
            if success:
                if self.status_system:
                    self.status_system.show_success("クリップボードにコピーしました", auto_clear_seconds=3)
                self.error_handler.log_info("QRコードをクリップボードにコピー成功")
            else:
                if self.status_system:
                    self.status_system.show_error("クリップボードへのコピーに失敗しました")
                
        except Exception as e:
            # エラーハンドリング
            user_message, severity = self.error_handler.handle_clipboard_error(e)
            self._show_error_message(user_message, severity)
    
    def _get_input_text(self) -> str:
        """入力テキストを取得（プレースホルダーを除く）"""
        if self._is_placeholder_active:
            return ""
        return self.text_input.get().strip()
    
    def _perform_realtime_validation(self, text: str):
        """
        リアルタイム入力検証を実行
        
        Args:
            text: 検証するテキスト
        """
        if not text:
            # 空入力の場合は警告を表示しない（ユーザーが入力中の可能性）
            return
        
        try:
            # QRジェネレーターの検証を使用
            self.qr_generator.validate_input(text)
            
            # 検証成功時は成功メッセージを短時間表示
            if self.status_system:
                self.status_system.show_success("入力が有効です", auto_clear_seconds=2)
                
        except ValueError as e:
            # 検証エラーの場合は警告として表示
            error_message = str(e)
            if self.status_system:
                # エラーメッセージを短縮して表示
                short_message = error_message.split('\n')[0]  # 最初の行のみ
                self.status_system.show_warning(short_message, auto_clear_seconds=5)
    
    def _validate_input_for_generation(self, text: str) -> bool:
        """
        QR生成用の入力検証（空入力チェックを含む）
        
        Args:
            text: 検証するテキスト
            
        Returns:
            bool: 検証が成功した場合True
        """
        # 空入力チェック
        if not text or not text.strip():
            if self.status_system:
                self.status_system.show_error("テキストを入力してください。QRコードを生成するにはテキストが必要です。", auto_clear_seconds=5)
            return False
        
        try:
            # 詳細な入力検証
            self.qr_generator.validate_input(text.strip())
            return True
            
        except ValueError as e:
            # 検証エラーの詳細表示
            user_message, severity = self.error_handler.handle_generation_error(e)
            self._show_error_message(user_message, severity)
            return False
    
    def _display_qr_code(self, qr_image: Image.Image):
        """QRコード画像を表示"""
        try:
            # QRDisplayComponentを使用して画像を表示
            if self.qr_display:
                self.qr_display.display_qr_code(qr_image)
            
        except Exception as e:
            self.error_handler.log_error(f"QRコード表示エラー: {str(e)}")
            if self.status_system:
                self.status_system.show_error("QRコードの表示に失敗しました")
    
    def clear_display(self):
        """QRコード表示をクリア"""
        try:
            if self.qr_display:
                self.qr_display.clear()
        except Exception as e:
            self.error_handler.log_error(f"表示クリアエラー: {str(e)}")
    
    def _update_button_states(self):
        """ボタンの有効/無効状態を更新"""
        try:
            # 生成ボタンの状態
            input_text = self._get_input_text()
            if self.generate_button:
                if input_text:
                    self.generate_button.configure(state=tk.NORMAL)
                else:
                    self.generate_button.configure(state=tk.DISABLED)
            
            # コピーボタンの状態
            if self.copy_button:
                if (self.app_state.is_qr_generated and 
                    self.clipboard_service.is_clipboard_available()):
                    self.copy_button.configure(state=tk.NORMAL)
                else:
                    self.copy_button.configure(state=tk.DISABLED)
            
            # クリアボタンは常に有効
            if self.clear_button:
                self.clear_button.configure(state=tk.NORMAL)
                
        except Exception as e:
            self.error_handler.log_error(f"ボタン状態更新エラー: {str(e)}")
    
    def _show_error_message(self, message: str, severity: ErrorSeverity):
        """
        エラーメッセージを適切に表示し、回復オプションを提供
        
        Args:
            message: エラーメッセージ
            severity: エラーの重要度
        """
        # エラーメッセージを解析して短縮版を作成
        lines = message.split('\n')
        short_message = lines[0] if lines else message
        
        # ステータスシステムでエラー表示
        if self.status_system:
            self.status_system.show_error(short_message, auto_clear_seconds=None if severity == ErrorSeverity.HIGH else 10)
        
        # 重要度に応じてメッセージボックスを表示
        if severity in [ErrorSeverity.HIGH, ErrorSeverity.CRITICAL]:
            # 重要なエラーはダイアログで表示
            messagebox.showerror("エラー", message)
            
            # 入力フィールドにフォーカスを戻して回復を促す
            self._focus_input_for_recovery()
            
        elif severity == ErrorSeverity.MEDIUM:
            # 中程度のエラーは警告ダイアログ
            messagebox.showwarning("警告", message)
            
            # 入力フィールドにフォーカスを戻す
            self._focus_input_for_recovery()
            
        else:
            # 軽微なエラーはステータスシステムのみ
            # 自動回復のヒントを提供
            self._provide_recovery_hint(short_message)
    
    def _focus_input_for_recovery(self):
        """
        エラー回復のために入力フィールドにフォーカスを設定
        """
        if self.text_input:
            try:
                self.text_input.focus_set()
                
                # プレースホルダーがアクティブな場合は選択状態にする
                if self._is_placeholder_active:
                    self.text_input.select_range(0, tk.END)
                else:
                    # 実際のテキストがある場合は全選択
                    self.text_input.select_range(0, tk.END)
                    
            except tk.TclError:
                # フォーカス設定に失敗した場合は無視
                pass
    
    def _provide_recovery_hint(self, error_message: str):
        """
        エラーメッセージに基づいて回復のヒントを提供
        
        Args:
            error_message: エラーメッセージ
        """
        # エラータイプに基づいてヒントを提供
        if "空です" in error_message or "入力してください" in error_message:
            # 空入力エラーの場合
            if self.status_system:
                self.status_system.show_info("テキストを入力してQRコードを生成してください", auto_clear_seconds=3)
            self._focus_input_for_recovery()
            
        elif "長すぎます" in error_message:
            # 長すぎるテキストエラーの場合
            if self.status_system:
                self.status_system.show_info("テキストを短くしてお試しください", auto_clear_seconds=5)
            self._focus_input_for_recovery()
            
        elif "無効な制御文字" in error_message:
            # 無効文字エラーの場合
            if self.status_system:
                self.status_system.show_info("特殊文字を削除してお試しください", auto_clear_seconds=5)
            self._focus_input_for_recovery()
            
        else:
            # その他のエラーの場合
            if self.status_system:
                self.status_system.show_info("入力を確認してもう一度お試しください", auto_clear_seconds=5)
            self._focus_input_for_recovery()
    
    def _handle_input_recovery_on_focus(self):
        """
        入力フィールドフォーカス時のエラー回復処理
        """
        # エラー状態の場合は回復のヒントを表示
        if self.app_state.last_error:
            if self.status_system:
                self.status_system.show_info("入力を修正してください", auto_clear_seconds=3)
        
        # ステータスが警告やエラーの場合はクリア
        if self.status_system:
            current_status = self.status_system.get_current_status()
            if current_status['type'] in ['warning', 'error']:
                # 少し遅延してからクリア（ユーザーがメッセージを読む時間を確保）
                self.root.after(1000, lambda: self.status_system.clear_status() if self.status_system else None)
    
    def _perform_final_validation(self, text: str):
        """
        フォーカスが外れた時の最終検証
        
        Args:
            text: 検証するテキスト
        """
        if not text:
            return
        
        try:
            # 最終的な入力検証
            self.qr_generator.validate_input(text)
            
            # 検証成功時は準備完了メッセージ
            if self.status_system:
                self.status_system.show_success("入力が完了しました。QRコードを生成できます", auto_clear_seconds=3)
                
        except ValueError as e:
            # 最終検証でエラーがある場合は詳細なメッセージを表示
            error_message = str(e)
            if self.status_system:
                self.status_system.show_warning(error_message.split('\n')[0], auto_clear_seconds=8)
    
    def _clear_input_and_reset(self):
        """
        入力をクリアしてアプリケーション状態をリセット（回復機能）
        """
        if self.text_input:
            self.text_input.delete(0, tk.END)
            self._set_placeholder_text()
        
        # アプリケーション状態をリセット
        self.app_state.reset_qr_state()
        
        # QR表示をクリア
        self.clear_display()
        
        # ステータスをクリア
        if self.status_system:
            self.status_system.clear_status()
        
        # ボタン状態を更新
        self._update_button_states()
        
        # 成功メッセージ
        if self.status_system:
            self.status_system.show_success("入力がクリアされました", auto_clear_seconds=2)
    
    def _refresh_application(self):
        """
        アプリケーションをリフレッシュ（完全なエラー回復）
        """
        # 入力とアプリケーション状態をクリア
        self._clear_input_and_reset()
        
        # サービスの状態もリセット
        try:
            # クリップボードサービスの可用性を再チェック
            self.clipboard_service.is_clipboard_available()
            
            # QRジェネレーターの設定を再読み込み
            self.qr_generator.update_config(self.qr_config)
            
            # 成功メッセージ
            if self.status_system:
                self.status_system.show_success("アプリケーションがリフレッシュされました", auto_clear_seconds=3)
                
            self.error_handler.log_info("アプリケーションがリフレッシュされました")
            
        except Exception as e:
            # リフレッシュ中にエラーが発生した場合
            self.error_handler.log_error(f"リフレッシュエラー: {str(e)}")
            if self.status_system:
                self.status_system.show_warning("リフレッシュ中に問題が発生しました", auto_clear_seconds=5)
    
    def _on_window_resize(self, event):
        """
        ウィンドウリサイズ処理のイベントハンドラー
        
        Args:
            event: リサイズイベント
        """
        # メインウィンドウのリサイズイベントのみ処理
        if event.widget == self.root:
            try:
                # 現在のウィンドウサイズを取得
                window_width = self.root.winfo_width()
                window_height = self.root.winfo_height()
                
                # 最小サイズの制約を確認
                min_width = 400
                min_height = 500
                
                # ウィンドウが最小サイズより小さい場合は調整
                if window_width < min_width or window_height < min_height:
                    new_width = max(window_width, min_width)
                    new_height = max(window_height, min_height)
                    self.root.geometry(f"{new_width}x{new_height}")
                
                # QRコード表示コンポーネントにリサイズを通知
                if self.qr_display:
                    # QRDisplayComponentは自動的にリサイズを処理するため、
                    # 特別な処理は不要ですが、必要に応じて更新を強制
                    self.root.after_idle(self._update_display_after_resize)
                
                # ステータスシステムのレイアウト更新
                if self.status_system:
                    self.root.after_idle(self._update_status_layout)
                
            except Exception as e:
                # リサイズ処理中のエラーは通常無視（ログのみ記録）
                self.error_handler.log_error(f"ウィンドウリサイズ処理エラー: {str(e)}")
    
    def _update_display_after_resize(self):
        """
        リサイズ後のQRコード表示更新
        """
        try:
            if self.qr_display and self.app_state.current_qr_image:
                # 現在のQRコードを再表示してサイズを調整
                self.qr_display.display_qr_code(self.app_state.current_qr_image)
        except Exception as e:
            self.error_handler.log_error(f"表示更新エラー: {str(e)}")
    
    def _update_status_layout(self):
        """
        リサイズ後のステータスレイアウト更新
        """
        try:
            if self.status_system:
                # ステータスシステムのレイアウトを更新
                # StatusFeedbackSystemは自動的にレイアウトを調整するため、
                # 特別な処理は不要ですが、必要に応じて強制更新
                pass
        except Exception as e:
            self.error_handler.log_error(f"ステータスレイアウト更新エラー: {str(e)}")
    
    def _on_window_close(self):
        """
        ウィンドウクローズイベントのハンドラー
        """
        try:
            self.error_handler.log_info("アプリケーションを終了しています...")
            
            # リソースのクリーンアップ
            self._cleanup_resources()
            
            # ウィンドウを閉じる
            self.root.quit()
            self.root.destroy()
            
        except Exception as e:
            self.error_handler.log_error(f"アプリケーション終了エラー: {str(e)}")
            # エラーが発生してもアプリケーションを強制終了
            try:
                self.root.destroy()
            except:
                pass
    
    def _finalize_gui_integration(self):
        """
        GUI統合の最終設定とイベントハンドリングの完了
        """
        try:
            # すべてのGUIコンポーネントが正しく初期化されているかチェック
            required_components = [
                ('text_input', self.text_input),
                ('generate_button', self.generate_button),
                ('copy_button', self.copy_button),
                ('clear_button', self.clear_button),
                ('qr_display', self.qr_display),
                ('status_system', self.status_system)
            ]
            
            missing_components = []
            for name, component in required_components:
                if component is None:
                    missing_components.append(name)
            
            if missing_components:
                error_msg = f"必要なGUIコンポーネントが初期化されていません: {', '.join(missing_components)}"
                self.error_handler.log_error(error_msg)
                raise RuntimeError(error_msg)
            
            # コンポーネント間の連携を確認
            self._verify_component_integration()
            
            # 初期フォーカスを入力フィールドに設定
            if self.text_input:
                self.text_input.focus_set()
            
            # 初期ステータスメッセージを表示
            if self.status_system:
                self.status_system.show_info("QRコードジェネレーターが準備完了しました", auto_clear_seconds=3)
            
            self.error_handler.log_info("GUI統合が完了しました")
            
        except Exception as e:
            self.error_handler.log_error(f"GUI統合エラー: {str(e)}")
            # 統合エラーが発生した場合でもアプリケーションを継続
            if self.status_system:
                self.status_system.show_warning("GUI初期化中に問題が発生しましたが、アプリケーションは使用可能です", auto_clear_seconds=5)
    
    def _verify_component_integration(self):
        """
        コンポーネント間の統合を検証
        """
        try:
            # ボタンのコマンドが正しく設定されているかチェック
            if self.generate_button:
                command = self.generate_button.cget('command')
                if not command:
                    raise RuntimeError("生成ボタンのコマンドが設定されていません")
            
            if self.copy_button:
                command = self.copy_button.cget('command')
                if not command:
                    raise RuntimeError("コピーボタンのコマンドが設定されていません")
            
            if self.clear_button:
                command = self.clear_button.cget('command')
                if not command:
                    raise RuntimeError("クリアボタンのコマンドが設定されていません")
            
            # 入力フィールドのイベントバインディングをチェック
            if self.text_input:
                # バインドされたイベントの存在を確認
                bindings = self.text_input.bind()
                expected_bindings = ['<KeyRelease>', '<FocusIn>', '<FocusOut>', '<Return>']
                for binding in expected_bindings:
                    if binding not in str(bindings):
                        self.error_handler.log_warning(f"入力フィールドの{binding}イベントがバインドされていない可能性があります")
                
                # ウィンドウレベルのキーボードショートカットをチェック
                root_bindings = self.root.bind()
                expected_root_bindings = ['<Return>', '<Control-c>', '<Control-l>', '<F5>', '<Escape>', '<Configure>']
                for binding in expected_root_bindings:
                    if binding not in str(root_bindings):
                        self.error_handler.log_warning(f"ウィンドウレベルの{binding}イベントがバインドされていない可能性があります")
            
            # QRDisplayComponentの統合をチェック
            if self.qr_display:
                # QRDisplayComponentが正しく配置されているかチェック
                try:
                    self.qr_display.show_placeholder()
                except Exception as e:
                    raise RuntimeError(f"QRDisplayComponentの統合に問題があります: {str(e)}")
            
            self.error_handler.log_info("コンポーネント統合の検証が完了しました")
            
        except Exception as e:
            self.error_handler.log_error(f"コンポーネント統合検証エラー: {str(e)}")
            raise
    
    def _cleanup_resources(self):
        """
        アプリケーション終了時のリソースクリーンアップ
        """
        try:
            # ステータスシステムのクリーンアップ
            if self.status_system:
                self.status_system.destroy()
            
            # QRDisplayComponentのクリーンアップ
            if self.qr_display:
                # QRDisplayComponentは自動的にクリーンアップされるため、
                # 特別な処理は不要
                pass
            
            # アプリケーション状態のクリーンアップ
            self.app_state.reset_qr_state()
            
            self.error_handler.log_info("リソースのクリーンアップが完了しました")
            
        except Exception as e:
            self.error_handler.log_error(f"リソースクリーンアップエラー: {str(e)}")
    
    def _apply_ui_polish(self):
        """UIの最終調整を適用"""
        try:
            if self.ui_polish:
                # コンポーネント辞書を作成
                components = {
                    'text_input': self.text_input,
                    'generate_button': self.generate_button,
                    'copy_button': self.copy_button,
                    'clear_button': self.clear_button
                }
                
                # UI調整を適用
                self.ui_polish.apply_final_polish(components)
                
                self.error_handler.log_info("UIの最終調整が適用されました")
        except Exception as e:
            self.error_handler.log_error(f"UI調整エラー: {str(e)}")
            # UI調整に失敗してもアプリケーションは継続
    
    def _apply_performance_optimizations(self):
        """パフォーマンス最適化を適用"""
        try:
            # 全体的な最適化を適用
            self.performance_optimizer.apply_all_optimizations(self.root)
            
            # メモリ監視を開始
            self.memory_monitor.record_sample()
            
            self.error_handler.log_info("パフォーマンス最適化が適用されました")
        except Exception as e:
            self.error_handler.log_error(f"パフォーマンス最適化エラー: {str(e)}")
            # 最適化に失敗してもアプリケーションは継続
    
    @measure_performance("QRコード生成")
    def run(self):
        """アプリケーションのメインループを開始"""
        try:
            self.error_handler.log_info("アプリケーションを開始します")
            self.root.mainloop()
        except Exception as e:
            self.error_handler.log_error(f"アプリケーション実行エラー: {str(e)}")
            messagebox.showerror("致命的エラー", f"アプリケーションの実行中に致命的なエラーが発生しました:\n{str(e)}")
        finally:
            self.error_handler.log_info("アプリケーションを終了します")
    
    def __del__(self):
        """デストラクタ - リソースのクリーンアップ"""
        # ステータスシステムのクリーンアップ
        if self.status_system:
            self.status_system.destroy()
        
        # QRDisplayComponentがリソースのクリーンアップを処理するため、
        # 追加のクリーンアップは必要ありません
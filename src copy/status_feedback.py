"""
ステータス・フィードバックシステム

このモジュールは、アプリケーション全体のステータス表示とユーザーフィードバックを
統一的に管理するStatusFeedbackSystemクラスを提供します。
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Dict, Any
from enum import Enum
import threading
import time


class StatusType(Enum):
    """ステータスタイプの列挙"""
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    LOADING = "loading"


class StatusFeedbackSystem:
    """ステータス・フィードバックシステムを管理するクラス"""
    
    def __init__(self, parent: tk.Widget):
        """
        StatusFeedbackSystemを初期化
        
        Args:
            parent: 親ウィジェット
        """
        self.parent = parent
        self.status_frame: Optional[ttk.Frame] = None
        self.status_label: Optional[ttk.Label] = None
        self.progress_bar: Optional[ttk.Progressbar] = None
        self.current_status_type: StatusType = StatusType.INFO
        self.auto_clear_timer: Optional[threading.Timer] = None
        
        # ステータスタイプごとの色設定
        self.status_colors = {
            StatusType.INFO: "#2196F3",      # 青
            StatusType.SUCCESS: "#4CAF50",   # 緑
            StatusType.WARNING: "#FF9800",   # オレンジ
            StatusType.ERROR: "#F44336",     # 赤
            StatusType.LOADING: "#9C27B0"    # 紫
        }
        
        # ステータスタイプごとのアイコン（Unicode文字）
        self.status_icons = {
            StatusType.INFO: "ℹ",
            StatusType.SUCCESS: "✓",
            StatusType.WARNING: "⚠",
            StatusType.ERROR: "✗",
            StatusType.LOADING: "⟳"
        }
        
        self._create_status_components()
    
    def _create_status_components(self):
        """ステータス表示コンポーネントを作成"""
        # ステータスフレーム
        self.status_frame = ttk.Frame(self.parent, relief="sunken", borderwidth=1)
        self.status_frame.columnconfigure(0, weight=1)
        
        # ステータスラベル
        self.status_label = ttk.Label(
            self.status_frame,
            text="準備完了",
            font=("Arial", 9),
            foreground=self.status_colors[StatusType.INFO],
            anchor="w"
        )
        self.status_label.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=10, pady=5)
        
        # プログレスバー（初期は非表示）
        self.progress_bar = ttk.Progressbar(
            self.status_frame,
            mode='indeterminate',
            length=200
        )
        # プログレスバーは必要な時のみ表示
    
    def grid(self, **kwargs):
        """
        ステータスフレームをグリッドレイアウトに配置
        
        Args:
            **kwargs: grid()メソッドに渡す引数
        """
        if self.status_frame:
            self.status_frame.grid(**kwargs)
    
    def pack(self, **kwargs):
        """
        ステータスフレームをパックレイアウトに配置
        
        Args:
            **kwargs: pack()メソッドに渡す引数
        """
        if self.status_frame:
            self.status_frame.pack(**kwargs)
    
    def show_status(self, message: str, status_type: StatusType = StatusType.INFO, 
                   auto_clear_seconds: Optional[int] = None):
        """
        ステータスメッセージを表示
        
        Args:
            message: 表示するメッセージ
            status_type: ステータスタイプ
            auto_clear_seconds: 自動クリア時間（秒）、Noneの場合は自動クリアしない
        """
        if not self.status_label:
            return
        
        # 既存の自動クリアタイマーをキャンセル
        self._cancel_auto_clear()
        
        # アイコンとメッセージを組み合わせ
        icon = self.status_icons.get(status_type, "")
        display_message = f"{icon} {message}" if icon else message
        
        # ステータスラベルを更新
        self.status_label.configure(
            text=display_message,
            foreground=self.status_colors.get(status_type, "#000000")
        )
        
        self.current_status_type = status_type
        
        # プログレスバーの表示/非表示を制御
        if status_type == StatusType.LOADING:
            self._show_progress_bar()
        else:
            self._hide_progress_bar()
        
        # 自動クリア設定
        if auto_clear_seconds and auto_clear_seconds > 0:
            self.auto_clear_timer = threading.Timer(
                auto_clear_seconds, 
                self._auto_clear_status
            )
            self.auto_clear_timer.start()
    
    def show_success(self, message: str, auto_clear_seconds: int = 3):
        """
        成功メッセージを表示
        
        Args:
            message: 成功メッセージ
            auto_clear_seconds: 自動クリア時間（秒）
        """
        self.show_status(message, StatusType.SUCCESS, auto_clear_seconds)
    
    def show_error(self, message: str, auto_clear_seconds: Optional[int] = None):
        """
        エラーメッセージを表示
        
        Args:
            message: エラーメッセージ
            auto_clear_seconds: 自動クリア時間（秒）、Noneの場合は自動クリアしない
        """
        self.show_status(message, StatusType.ERROR, auto_clear_seconds)
    
    def show_warning(self, message: str, auto_clear_seconds: int = 5):
        """
        警告メッセージを表示
        
        Args:
            message: 警告メッセージ
            auto_clear_seconds: 自動クリア時間（秒）
        """
        self.show_status(message, StatusType.WARNING, auto_clear_seconds)
    
    def show_info(self, message: str, auto_clear_seconds: Optional[int] = None):
        """
        情報メッセージを表示
        
        Args:
            message: 情報メッセージ
            auto_clear_seconds: 自動クリア時間（秒）、Noneの場合は自動クリアしない
        """
        self.show_status(message, StatusType.INFO, auto_clear_seconds)
    
    def show_loading(self, message: str = "処理中..."):
        """
        ローディングメッセージを表示
        
        Args:
            message: ローディングメッセージ
        """
        self.show_status(message, StatusType.LOADING)
    
    def clear_status(self):
        """ステータスをクリア"""
        self._cancel_auto_clear()
        if self.status_label:
            self.status_label.configure(
                text="準備完了",
                foreground=self.status_colors[StatusType.INFO]
            )
        self._hide_progress_bar()
        self.current_status_type = StatusType.INFO
    
    def get_current_status(self) -> Dict[str, Any]:
        """
        現在のステータス情報を取得
        
        Returns:
            Dict[str, Any]: 現在のステータス情報
        """
        return {
            "message": self.status_label.cget("text") if self.status_label else "",
            "type": self.current_status_type,
            "color": self.status_colors.get(self.current_status_type, "#000000")
        }
    
    def _show_progress_bar(self):
        """プログレスバーを表示"""
        if self.progress_bar:
            self.progress_bar.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=10, pady=(0, 5))
            self.progress_bar.start(10)  # 10ms間隔でアニメーション
    
    def _hide_progress_bar(self):
        """プログレスバーを非表示"""
        if self.progress_bar:
            try:
                self.progress_bar.stop()
                self.progress_bar.grid_remove()
            except tk.TclError:
                # ウィジェットが既に破棄されている場合は無視
                pass
    
    def _cancel_auto_clear(self):
        """自動クリアタイマーをキャンセル"""
        if self.auto_clear_timer:
            self.auto_clear_timer.cancel()
            self.auto_clear_timer = None
    
    def _auto_clear_status(self):
        """自動クリア処理"""
        if self.status_label and self.current_status_type != StatusType.ERROR:
            # エラーメッセージは自動クリアしない（明示的にクリアされるまで表示）
            self.clear_status()
    
    def update_status_with_progress(self, message: str, progress_callback=None):
        """
        プログレス付きでステータスを更新
        
        Args:
            message: ステータスメッセージ
            progress_callback: プログレス更新コールバック関数
        """
        self.show_loading(message)
        
        if progress_callback:
            # バックグラウンドでプログレス処理を実行
            def run_progress():
                try:
                    progress_callback()
                except Exception as e:
                    # エラーが発生した場合はエラーステータスを表示
                    self.show_error(f"処理中にエラーが発生しました: {str(e)}")
            
            progress_thread = threading.Thread(target=run_progress)
            progress_thread.daemon = True
            progress_thread.start()
    
    def flash_status(self, message: str, status_type: StatusType = StatusType.INFO, 
                    flash_count: int = 3, flash_interval: float = 0.5):
        """
        ステータスメッセージを点滅表示
        
        Args:
            message: 表示するメッセージ
            status_type: ステータスタイプ
            flash_count: 点滅回数
            flash_interval: 点滅間隔（秒）
        """
        def flash():
            original_message = self.status_label.cget("text") if self.status_label else ""
            original_color = self.status_label.cget("foreground") if self.status_label else "#000000"
            
            for i in range(flash_count):
                # メッセージ表示
                self.show_status(message, status_type)
                time.sleep(flash_interval)
                
                # 一時的にクリア
                if self.status_label:
                    self.status_label.configure(text="", foreground=original_color)
                time.sleep(flash_interval)
            
            # 元のメッセージに戻す
            if self.status_label:
                self.status_label.configure(text=original_message, foreground=original_color)
        
        # バックグラウンドで点滅処理を実行
        flash_thread = threading.Thread(target=flash)
        flash_thread.daemon = True
        flash_thread.start()
    
    def set_status_style(self, status_type: StatusType, color: str, icon: str = ""):
        """
        ステータスタイプのスタイルをカスタマイズ
        
        Args:
            status_type: ステータスタイプ
            color: 色
            icon: アイコン文字
        """
        self.status_colors[status_type] = color
        if icon:
            self.status_icons[status_type] = icon
    
    def destroy(self):
        """リソースのクリーンアップ"""
        self._cancel_auto_clear()
        self._hide_progress_bar()
        if self.status_frame:
            try:
                self.status_frame.destroy()
            except tk.TclError:
                # ウィジェットが既に破棄されている場合は無視
                pass


class StatusFeedbackMixin:
    """ステータスフィードバック機能をクラスに追加するためのMixin"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.status_system: Optional[StatusFeedbackSystem] = None
    
    def setup_status_feedback(self, parent: tk.Widget):
        """
        ステータスフィードバックシステムをセットアップ
        
        Args:
            parent: 親ウィジェット
        """
        self.status_system = StatusFeedbackSystem(parent)
    
    def show_status_message(self, message: str, status_type: StatusType = StatusType.INFO, 
                           auto_clear_seconds: Optional[int] = None):
        """
        ステータスメッセージを表示（Mixinメソッド）
        
        Args:
            message: 表示するメッセージ
            status_type: ステータスタイプ
            auto_clear_seconds: 自動クリア時間（秒）
        """
        if self.status_system:
            self.status_system.show_status(message, status_type, auto_clear_seconds)
    
    def show_success_message(self, message: str, auto_clear_seconds: int = 3):
        """成功メッセージを表示（Mixinメソッド）"""
        if self.status_system:
            self.status_system.show_success(message, auto_clear_seconds)
    
    def show_error_message(self, message: str, auto_clear_seconds: Optional[int] = None):
        """エラーメッセージを表示（Mixinメソッド）"""
        if self.status_system:
            self.status_system.show_error(message, auto_clear_seconds)
    
    def show_loading_message(self, message: str = "処理中..."):
        """ローディングメッセージを表示（Mixinメソッド）"""
        if self.status_system:
            self.status_system.show_loading(message)
    
    def clear_status_message(self):
        """ステータスメッセージをクリア（Mixinメソッド）"""
        if self.status_system:
            self.status_system.clear_status()
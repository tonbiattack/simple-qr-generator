"""
UI最終調整とポリッシュ機能

このモジュールは、QRコードジェネレーターアプリケーションのUIを
最終的に調整し、ユーザーエクスペリエンスを向上させる機能を提供します。
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Dict, Any
import platform


class UIPolishManager:
    """UI最終調整とポリッシュを管理するクラス"""
    
    def __init__(self, root: tk.Tk):
        """
        UIPolishManagerを初期化
        
        Args:
            root: メインウィンドウ
        """
        self.root = root
        self.platform = platform.system()
        self.dpi_scale = self._get_dpi_scale()
        
        # カスタムスタイルの設定
        self.style = ttk.Style()
        self._setup_custom_styles()
    
    def _get_dpi_scale(self) -> float:
        """DPIスケールを取得"""
        try:
            # Windows DPI対応
            if self.platform == "Windows":
                import ctypes
                try:
                    # Windows 8.1以降のDPI対応
                    ctypes.windll.shcore.SetProcessDpiAwareness(1)
                    dpi = ctypes.windll.user32.GetDpiForWindow(self.root.winfo_id())
                    return dpi / 96.0  # 96 DPIを基準とする
                except:
                    return 1.0
            else:
                # macOS/Linuxの場合
                return self.root.tk.call('tk', 'scaling')
        except:
            return 1.0
    
    def _setup_custom_styles(self):
        """カスタムスタイルを設定"""
        # テーマの設定（プラットフォーム別）
        if self.platform == "Windows":
            try:
                self.style.theme_use('vista')
            except:
                self.style.theme_use('clam')
        elif self.platform == "Darwin":  # macOS
            try:
                self.style.theme_use('aqua')
            except:
                self.style.theme_use('clam')
        else:  # Linux
            self.style.theme_use('clam')
        
        # カスタムボタンスタイル
        self.style.configure(
            "Primary.TButton",
            font=("Arial", int(10 * self.dpi_scale), "bold"),
            padding=(int(10 * self.dpi_scale), int(6 * self.dpi_scale))
        )
        
        self.style.configure(
            "Secondary.TButton",
            font=("Arial", int(9 * self.dpi_scale)),
            padding=(int(8 * self.dpi_scale), int(4 * self.dpi_scale))
        )
        
        # カスタムラベルスタイル
        self.style.configure(
            "Title.TLabel",
            font=("Arial", int(16 * self.dpi_scale), "bold"),
            foreground="#2c3e50"
        )
        
        self.style.configure(
            "Subtitle.TLabel",
            font=("Arial", int(11 * self.dpi_scale)),
            foreground="#34495e"
        )
        
        # カスタム入力フィールドスタイル
        self.style.configure(
            "Custom.TEntry",
            fieldbackground="#ffffff",
            borderwidth=2,
            relief="solid",
            padding=(int(8 * self.dpi_scale), int(6 * self.dpi_scale))
        )
        
        # フォーカス時のスタイル
        self.style.map(
            "Custom.TEntry",
            focuscolor=[('!focus', 'none'), ('focus', '#3498db')]
        )
        
        # ボタンのホバー効果
        self.style.map(
            "Primary.TButton",
            background=[('active', '#3498db'), ('pressed', '#2980b9')],
            foreground=[('active', 'white'), ('pressed', 'white')]
        )
        
        self.style.map(
            "Secondary.TButton",
            background=[('active', '#95a5a6'), ('pressed', '#7f8c8d')]
        )
    
    def apply_window_polish(self):
        """ウィンドウの最終調整を適用"""
        # ウィンドウアイコンの設定（可能な場合）
        try:
            # アプリケーションアイコンを設定（存在する場合）
            icon_path = "assets/icon.ico" if self.platform == "Windows" else "assets/icon.png"
            self.root.iconbitmap(icon_path)
        except:
            # アイコンファイルが存在しない場合は無視
            pass
        
        # ウィンドウの中央配置
        self._center_window()
        
        # ウィンドウの最小サイズと最大サイズを設定
        min_width = int(450 * self.dpi_scale)
        min_height = int(550 * self.dpi_scale)
        max_width = int(800 * self.dpi_scale)
        max_height = int(900 * self.dpi_scale)
        
        self.root.minsize(min_width, min_height)
        self.root.maxsize(max_width, max_height)
        
        # ウィンドウのリサイズ可能性を設定
        self.root.resizable(True, True)
        
        # プラットフォーム固有の調整
        if self.platform == "Darwin":  # macOS
            # macOS固有のウィンドウ設定
            self.root.createcommand('tk::mac::ReopenApplication', self.root.deiconify)
        elif self.platform == "Windows":
            # Windows固有の設定
            try:
                # タスクバーアイコンの設定
                import ctypes
                myappid = 'private.qr.generator.1.0'
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
            except:
                pass
    
    def _center_window(self):
        """ウィンドウを画面中央に配置"""
        self.root.update_idletasks()
        
        # 現在のウィンドウサイズを取得
        window_width = self.root.winfo_reqwidth()
        window_height = self.root.winfo_reqheight()
        
        # デフォルトサイズが小さすぎる場合は調整
        if window_width < 500:
            window_width = int(500 * self.dpi_scale)
        if window_height < 600:
            window_height = int(600 * self.dpi_scale)
        
        # 画面サイズを取得
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # 中央配置の座標を計算
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        # ウィンドウを配置
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    def apply_component_polish(self, components: Dict[str, Any]):
        """コンポーネントの最終調整を適用"""
        # タイトルラベルの調整
        if 'title_label' in components:
            title_label = components['title_label']
            title_label.configure(style="Title.TLabel")
        
        # 入力ラベルの調整
        if 'input_label' in components:
            input_label = components['input_label']
            input_label.configure(style="Subtitle.TLabel")
        
        # 入力フィールドの調整
        if 'text_input' in components:
            text_input = components['text_input']
            text_input.configure(
                style="Custom.TEntry",
                font=("Arial", int(11 * self.dpi_scale))
            )
        
        # ボタンの調整
        if 'generate_button' in components:
            generate_button = components['generate_button']
            generate_button.configure(
                style="Primary.TButton",
                text="🔲 QRコードを生成"  # アイコン追加
            )
        
        if 'copy_button' in components:
            copy_button = components['copy_button']
            copy_button.configure(
                style="Secondary.TButton",
                text="📋 クリップボードにコピー"  # アイコン追加
            )
        
        if 'clear_button' in components:
            clear_button = components['clear_button']
            clear_button.configure(
                style="Secondary.TButton",
                text="🗑️ クリア"  # アイコン追加
            )
    
    def apply_accessibility_improvements(self):
        """アクセシビリティの改善を適用"""
        # キーボードナビゲーションの改善
        self._setup_keyboard_navigation()
        
        # ハイコントラストモード対応
        self._setup_high_contrast_support()
        
        # スクリーンリーダー対応
        self._setup_screen_reader_support()
    
    def _setup_keyboard_navigation(self):
        """キーボードナビゲーションを設定"""
        # Tabキーでのフォーカス移動を改善
        def on_tab_key(event):
            # 現在のフォーカスウィジェットを取得
            current_widget = self.root.focus_get()
            
            # フォーカス可能なウィジェットのリストを作成
            focusable_widgets = []
            for widget in self.root.winfo_children():
                if hasattr(widget, 'focus_set') and widget.winfo_viewable():
                    focusable_widgets.append(widget)
            
            # 次のウィジェットにフォーカスを移動
            if current_widget in focusable_widgets:
                current_index = focusable_widgets.index(current_widget)
                next_index = (current_index + 1) % len(focusable_widgets)
                focusable_widgets[next_index].focus_set()
            
            return "break"
        
        # Tabキーのバインド
        self.root.bind('<Tab>', on_tab_key)
        self.root.bind('<Shift-Tab>', lambda e: on_tab_key(e))
    
    def _setup_high_contrast_support(self):
        """ハイコントラストモード対応を設定"""
        try:
            # システムのハイコントラストモードを検出
            if self.platform == "Windows":
                import winreg
                try:
                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                                       r"Control Panel\Accessibility\HighContrast")
                    flags, _ = winreg.QueryValueEx(key, "Flags")
                    winreg.CloseKey(key)
                    
                    if flags & 1:  # ハイコントラストモードが有効
                        self._apply_high_contrast_theme()
                except:
                    pass
        except:
            pass
    
    def _apply_high_contrast_theme(self):
        """ハイコントラストテーマを適用"""
        # ハイコントラスト用の色設定
        high_contrast_colors = {
            'bg': '#000000',
            'fg': '#ffffff',
            'select_bg': '#0078d4',
            'select_fg': '#ffffff',
            'button_bg': '#404040',
            'button_fg': '#ffffff'
        }
        
        # スタイルを更新
        self.style.configure(".", background=high_contrast_colors['bg'])
        self.style.configure(".", foreground=high_contrast_colors['fg'])
        self.style.configure("TButton", background=high_contrast_colors['button_bg'])
        self.style.configure("TButton", foreground=high_contrast_colors['button_fg'])
    
    def _setup_screen_reader_support(self):
        """スクリーンリーダー対応を設定"""
        # ウィジェットにアクセシビリティ属性を追加
        def add_accessibility_attributes(widget, description: str, role: str = ""):
            try:
                # アクセシビリティ属性を設定
                widget.configure(takefocus=True)
                
                # ツールチップとして説明を追加
                self._create_tooltip(widget, description)
                
            except:
                pass
    
    def _create_tooltip(self, widget, text: str):
        """ツールチップを作成"""
        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            
            label = tk.Label(
                tooltip,
                text=text,
                background="#ffffe0",
                relief="solid",
                borderwidth=1,
                font=("Arial", int(9 * self.dpi_scale))
            )
            label.pack()
            
            # 3秒後にツールチップを非表示
            tooltip.after(3000, tooltip.destroy)
            widget.tooltip = tooltip
        
        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                try:
                    widget.tooltip.destroy()
                except:
                    pass
        
        widget.bind('<Enter>', on_enter)
        widget.bind('<Leave>', on_leave)
    
    def apply_performance_optimizations(self):
        """パフォーマンス最適化を適用"""
        # ウィジェットの描画最適化
        self.root.configure(background='#f0f0f0')
        
        # 不要な更新を削減
        self.root.update_idletasks()
        
        # メモリ使用量の最適化
        import gc
        gc.collect()
    
    def apply_final_polish(self, components: Optional[Dict[str, Any]] = None):
        """最終的なUI調整を一括適用"""
        print("UIの最終調整を適用中...")
        
        # ウィンドウの調整
        self.apply_window_polish()
        
        # コンポーネントの調整
        if components:
            self.apply_component_polish(components)
        
        # アクセシビリティの改善
        self.apply_accessibility_improvements()
        
        # パフォーマンス最適化
        self.apply_performance_optimizations()
        
        print("✓ UIの最終調整が完了しました")


def create_modern_color_scheme() -> Dict[str, str]:
    """モダンなカラースキームを作成"""
    return {
        'primary': '#3498db',      # 青
        'secondary': '#2ecc71',    # 緑
        'accent': '#e74c3c',       # 赤
        'warning': '#f39c12',      # オレンジ
        'info': '#9b59b6',         # 紫
        'light': '#ecf0f1',        # 薄いグレー
        'dark': '#2c3e50',         # 濃いグレー
        'background': '#ffffff',   # 白
        'text': '#2c3e50',         # テキスト色
        'border': '#bdc3c7'        # ボーダー色
    }


def apply_modern_styling(style: ttk.Style, colors: Dict[str, str]):
    """モダンなスタイリングを適用"""
    # ボタンスタイル
    style.configure(
        "Modern.TButton",
        background=colors['primary'],
        foreground='white',
        borderwidth=0,
        focuscolor='none',
        padding=(12, 8)
    )
    
    style.map(
        "Modern.TButton",
        background=[('active', colors['secondary']), ('pressed', colors['dark'])]
    )
    
    # 入力フィールドスタイル
    style.configure(
        "Modern.TEntry",
        fieldbackground=colors['background'],
        borderwidth=2,
        relief='solid',
        bordercolor=colors['border'],
        focuscolor=colors['primary']
    )
    
    # ラベルスタイル
    style.configure(
        "Modern.TLabel",
        background=colors['background'],
        foreground=colors['text']
    )
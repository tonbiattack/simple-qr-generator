"""
QRコード表示コンポーネント

このモジュールは、QRコード画像を表示するためのコンポーネントを提供します。
PIL画像をTkinter互換フォーマットに変換し、動的サイズ調整とプレースホルダー表示を処理します。
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Tuple, Callable
from PIL import Image, ImageTk, ImageDraw, ImageFont
import io


class QRDisplayComponent:
    """QRコード表示を処理するコンポーネントクラス"""

    def __init__(self, parent: tk.Widget, width: int = 300, height: int = 300):
        """
        QRDisplayComponentを初期化

        Args:
            parent: 親ウィジェット
            width: 表示領域の初期幅
            height: 表示領域の初期高さ
        """
        self.parent = parent
        self.width = width
        self.height = height

        # 表示用のフレームを作成
        self.frame = ttk.Frame(parent, relief="sunken", borderwidth=2)
        self.frame.columnconfigure(0, weight=1)
        self.frame.rowconfigure(0, weight=1)

        # QRコード表示用のラベル
        self.display_label = ttk.Label(
            self.frame,
            text="QRコードがここに表示されます",
            font=("Arial", 10),
            foreground="gray",
            anchor="center"
        )
        self.display_label.grid(row=0, column=0, padx=20,
                                pady=40, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 画像表示用の変数
        self.current_photo_image: Optional[ImageTk.PhotoImage] = None
        self.current_pil_image: Optional[Image.Image] = None

        # プレースホルダー画像を作成
        self.placeholder_image = self._create_placeholder_image()

        # リサイズイベントのバインド
        self.frame.bind("<Configure>", self._on_resize)

        # 初期表示としてプレースホルダーを表示
        self.show_placeholder()

    def grid(self, **kwargs):
        """
        フレームをグリッドレイアウトに配置

        Args:
            **kwargs: grid()メソッドに渡す引数
        """
        self.frame.grid(**kwargs)

    def pack(self, **kwargs):
        """
        フレームをパックレイアウトに配置

        Args:
            **kwargs: pack()メソッドに渡す引数
        """
        self.frame.pack(**kwargs)

    def place(self, **kwargs):
        """
        フレームをプレースレイアウトに配置

        Args:
            **kwargs: place()メソッドに渡す引数
        """
        self.frame.place(**kwargs)

    def display_qr_code(self, image: Image.Image):
        """
        QRコード画像を表示

        Args:
            image: 表示するPIL画像
        """
        if not isinstance(image, Image.Image):
            raise TypeError("表示する画像はPIL.Image型である必要があります")

        # 現在の画像を保存
        self.current_pil_image = image

        # 表示領域に合わせてリサイズ
        resized_image = self._resize_image_to_fit(image)

        # PIL画像をTkinter互換形式に変換
        self.current_photo_image = ImageTk.PhotoImage(resized_image)

        # ラベルに画像を設定
        self.display_label.configure(
            image=self.current_photo_image,
            text="",  # テキストをクリア
            compound=tk.CENTER
        )

    def show_placeholder(self):
        """プレースホルダー画像を表示"""
        # 現在のQR画像をクリア
        self.current_pil_image = None

        # プレースホルダー画像を表示領域に合わせてリサイズ
        resized_placeholder = self._resize_image_to_fit(self.placeholder_image)

        # PIL画像をTkinter互換形式に変換
        self.current_photo_image = ImageTk.PhotoImage(resized_placeholder)

        # ラベルに画像を設定
        self.display_label.configure(
            image=self.current_photo_image,
            text="QRコードがここに表示されます",  # テキストも表示
            compound=tk.CENTER,
            foreground="gray"
        )

    def clear(self):
        """表示をクリア"""
        self.current_pil_image = None
        self.current_photo_image = None
        self.display_label.configure(
            image="",
            text="QRコードがここに表示されます",
            compound=tk.CENTER,
            foreground="gray"
        )

    def get_current_image(self) -> Optional[Image.Image]:
        """
        現在表示されているQRコード画像を取得

        Returns:
            Optional[Image.Image]: 現在表示されている画像、または表示されていない場合はNone
        """
        return self.current_pil_image

    def _create_placeholder_image(self) -> Image.Image:
        """
        プレースホルダー画像を作成

        Returns:
            Image.Image: プレースホルダー画像
        """
        # 白い背景の画像を作成
        image = Image.new('RGB', (self.width, self.height), color='white')
        draw = ImageDraw.Draw(image)

        # 枠線を描画
        draw.rectangle(
            [(10, 10), (self.width - 10, self.height - 10)],
            outline='lightgray',
            width=2
        )

        # QRコードの角を模した四角形を描画
        corner_size = 30
        margin = 20

        # 左上
        draw.rectangle(
            [(margin, margin), (margin + corner_size, margin + corner_size)],
            outline='lightgray',
            width=4
        )

        # 右上
        draw.rectangle(
            [(self.width - margin - corner_size, margin),
             (self.width - margin, margin + corner_size)],
            outline='lightgray',
            width=4
        )

        # 左下
        draw.rectangle(
            [(margin, self.height - margin - corner_size),
             (margin + corner_size, self.height - margin)],
            outline='lightgray',
            width=4
        )

        return image

    def _resize_image_to_fit(self, image: Image.Image) -> Image.Image:
        """
        画像を表示領域に合わせてリサイズ

        Args:
            image: リサイズするPIL画像

        Returns:
            Image.Image: リサイズされた画像
        """
        # 現在のフレームサイズを取得
        frame_width = self.frame.winfo_width()
        frame_height = self.frame.winfo_height()

        # フレームサイズが有効でない場合は初期サイズを使用
        if frame_width <= 1:
            frame_width = self.width
        if frame_height <= 1:
            frame_height = self.height

        # パディングを考慮
        display_width = max(50, frame_width - 40)  # 左右のパディングを考慮
        display_height = max(50, frame_height - 80)  # 上下のパディングを考慮

        # 元の画像のサイズとアスペクト比を取得
        img_width, img_height = image.size
        img_aspect = img_width / img_height

        # 表示領域のアスペクト比を計算
        display_aspect = display_width / display_height

        # アスペクト比に基づいて新しいサイズを計算
        if img_aspect > display_aspect:
            # 画像が表示領域より横長の場合
            new_width = display_width
            new_height = int(display_width / img_aspect)
        else:
            # 画像が表示領域より縦長の場合
            new_height = display_height
            new_width = int(display_height * img_aspect)

        # 画像をリサイズ
        return image.resize((new_width, new_height), Image.Resampling.LANCZOS)

    def _on_resize(self, event):
        """
        リサイズイベントのハンドラー

        Args:
            event: リサイズイベント
        """
        # 現在表示されている画像がある場合は再表示
        if self.current_pil_image:
            self.display_qr_code(self.current_pil_image)
        else:
            self.show_placeholder()

"""
データモデルとコア設定クラス

このモジュールは、QRコード生成アプリケーションで使用される
データクラスと設定クラスを定義します。
"""

from dataclasses import dataclass
from typing import Optional
import qrcode
from PIL import Image


@dataclass
class QRConfig:
    """QRコード生成設定を管理するデータクラス"""
    version: int = 1
    error_correction: int = qrcode.constants.ERROR_CORRECT_L
    box_size: int = 10
    border: int = 4
    fill_color: str = "black"
    back_color: str = "white"
    
    def __post_init__(self):
        """初期化後の検証"""
        if self.version < 1 or self.version > 40:
            raise ValueError("QRコードのバージョンは1から40の間である必要があります")
        if self.box_size < 1:
            raise ValueError("ボックスサイズは1以上である必要があります")
        if self.border < 0:
            raise ValueError("ボーダーは0以上である必要があります")


@dataclass
class AppState:
    """アプリケーション状態を追跡するデータクラス"""
    current_text: str = ""
    current_qr_image: Optional[Image.Image] = None
    is_qr_generated: bool = False
    last_error: Optional[str] = None
    
    def reset_qr_state(self):
        """QRコード関連の状態をリセット"""
        self.current_text = ""
        self.current_qr_image = None
        self.is_qr_generated = False
        self.last_error = None
    
    def set_error(self, error_message: str):
        """エラー状態を設定"""
        self.current_qr_image = None
        self.is_qr_generated = False
        self.last_error = error_message
    
    def set_qr_generated(self, image: Image.Image, text: str):
        """QRコード生成成功状態を設定"""
        self.current_qr_image = image
        self.current_text = text
        self.is_qr_generated = True
        self.last_error = None
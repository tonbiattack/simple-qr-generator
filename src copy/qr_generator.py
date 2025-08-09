"""
QRコード生成サービス

このモジュールは、テキスト入力からQRコードを生成するための
QRCodeGeneratorクラスを提供します。
"""

import qrcode
from PIL import Image
from typing import Tuple, Optional
from src.models import QRConfig


class QRCodeGenerator:
    """QRコード生成を処理するサービスクラス"""
    
    def __init__(self, config: Optional[QRConfig] = None):
        """
        QRCodeGeneratorを初期化
        
        Args:
            config: QRコード生成設定。Noneの場合はデフォルト設定を使用
        """
        self.config = config or QRConfig()
    
    def validate_input(self, text: str) -> bool:
        """
        QRコード生成用の入力テキストを検証
        
        Args:
            text: 検証するテキスト
            
        Returns:
            bool: 入力が有効な場合True、無効な場合False
            
        Raises:
            ValueError: 入力が無効な場合、詳細なエラーメッセージと共に発生
        """
        if not isinstance(text, str):
            raise ValueError("入力はテキスト（文字列）である必要があります")
        
        if not text or text.strip() == "":
            raise ValueError("入力テキストが空です。QRコードを生成するにはテキストを入力してください")
        
        # QRコードの最大容量チェック（バージョン40、エラー訂正レベルLで約7000文字）
        max_length = 7000
        if len(text) > max_length:
            raise ValueError(f"入力テキストが長すぎます。最大{max_length}文字まで対応しています")
        
        # 制御文字のチェック（改行とタブは許可）
        allowed_control_chars = {'\n', '\t', '\r'}
        for char in text:
            if char.isprintable() or char in allowed_control_chars:
                continue
            else:
                raise ValueError("入力に無効な制御文字が含まれています")
        
        return True
    
    def generate_qr_code(self, text: str, size: Optional[Tuple[int, int]] = None) -> Image.Image:
        """
        テキスト入力からQRコード画像を生成
        
        Args:
            text: QRコードに埋め込むテキスト
            size: 出力画像のサイズ（幅, 高さ）。Noneの場合は自動サイズ
            
        Returns:
            PIL.Image: 生成されたQRコード画像
            
        Raises:
            ValueError: 入力が無効な場合
            RuntimeError: QRコード生成に失敗した場合
        """
        try:
            # 入力検証
            self.validate_input(text)
            
            # QRコードオブジェクトを作成
            qr = qrcode.QRCode(
                version=self.config.version,
                error_correction=self.config.error_correction,
                box_size=self.config.box_size,
                border=self.config.border,
            )
            
            # データを追加
            qr.add_data(text)
            qr.make(fit=True)
            
            # 画像を生成
            qr_image = qr.make_image(
                fill_color=self.config.fill_color,
                back_color=self.config.back_color
            )
            
            # qrcode.image.pil.PilImageをPIL.Image.Imageに変換
            if hasattr(qr_image, '_img'):
                pil_image = qr_image._img
            else:
                # フォールバック: qr_imageを直接PIL画像として扱う
                pil_image = qr_image.convert('RGB')
            
            # サイズが指定されている場合はリサイズ
            if size is not None:
                if not isinstance(size, tuple) or len(size) != 2:
                    raise ValueError("サイズは(幅, 高さ)のタプルで指定してください")
                
                width, height = size
                if width <= 0 or height <= 0:
                    raise ValueError("サイズは正の値で指定してください")
                
                # アスペクト比を維持してリサイズ
                pil_image = pil_image.resize(size, Image.Resampling.LANCZOS)
            
            return pil_image
            
        except ValueError:
            # 入力検証エラーはそのまま再発生
            raise
        except Exception as e:
            # その他のエラーはRuntimeErrorとして包む
            raise RuntimeError(f"QRコードの生成中にエラーが発生しました: {str(e)}")
    
    def update_config(self, config: QRConfig):
        """
        QRコード生成設定を更新
        
        Args:
            config: 新しい設定
        """
        if not isinstance(config, QRConfig):
            raise ValueError("設定はQRConfigオブジェクトである必要があります")
        
        self.config = config
    
    def get_config(self) -> QRConfig:
        """
        現在のQRコード生成設定を取得
        
        Returns:
            QRConfig: 現在の設定
        """
        return self.config
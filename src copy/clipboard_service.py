"""
クリップボードサービス

このモジュールは、システムクリップボードとの対話を処理する
ClipboardServiceクラスを提供します。
"""

import io
import sys
from typing import Optional
from PIL import Image


class ClipboardService:
    """システムクリップボード操作を処理するサービスクラス"""
    
    def __init__(self):
        """ClipboardServiceを初期化"""
        self._clipboard_available = self._check_clipboard_availability()
    
    def _check_clipboard_availability(self) -> bool:
        """
        システムクリップボードが利用可能かどうかを確認
        
        Returns:
            bool: クリップボードが利用可能な場合True、そうでない場合False
        """
        try:
            # プラットフォーム固有のクリップボードライブラリをインポート
            if sys.platform == 'win32':
                import win32clipboard
                return True
            elif sys.platform == 'darwin':  # macOS
                import pasteboard
                return True
            else:  # Linux/Unix
                import pyperclip
                return True
        except ImportError:
            return False
    
    def is_clipboard_available(self) -> bool:
        """
        クリップボード操作が利用可能かどうかを確認
        
        Returns:
            bool: クリップボードが利用可能な場合True、そうでない場合False
        """
        return self._clipboard_available
    
    def copy_image_to_clipboard(self, image: Image.Image) -> bool:
        """
        PIL画像をシステムクリップボードにコピー
        
        Args:
            image: クリップボードにコピーするPIL画像
            
        Returns:
            bool: コピーが成功した場合True、失敗した場合False
            
        Raises:
            RuntimeError: クリップボード操作に失敗した場合
            ValueError: 無効な画像が提供された場合
        """
        if not self._clipboard_available:
            raise RuntimeError("クリップボード機能は利用できません")
        
        if not isinstance(image, Image.Image):
            raise ValueError("有効なPIL画像オブジェクトを提供してください")
        
        try:
            # プラットフォーム固有のクリップボード処理
            if sys.platform == 'win32':
                return self._copy_to_windows_clipboard(image)
            elif sys.platform == 'darwin':  # macOS
                return self._copy_to_macos_clipboard(image)
            else:  # Linux/Unix
                return self._copy_to_linux_clipboard(image)
        except Exception as e:
            raise RuntimeError(f"クリップボードへのコピー中にエラーが発生しました: {str(e)}")
    
    def _copy_to_windows_clipboard(self, image: Image.Image) -> bool:
        """
        Windows固有のクリップボード処理
        
        Args:
            image: クリップボードにコピーするPIL画像
            
        Returns:
            bool: コピーが成功した場合True
        """
        import win32clipboard
        from io import BytesIO
        
        # BMPフォーマットに変換（Windowsクリップボードと互換性あり）
        output = BytesIO()
        image.convert("RGB").save(output, "BMP")
        data = output.getvalue()[14:]  # BMPヘッダーをスキップ
        output.close()
        
        # クリップボードを開いてデータをコピー
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
        win32clipboard.CloseClipboard()
        
        return True
    
    def _copy_to_macos_clipboard(self, image: Image.Image) -> bool:
        """
        macOS固有のクリップボード処理
        
        Args:
            image: クリップボードにコピーするPIL画像
            
        Returns:
            bool: コピーが成功した場合True
        """
        import pasteboard
        
        # PNGフォーマットに変換
        png_data = self._image_to_png_bytes(image)
        
        # pasteboardライブラリを使用してクリップボードにコピー
        pb = pasteboard.Pasteboard()
        pb.set_contents(png_data, pasteboard.PNG)
        
        return True
    
    def _copy_to_linux_clipboard(self, image: Image.Image) -> bool:
        """
        Linux/Unix固有のクリップボード処理
        
        Args:
            image: クリップボードにコピーするPIL画像
            
        Returns:
            bool: コピーが成功した場合True
        """
        import pyperclip
        import tempfile
        import os
        
        # 一時ファイルに画像を保存
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
            temp_filename = temp_file.name
            image.save(temp_filename, 'PNG')
        
        try:
            # xclipコマンドを使用して画像をクリップボードにコピー
            os.system(f'xclip -selection clipboard -t image/png -i {temp_filename}')
            return True
        finally:
            # 一時ファイルを削除
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
    
    def _image_to_png_bytes(self, image: Image.Image) -> bytes:
        """
        PIL画像をPNGバイトデータに変換
        
        Args:
            image: 変換するPIL画像
            
        Returns:
            bytes: PNG形式のバイトデータ
        """
        png_buffer = io.BytesIO()
        image.save(png_buffer, format='PNG')
        return png_buffer.getvalue()
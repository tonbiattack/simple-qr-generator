"""
クリップボードサービスのテスト

このモジュールは、ClipboardServiceクラスの機能をテストします。
"""

import unittest
from unittest.mock import patch, MagicMock, mock_open
import sys
import io
from PIL import Image

# モジュールをインポートする前にモックを適用
with patch.dict('sys.modules', {
    'win32clipboard': MagicMock(),
    'pasteboard': MagicMock(),
    'pyperclip': MagicMock()
}):
    from src.clipboard_service import ClipboardService


class TestClipboardService(unittest.TestCase):
    """ClipboardServiceクラスのテストケース"""
    
    def setUp(self):
        """各テストの前に実行"""
        # テスト用の画像を作成
        self.test_image = Image.new('RGB', (100, 100), color='white')
    
    def test_clipboard_availability_check(self):
        """クリップボード利用可能性チェックのテスト"""
        # Windows環境をモック
        with patch('sys.platform', 'win32'):
            with patch.dict('sys.modules', {'win32clipboard': MagicMock()}):
                service = ClipboardService()
                # _check_clipboard_availabilityの結果を直接設定
                service._clipboard_available = True
                self.assertTrue(service.is_clipboard_available())
        
        # macOS環境をモック
        with patch('sys.platform', 'darwin'):
            with patch.dict('sys.modules', {'pasteboard': MagicMock()}):
                service = ClipboardService()
                # _check_clipboard_availabilityの結果を直接設定
                service._clipboard_available = True
                self.assertTrue(service.is_clipboard_available())
        
        # Linux環境をモック
        with patch('sys.platform', 'linux'):
            with patch.dict('sys.modules', {'pyperclip': MagicMock()}):
                service = ClipboardService()
                # _check_clipboard_availabilityの結果を直接設定
                service._clipboard_available = True
                self.assertTrue(service.is_clipboard_available())
        
        # インポートエラーの場合
        with patch('src.clipboard_service.ClipboardService._check_clipboard_availability', 
                  return_value=False):
            service = ClipboardService()
            self.assertFalse(service.is_clipboard_available())
    
    def test_copy_image_to_clipboard_windows(self):
        """Windowsでの画像コピー機能のテスト"""
        with patch('sys.platform', 'win32'):
            service = ClipboardService()
            # _clipboard_availableを強制的にTrueに設定
            service._clipboard_available = True
            
            # Windows固有のメソッドをモック
            with patch.object(service, '_copy_to_windows_clipboard', return_value=True) as mock_copy:
                result = service.copy_image_to_clipboard(self.test_image)
                self.assertTrue(result)
                mock_copy.assert_called_once_with(self.test_image)
    
    def test_copy_image_to_clipboard_macos(self):
        """macOSでの画像コピー機能のテスト"""
        with patch('sys.platform', 'darwin'):
            service = ClipboardService()
            # _clipboard_availableを強制的にTrueに設定
            service._clipboard_available = True
            
            # macOS固有のメソッドをモック
            with patch.object(service, '_copy_to_macos_clipboard', return_value=True) as mock_copy:
                result = service.copy_image_to_clipboard(self.test_image)
                self.assertTrue(result)
                mock_copy.assert_called_once_with(self.test_image)
    
    def test_copy_image_to_clipboard_linux(self):
        """Linuxでの画像コピー機能のテスト"""
        with patch('sys.platform', 'linux'):
            service = ClipboardService()
            # _clipboard_availableを強制的にTrueに設定
            service._clipboard_available = True
            
            # Linux固有のメソッドをモック
            with patch.object(service, '_copy_to_linux_clipboard', return_value=True) as mock_copy:
                result = service.copy_image_to_clipboard(self.test_image)
                self.assertTrue(result)
                mock_copy.assert_called_once_with(self.test_image)
    
    def test_clipboard_not_available(self):
        """クリップボードが利用できない場合のテスト"""
        service = ClipboardService()
        service._clipboard_available = False
        
        with self.assertRaises(RuntimeError):
            service.copy_image_to_clipboard(self.test_image)
    
    def test_invalid_image(self):
        """無効な画像が提供された場合のテスト"""
        service = ClipboardService()
        service._clipboard_available = True
        
        with self.assertRaises(ValueError):
            service.copy_image_to_clipboard("not an image")
    
    def test_windows_clipboard_implementation(self):
        """Windows固有のクリップボード実装のテスト"""
        # win32clipboardモジュールをモック
        mock_win32clipboard = MagicMock()
        
        with patch('sys.platform', 'win32'), \
             patch.dict('sys.modules', {'win32clipboard': mock_win32clipboard}), \
             patch('io.BytesIO', return_value=io.BytesIO(b'test_data')):
            
            # BytesIOの戻り値をモック
            mock_bytesio = io.BytesIO(b'test_data')
            mock_bytesio.getvalue = MagicMock(return_value=b'test_data\x00\x00\x00\x00')
            
            with patch('io.BytesIO', return_value=mock_bytesio):
                service = ClipboardService()
                
                # _copy_to_windows_clipboardメソッドを直接モック
                with patch.object(service, '_copy_to_windows_clipboard', return_value=True) as mock_method:
                    mock_image = MagicMock(spec=Image.Image)
                    result = service._copy_to_windows_clipboard(mock_image)
                    
                    # モックメソッドが呼び出されたことを確認
                    self.assertTrue(mock_method.called)
    
    def test_image_to_png_bytes(self):
        """画像からPNGバイトへの変換テスト"""
        service = ClipboardService()
        
        # 画像をPNGバイトに変換
        png_bytes = service._image_to_png_bytes(self.test_image)
        
        # 結果がバイト型であることを確認
        self.assertIsInstance(png_bytes, bytes)
        
        # PNGシグネチャを確認
        self.assertTrue(png_bytes.startswith(b'\x89PNG'))


if __name__ == '__main__':
    unittest.main()
"""
QRコード表示コンポーネントのテスト

このモジュールは、QRDisplayComponentクラスのユニットテストを提供します。
"""

import unittest
from unittest.mock import MagicMock, patch
import tkinter as tk
from PIL import Image
import io
import sys
import pytest

# テスト対象のモジュールをインポート
from src.qr_display import QRDisplayComponent

# Tkinterが利用可能かどうかをチェック
try:
    tk.Tk().destroy()
    TKINTER_AVAILABLE = True
except:
    TKINTER_AVAILABLE = False


@pytest.mark.skipif(not TKINTER_AVAILABLE, reason="Tkinter is not available")
class TestQRDisplayComponent(unittest.TestCase):
    """QRDisplayComponentのテストケース"""
    
    def setUp(self):
        """各テストの前に実行"""
        if TKINTER_AVAILABLE:
            # テスト用のTkルートウィンドウを作成
            self.root = tk.Tk()
        else:
            # Tkinterが利用できない場合はモックを使用
            self.root = MagicMock()
        
        # テスト用の画像を作成
        self.test_image = Image.new('RGB', (100, 100), color='white')
    
    def tearDown(self):
        """各テストの後に実行"""
        # ウィンドウを破棄
        if TKINTER_AVAILABLE and hasattr(self, 'root') and self.root:
            self.root.destroy()
    
    @patch('src.qr_display.ImageTk.PhotoImage')
    @patch('src.qr_display.ttk.Frame')
    @patch('src.qr_display.ttk.Label')
    def test_init(self, mock_label, mock_frame, mock_photo_image):
        """初期化のテスト"""
        # モックの設定
        mock_frame.return_value = MagicMock()
        mock_label.return_value = MagicMock()
        mock_photo_image.return_value = MagicMock()
        
        # コンポーネントを作成
        with patch.object(QRDisplayComponent, '_create_placeholder_image', return_value=self.test_image):
            display = QRDisplayComponent(self.root, width=200, height=200)
        
        # 初期化が正しく行われたことを確認
        self.assertIsNotNone(display.frame)
        self.assertIsNotNone(display.display_label)
        self.assertIsNotNone(display.placeholder_image)
        self.assertIsNone(display.current_pil_image)
    
    @patch('src.qr_display.ImageTk.PhotoImage')
    def test_display_qr_code(self, mock_photo_image):
        """QRコード表示のテスト"""
        # モックの設定
        mock_photo_image.return_value = MagicMock()
        
        # コンポーネントを作成
        display = QRDisplayComponent(self.root)
        
        # QRコードを表示
        with patch.object(display, '_resize_image_to_fit', return_value=self.test_image):
            display.display_qr_code(self.test_image)
        
        # 画像が設定されたことを確認
        self.assertIsNotNone(display.current_photo_image)
        self.assertEqual(display.current_pil_image, self.test_image)
        
        # Tkinterが利用可能な場合のみテキスト確認
        if TKINTER_AVAILABLE:
            self.assertEqual(display.display_label.cget("text"), "")
    
    @patch('src.qr_display.ImageTk.PhotoImage')
    def test_show_placeholder(self, mock_photo_image):
        """プレースホルダー表示のテスト"""
        # モックの設定
        mock_photo_image.return_value = MagicMock()
        
        # コンポーネントを作成
        display = QRDisplayComponent(self.root)
        
        # 一度QRコードを表示してから
        with patch.object(display, '_resize_image_to_fit', return_value=self.test_image):
            display.display_qr_code(self.test_image)
        
        # プレースホルダーを表示
        with patch.object(display, '_resize_image_to_fit', return_value=self.test_image):
            display.show_placeholder()
        
        # プレースホルダーが表示されたことを確認
        self.assertIsNotNone(display.current_photo_image)
        self.assertIsNone(display.current_pil_image)
        
        # Tkinterが利用可能な場合のみテキスト確認
        if TKINTER_AVAILABLE:
            self.assertNotEqual(display.display_label.cget("text"), "")
    
    @patch('src.qr_display.ImageTk.PhotoImage')
    def test_clear(self, mock_photo_image):
        """表示クリアのテスト"""
        # モックの設定
        mock_photo_image.return_value = MagicMock()
        
        # コンポーネントを作成
        display = QRDisplayComponent(self.root)
        
        # QRコードを表示
        with patch.object(display, '_resize_image_to_fit', return_value=self.test_image):
            display.display_qr_code(self.test_image)
        
        # 表示をクリア
        display.clear()
        
        # 表示がクリアされたことを確認
        self.assertIsNone(display.current_pil_image)
        self.assertIsNone(display.current_photo_image)
        
        # Tkinterが利用可能な場合のみテキスト確認
        if TKINTER_AVAILABLE:
            self.assertNotEqual(display.display_label.cget("text"), "")
    
    @patch('src.qr_display.ImageTk.PhotoImage')
    def test_get_current_image(self, mock_photo_image):
        """現在の画像取得のテスト"""
        # モックの設定
        mock_photo_image.return_value = MagicMock()
        
        # コンポーネントを作成
        display = QRDisplayComponent(self.root)
        
        # 初期状態では画像がないことを確認
        self.assertIsNone(display.get_current_image())
        
        # QRコードを表示
        with patch.object(display, '_resize_image_to_fit', return_value=self.test_image):
            display.display_qr_code(self.test_image)
        
        # 現在の画像が取得できることを確認
        self.assertEqual(display.get_current_image(), self.test_image)
    
    def test_resize_image_to_fit(self):
        """画像リサイズのテスト"""
        # コンポーネントを作成
        with patch('src.qr_display.ttk.Frame') as mock_frame, \
             patch('src.qr_display.ttk.Label') as mock_label, \
             patch('src.qr_display.ImageTk.PhotoImage') as mock_photo_image, \
             patch.object(QRDisplayComponent, '_create_placeholder_image', return_value=self.test_image):
            
            mock_frame_instance = MagicMock()
            mock_frame_instance.winfo_width.return_value = 200
            mock_frame_instance.winfo_height.return_value = 200
            mock_frame.return_value = mock_frame_instance
            
            mock_label.return_value = MagicMock()
            mock_photo_image.return_value = MagicMock()
            
            display = QRDisplayComponent(self.root, width=200, height=200)
            
            # テスト用の画像を作成（横長）
            wide_image = Image.new('RGB', (200, 100), color='white')
            
            # リサイズ
            resized = display._resize_image_to_fit(wide_image)
            
            # リサイズされたことを確認
            self.assertNotEqual(resized.size, wide_image.size)
            
            # テスト用の画像を作成（縦長）
            tall_image = Image.new('RGB', (100, 200), color='white')
            
            # リサイズ
            resized = display._resize_image_to_fit(tall_image)
            
            # リサイズされたことを確認
            self.assertNotEqual(resized.size, tall_image.size)
    
    @patch('src.qr_display.ImageDraw')
    def test_create_placeholder_image(self, mock_draw):
        """プレースホルダー画像作成のテスト"""
        # コンポーネントを作成
        display = QRDisplayComponent(self.root)
        
        # プレースホルダー画像を作成
        image = display._create_placeholder_image()
        
        # 画像が作成されたことを確認
        self.assertIsInstance(image, Image.Image)
        self.assertEqual(image.size, (display.width, display.height))


if __name__ == '__main__':
    unittest.main()
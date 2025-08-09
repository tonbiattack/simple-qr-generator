"""
データモデルとコア設定クラスの単体テスト
"""

import unittest
from unittest.mock import Mock
import qrcode
from PIL import Image

from src.models import QRConfig, AppState


class TestQRConfig(unittest.TestCase):
    """QRConfigデータクラスのテスト"""
    
    def test_default_initialization(self):
        """デフォルト値での初期化をテスト"""
        config = QRConfig()
        
        self.assertEqual(config.version, 1)
        self.assertEqual(config.error_correction, qrcode.constants.ERROR_CORRECT_L)
        self.assertEqual(config.box_size, 10)
        self.assertEqual(config.border, 4)
        self.assertEqual(config.fill_color, "black")
        self.assertEqual(config.back_color, "white")
    
    def test_custom_initialization(self):
        """カスタム値での初期化をテスト"""
        config = QRConfig(
            version=5,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=15,
            border=2,
            fill_color="blue",
            back_color="yellow"
        )
        
        self.assertEqual(config.version, 5)
        self.assertEqual(config.error_correction, qrcode.constants.ERROR_CORRECT_M)
        self.assertEqual(config.box_size, 15)
        self.assertEqual(config.border, 2)
        self.assertEqual(config.fill_color, "blue")
        self.assertEqual(config.back_color, "yellow")
    
    def test_version_validation_too_low(self):
        """バージョンが低すぎる場合のバリデーションをテスト"""
        with self.assertRaises(ValueError) as context:
            QRConfig(version=0)
        
        self.assertIn("QRコードのバージョンは1から40の間である必要があります", str(context.exception))
    
    def test_version_validation_too_high(self):
        """バージョンが高すぎる場合のバリデーションをテスト"""
        with self.assertRaises(ValueError) as context:
            QRConfig(version=41)
        
        self.assertIn("QRコードのバージョンは1から40の間である必要があります", str(context.exception))
    
    def test_box_size_validation(self):
        """ボックスサイズのバリデーションをテスト"""
        with self.assertRaises(ValueError) as context:
            QRConfig(box_size=0)
        
        self.assertIn("ボックスサイズは1以上である必要があります", str(context.exception))
    
    def test_border_validation(self):
        """ボーダーのバリデーションをテスト"""
        with self.assertRaises(ValueError) as context:
            QRConfig(border=-1)
        
        self.assertIn("ボーダーは0以上である必要があります", str(context.exception))
    
    def test_valid_edge_cases(self):
        """有効なエッジケースをテスト"""
        # 最小有効値
        config_min = QRConfig(version=1, box_size=1, border=0)
        self.assertEqual(config_min.version, 1)
        self.assertEqual(config_min.box_size, 1)
        self.assertEqual(config_min.border, 0)
        
        # 最大有効値
        config_max = QRConfig(version=40, box_size=100, border=10)
        self.assertEqual(config_max.version, 40)
        self.assertEqual(config_max.box_size, 100)
        self.assertEqual(config_max.border, 10)


class TestAppState(unittest.TestCase):
    """AppStateデータクラスのテスト"""
    
    def test_default_initialization(self):
        """デフォルト値での初期化をテスト"""
        state = AppState()
        
        self.assertEqual(state.current_text, "")
        self.assertIsNone(state.current_qr_image)
        self.assertFalse(state.is_qr_generated)
        self.assertIsNone(state.last_error)
    
    def test_custom_initialization(self):
        """カスタム値での初期化をテスト"""
        mock_image = Mock(spec=Image.Image)
        state = AppState(
            current_text="test text",
            current_qr_image=mock_image,
            is_qr_generated=True,
            last_error="test error"
        )
        
        self.assertEqual(state.current_text, "test text")
        self.assertEqual(state.current_qr_image, mock_image)
        self.assertTrue(state.is_qr_generated)
        self.assertEqual(state.last_error, "test error")
    
    def test_reset_qr_state(self):
        """QR状態のリセット機能をテスト"""
        mock_image = Mock(spec=Image.Image)
        state = AppState(
            current_text="test",
            current_qr_image=mock_image,
            is_qr_generated=True,
            last_error="some error"
        )
        
        state.reset_qr_state()
        
        # current_textは変更されない
        self.assertEqual(state.current_text, "test")
        # QR関連の状態はリセットされる
        self.assertIsNone(state.current_qr_image)
        self.assertFalse(state.is_qr_generated)
        self.assertIsNone(state.last_error)
    
    def test_set_error(self):
        """エラー設定機能をテスト"""
        mock_image = Mock(spec=Image.Image)
        state = AppState(
            current_text="test",
            current_qr_image=mock_image,
            is_qr_generated=True
        )
        
        state.set_error("新しいエラー")
        
        # エラーが設定される
        self.assertEqual(state.last_error, "新しいエラー")
        # QR状態がリセットされる
        self.assertIsNone(state.current_qr_image)
        self.assertFalse(state.is_qr_generated)
        # current_textは保持される
        self.assertEqual(state.current_text, "test")
    
    def test_set_qr_generated(self):
        """QR生成成功状態の設定をテスト"""
        mock_image = Mock(spec=Image.Image)
        state = AppState(last_error="previous error")
        
        state.set_qr_generated(mock_image, "新しいテキスト")
        
        # QR生成状態が設定される
        self.assertEqual(state.current_qr_image, mock_image)
        self.assertEqual(state.current_text, "新しいテキスト")
        self.assertTrue(state.is_qr_generated)
        # エラーがクリアされる
        self.assertIsNone(state.last_error)
    
    def test_state_transitions(self):
        """状態遷移のテスト"""
        state = AppState()
        mock_image = Mock(spec=Image.Image)
        
        # 初期状態
        self.assertFalse(state.is_qr_generated)
        self.assertIsNone(state.last_error)
        
        # QR生成成功
        state.set_qr_generated(mock_image, "test")
        self.assertTrue(state.is_qr_generated)
        self.assertIsNone(state.last_error)
        
        # エラー発生
        state.set_error("エラーが発生しました")
        self.assertFalse(state.is_qr_generated)
        self.assertEqual(state.last_error, "エラーが発生しました")
        
        # 再度QR生成成功
        state.set_qr_generated(mock_image, "new test")
        self.assertTrue(state.is_qr_generated)
        self.assertIsNone(state.last_error)


if __name__ == '__main__':
    unittest.main()
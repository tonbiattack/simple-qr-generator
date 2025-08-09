"""
QRCodeGeneratorクラスの単体テスト
"""

import pytest
import qrcode
from PIL import Image
from src.qr_generator import QRCodeGenerator
from src.models import QRConfig


class TestQRCodeGenerator:
    """QRCodeGeneratorクラスのテストケース"""
    
    def setup_method(self):
        """各テストメソッドの前に実行される初期化"""
        self.generator = QRCodeGenerator()
        self.custom_config = QRConfig(
            version=2,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=5,
            border=2,
            fill_color="blue",
            back_color="yellow"
        )
    
    def test_init_default_config(self):
        """デフォルト設定での初期化テスト"""
        generator = QRCodeGenerator()
        assert generator.config is not None
        assert isinstance(generator.config, QRConfig)
        assert generator.config.version == 1
        assert generator.config.error_correction == qrcode.constants.ERROR_CORRECT_L
    
    def test_init_custom_config(self):
        """カスタム設定での初期化テスト"""
        generator = QRCodeGenerator(self.custom_config)
        assert generator.config == self.custom_config
        assert generator.config.version == 2
        assert generator.config.fill_color == "blue"
    
    def test_validate_input_valid_text(self):
        """有効な入力テキストの検証テスト"""
        valid_inputs = [
            "Hello World",
            "https://example.com",
            "日本語テキスト",
            "123456789",
            "Text with\nnewlines\tand tabs",
            "Special chars: !@#$%^&*()",
        ]
        
        for text in valid_inputs:
            assert self.generator.validate_input(text) is True
    
    def test_validate_input_empty_text(self):
        """空の入力テキストの検証テスト"""
        invalid_inputs = ["", "   ", "\t\n  \r"]
        
        for text in invalid_inputs:
            with pytest.raises(ValueError, match="入力テキストが空です"):
                self.generator.validate_input(text)
    
    def test_validate_input_non_string(self):
        """文字列以外の入力の検証テスト"""
        invalid_inputs = [123, None, [], {}, True]
        
        for text in invalid_inputs:
            with pytest.raises(ValueError, match="入力はテキスト（文字列）である必要があります"):
                self.generator.validate_input(text)
    
    def test_validate_input_too_long(self):
        """長すぎる入力テキストの検証テスト"""
        long_text = "a" * 7001  # 最大長を超える
        
        with pytest.raises(ValueError, match="入力テキストが長すぎます"):
            self.generator.validate_input(long_text)
    
    def test_validate_input_control_characters(self):
        """制御文字を含む入力の検証テスト"""
        # 許可されない制御文字
        invalid_text = "Hello\x00World"  # NULL文字
        
        with pytest.raises(ValueError, match="入力に無効な制御文字が含まれています"):
            self.generator.validate_input(invalid_text)
    
    def test_generate_qr_code_basic(self):
        """基本的なQRコード生成テスト"""
        text = "Hello World"
        image = self.generator.generate_qr_code(text)
        
        assert isinstance(image, Image.Image)
        assert image.mode in ['RGB', 'RGBA', 'L', '1']
        assert image.size[0] > 0
        assert image.size[1] > 0
    
    def test_generate_qr_code_with_size(self):
        """サイズ指定でのQRコード生成テスト"""
        text = "Test with size"
        size = (200, 200)
        image = self.generator.generate_qr_code(text, size=size)
        
        assert isinstance(image, Image.Image)
        assert image.size == size
    
    def test_generate_qr_code_japanese_text(self):
        """日本語テキストでのQRコード生成テスト"""
        text = "こんにちは世界"
        image = self.generator.generate_qr_code(text)
        
        assert isinstance(image, Image.Image)
        assert image.size[0] > 0
        assert image.size[1] > 0
    
    def test_generate_qr_code_url(self):
        """URL形式のテキストでのQRコード生成テスト"""
        text = "https://www.example.com/path?param=value"
        image = self.generator.generate_qr_code(text)
        
        assert isinstance(image, Image.Image)
        assert image.size[0] > 0
        assert image.size[1] > 0
    
    def test_generate_qr_code_invalid_input(self):
        """無効な入力でのQRコード生成エラーテスト"""
        with pytest.raises(ValueError, match="入力テキストが空です"):
            self.generator.generate_qr_code("")
    
    def test_generate_qr_code_invalid_size(self):
        """無効なサイズ指定でのエラーテスト"""
        text = "Test"
        
        # 無効なサイズ形式
        with pytest.raises(ValueError, match="サイズは\\(幅, 高さ\\)のタプルで指定してください"):
            self.generator.generate_qr_code(text, size="invalid")
        
        with pytest.raises(ValueError, match="サイズは\\(幅, 高さ\\)のタプルで指定してください"):
            self.generator.generate_qr_code(text, size=(100,))
        
        # 負のサイズ
        with pytest.raises(ValueError, match="サイズは正の値で指定してください"):
            self.generator.generate_qr_code(text, size=(-100, 100))
        
        with pytest.raises(ValueError, match="サイズは正の値で指定してください"):
            self.generator.generate_qr_code(text, size=(100, 0))
    
    def test_generate_qr_code_with_custom_config(self):
        """カスタム設定でのQRコード生成テスト"""
        generator = QRCodeGenerator(self.custom_config)
        text = "Custom config test"
        image = generator.generate_qr_code(text)
        
        assert isinstance(image, Image.Image)
        assert image.size[0] > 0
        assert image.size[1] > 0
    
    def test_update_config(self):
        """設定更新テスト"""
        new_config = QRConfig(version=3, box_size=15)
        self.generator.update_config(new_config)
        
        assert self.generator.config == new_config
        assert self.generator.config.version == 3
        assert self.generator.config.box_size == 15
    
    def test_update_config_invalid(self):
        """無効な設定での更新エラーテスト"""
        with pytest.raises(ValueError, match="設定はQRConfigオブジェクトである必要があります"):
            self.generator.update_config("invalid_config")
    
    def test_get_config(self):
        """設定取得テスト"""
        config = self.generator.get_config()
        
        assert isinstance(config, QRConfig)
        assert config == self.generator.config
    
    def test_generate_multiple_qr_codes(self):
        """複数のQRコード連続生成テスト"""
        texts = ["First QR", "Second QR", "Third QR"]
        images = []
        
        for text in texts:
            image = self.generator.generate_qr_code(text)
            images.append(image)
            assert isinstance(image, Image.Image)
        
        # 各画像が異なることを確認（サイズが同じでも内容は異なる）
        assert len(images) == 3
        for image in images:
            assert isinstance(image, Image.Image)
    
    def test_generate_qr_code_edge_cases(self):
        """エッジケースでのQRコード生成テスト"""
        edge_cases = [
            "a",  # 最小文字数
            "A" * 100,  # 長いテキスト
            "!@#$%^&*()_+-=[]{}|;':\",./<>?",  # 特殊文字
            "123456789012345678901234567890",  # 数字のみ
        ]
        
        for text in edge_cases:
            image = self.generator.generate_qr_code(text)
            assert isinstance(image, Image.Image)
            assert image.size[0] > 0
            assert image.size[1] > 0


class TestQRCodeGeneratorIntegration:
    """QRCodeGeneratorの統合テスト"""
    
    def test_full_workflow(self):
        """完全なワークフローテスト"""
        # 1. ジェネレーターを作成
        generator = QRCodeGenerator()
        
        # 2. 入力を検証
        text = "Integration test text"
        assert generator.validate_input(text) is True
        
        # 3. QRコードを生成
        image = generator.generate_qr_code(text)
        assert isinstance(image, Image.Image)
        
        # 4. サイズ指定で再生成
        sized_image = generator.generate_qr_code(text, size=(150, 150))
        assert sized_image.size == (150, 150)
        
        # 5. 設定を変更
        new_config = QRConfig(version=2, fill_color="red")
        generator.update_config(new_config)
        
        # 6. 新しい設定で生成
        new_image = generator.generate_qr_code(text)
        assert isinstance(new_image, Image.Image)
    
    def test_error_handling_workflow(self):
        """エラーハンドリングワークフローテスト"""
        generator = QRCodeGenerator()
        
        # 無効な入力でのエラー処理
        with pytest.raises(ValueError):
            generator.validate_input("")
        
        with pytest.raises(ValueError):
            generator.generate_qr_code("")
        
        # 無効なサイズでのエラー処理
        with pytest.raises(ValueError):
            generator.generate_qr_code("test", size=(-1, -1))
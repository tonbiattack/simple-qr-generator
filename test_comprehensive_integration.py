#!/usr/bin/env python3
"""
包括的統合テスト

このスクリプトは、タスク12の要件を満たす包括的な統合テストを提供します。
実際のユーザーシナリオに基づいたテストケースを含みます。
"""

import sys
import os
import time
import unittest
import threading
from unittest.mock import patch, Mock, MagicMock
from PIL import Image
import gc

# プロジェクトのsrcディレクトリをPythonパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.qr_generator_app import QRGeneratorApp
from src.models import QRConfig, AppState
from src.error_handler import ErrorSeverity


class ComprehensiveIntegrationTest(unittest.TestCase):
    """包括的統合テストクラス"""
    
    def setUp(self):
        """各テストの前に実行される設定"""
        self.app = None
        self.test_start_time = time.time()
    
    def tearDown(self):
        """各テストの後に実行されるクリーンアップ"""
        if self.app and hasattr(self.app, 'root') and self.app.root:
            try:
                self.app.root.quit()
                self.app.root.destroy()
            except:
                pass
        
        # ガベージコレクション
        gc.collect()
        
        test_duration = time.time() - self.test_start_time
        print(f"テスト実行時間: {test_duration:.3f}秒")
    
    def _create_mock_app(self):
        """モックアプリケーションを作成"""
        with patch('src.qr_generator_app.tk.Tk') as mock_tk, \
             patch('src.qr_generator_app.ttk.Frame') as mock_frame, \
             patch('src.qr_generator_app.ttk.Label') as mock_label, \
             patch('src.qr_generator_app.ttk.Entry') as mock_entry, \
             patch('src.qr_generator_app.ttk.Button') as mock_button, \
             patch('src.qr_generator_app.StatusFeedbackSystem') as mock_status, \
             patch('src.qr_generator_app.QRDisplayComponent') as mock_display:
            
            # モックの設定
            mock_root = Mock()
            mock_root.update = Mock()
            mock_root.minsize = Mock(return_value=(400, 500))
            mock_tk.return_value = mock_root
            
            mock_text_input = Mock()
            mock_text_input.get = Mock()
            mock_text_input.delete = Mock()
            mock_text_input.insert = Mock()
            mock_text_input.configure = Mock()
            mock_text_input.bind = Mock()
            mock_text_input.focus_set = Mock()
            mock_text_input.select_range = Mock()
            mock_entry.return_value = mock_text_input
            
            mock_status_system = Mock()
            mock_status_system.show_error = Mock()
            mock_status_system.show_warning = Mock()
            mock_status_system.show_success = Mock()
            mock_status_system.show_info = Mock()
            mock_status_system.show_loading = Mock()
            mock_status_system.clear_status = Mock()
            mock_status_system.get_current_status = Mock(return_value={'type': 'info'})
            mock_status.return_value = mock_status_system
            
            mock_qr_display = Mock()
            mock_qr_display.display_qr_code = Mock()
            mock_qr_display.clear = Mock()
            mock_qr_display.show_placeholder = Mock()
            mock_display.return_value = mock_qr_display
            
            mock_frame.return_value = Mock()
            mock_label.return_value = Mock()
            mock_button.return_value = Mock()
            
            # アプリケーションを作成
            app = QRGeneratorApp()
            app.root = mock_root
            app.text_input = mock_text_input
            app.status_system = mock_status_system
            app.qr_display = mock_qr_display
            
            return app
    
    def test_complete_user_journey_success(self):
        """完全なユーザージャーニー（成功パス）のテスト"""
        print("\n=== 完全なユーザージャーニーテスト（成功パス） ===")
        
        self.app = self._create_mock_app()
        
        # ユーザージャーニー: URLのQRコード生成とクリップボードコピー
        test_url = "https://www.example.com/product/12345"
        
        # 1. アプリケーション起動確認
        self.assertIsNotNone(self.app)
        self.assertIsNotNone(self.app.root)
        print("✅ アプリケーション起動成功")
        
        # 2. テキスト入力
        self.app.text_input.get.return_value = test_url
        self.app._is_placeholder_active = False
        
        # 入力変更イベント
        self.app._on_text_change(None)
        print("✅ テキスト入力完了")
        
        # 3. QRコード生成
        generation_start = time.time()
        self.app._handle_generate_qr()
        generation_time = time.time() - generation_start
        
        # 生成成功確認
        self.assertTrue(self.app.app_state.is_qr_generated)
        self.assertIsNotNone(self.app.app_state.current_qr_image)
        self.assertEqual(self.app.app_state.current_text, test_url)
        self.assertLess(generation_time, 1.0, "QR生成時間が1秒を超えました")
        print(f"✅ QRコード生成成功 ({generation_time:.3f}秒)")
        
        # 4. クリップボードコピー
        with patch.object(self.app.clipboard_service, 'is_clipboard_available', return_value=True):
            with patch.object(self.app.clipboard_service, 'copy_image_to_clipboard', return_value=True) as mock_copy:
                copy_start = time.time()
                self.app._handle_copy_to_clipboard()
                copy_time = time.time() - copy_start
                
                # コピー成功確認
                mock_copy.assert_called_once_with(self.app.app_state.current_qr_image)
                self.app.status_system.show_success.assert_called()
                print(f"✅ クリップボードコピー成功 ({copy_time:.3f}秒)")
        
        # 5. 新しいQRコード生成（連続使用シナリオ）
        new_text = "新しいテストメッセージ"
        self.app.text_input.get.return_value = new_text
        
        self.app._handle_generate_qr()
        
        # 新しいQRコードが生成されたことを確認
        self.assertTrue(self.app.app_state.is_qr_generated)
        self.assertEqual(self.app.app_state.current_text, new_text)
        print("✅ 連続QR生成成功")
        
        # 6. クリアとリセット
        self.app._clear_input_and_reset()
        
        # リセット確認
        self.assertFalse(self.app.app_state.is_qr_generated)
        self.assertIsNone(self.app.app_state.current_qr_image)
        self.app.qr_display.clear.assert_called()
        print("✅ クリアとリセット成功")
    
    def test_error_recovery_workflow(self):
        """エラー回復ワークフローのテスト"""
        print("\n=== エラー回復ワークフローテスト ===")
        
        self.app = self._create_mock_app()
        
        # 1. 空入力エラーからの回復
        self.app.text_input.get.return_value = ""
        self.app._is_placeholder_active = True
        
        self.app._handle_generate_qr()
        
        # エラー状態確認
        self.assertFalse(self.app.app_state.is_qr_generated)
        self.app.status_system.show_error.assert_called()
        print("✅ 空入力エラー検出")
        
        # 回復: 有効なテキスト入力
        self.app.text_input.get.return_value = "回復テスト"
        self.app._is_placeholder_active = False
        
        self.app._handle_generate_qr()
        
        # 回復確認
        self.assertTrue(self.app.app_state.is_qr_generated)
        print("✅ 空入力エラーからの回復成功")
        
        # 2. QR生成エラーからの回復
        with patch.object(self.app.qr_generator, 'generate_qr_code', side_effect=Exception("生成エラー")):
            self.app._handle_generate_qr()
            
            # エラー状態確認
            self.app.status_system.show_error.assert_called()
            print("✅ QR生成エラー検出")
        
        # 回復: 正常な生成
        self.app._handle_generate_qr()
        
        # 回復確認
        self.assertTrue(self.app.app_state.is_qr_generated)
        print("✅ QR生成エラーからの回復成功")
        
        # 3. クリップボードエラーからの回復
        with patch.object(self.app.clipboard_service, 'is_clipboard_available', return_value=True):
            with patch.object(self.app.clipboard_service, 'copy_image_to_clipboard', side_effect=Exception("クリップボードエラー")):
                self.app._handle_copy_to_clipboard()
                
                # エラー状態確認
                self.app.status_system.show_error.assert_called()
                print("✅ クリップボードエラー検出")
        
        # 回復: 正常なコピー
        with patch.object(self.app.clipboard_service, 'is_clipboard_available', return_value=True):
            with patch.object(self.app.clipboard_service, 'copy_image_to_clipboard', return_value=True):
                self.app._handle_copy_to_clipboard()
                
                # 回復確認
                self.app.status_system.show_success.assert_called()
                print("✅ クリップボードエラーからの回復成功")
    
    def test_performance_under_load(self):
        """負荷下でのパフォーマンステスト"""
        print("\n=== 負荷下パフォーマンステスト ===")
        
        self.app = self._create_mock_app()
        
        # 様々な長さとタイプのテキストでテスト
        test_cases = [
            ("短いテキスト", "短い"),
            ("中程度のテキスト", "これは中程度の長さのテキストです。QRコード生成のテストに使用します。"),
            ("長いテキスト", "これは非常に長いテキストです。" * 20),
            ("URL", "https://www.example.com/very/long/path/to/resource?param1=value1&param2=value2"),
            ("日本語", "これは日本語のテキストです。漢字、ひらがな、カタカナが含まれています。"),
            ("英数字", "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"),
            ("特殊文字", "!@#$%^&*()_+-=[]{}|;':\",./<>?"),
            ("混合", "Mixed 日本語 and English with 123 numbers and !@# symbols"),
        ]
        
        generation_times = []
        
        for test_name, test_text in test_cases:
            self.app.text_input.get.return_value = test_text
            self.app._is_placeholder_active = False
            
            # 生成時間測定
            start_time = time.time()
            self.app._handle_generate_qr()
            end_time = time.time()
            
            generation_time = end_time - start_time
            generation_times.append(generation_time)
            
            # 生成成功確認
            self.assertTrue(self.app.app_state.is_qr_generated, f"{test_name}の生成に失敗")
            self.assertEqual(self.app.app_state.current_text, test_text)
            
            # パフォーマンス確認（1秒以内）
            self.assertLess(generation_time, 1.0, f"{test_name}の生成時間が1秒を超えました: {generation_time:.3f}秒")
            
            print(f"✅ {test_name}: {generation_time:.3f}秒")
        
        # 統計情報
        avg_time = sum(generation_times) / len(generation_times)
        max_time = max(generation_times)
        min_time = min(generation_times)
        
        print(f"\n統計情報:")
        print(f"- 平均生成時間: {avg_time:.3f}秒")
        print(f"- 最大生成時間: {max_time:.3f}秒")
        print(f"- 最小生成時間: {min_time:.3f}秒")
        print(f"- テストケース数: {len(test_cases)}")
        
        # パフォーマンス要件確認
        self.assertLess(avg_time, 0.5, f"平均生成時間が0.5秒を超えました: {avg_time:.3f}秒")
        self.assertLess(max_time, 1.0, f"最大生成時間が1秒を超えました: {max_time:.3f}秒")
    
    def test_memory_usage_stability(self):
        """メモリ使用量安定性テスト"""
        print("\n=== メモリ使用量安定性テスト ===")
        
        self.app = self._create_mock_app()
        
        # 初期メモリ使用量（概算）
        initial_objects = len(gc.get_objects())
        
        # 大量のQRコード生成とクリア
        test_iterations = 50
        
        for i in range(test_iterations):
            # QRコード生成
            test_text = f"テストメッセージ {i+1}"
            self.app.text_input.get.return_value = test_text
            self.app._is_placeholder_active = False
            
            self.app._handle_generate_qr()
            
            # 生成成功確認
            self.assertTrue(self.app.app_state.is_qr_generated)
            
            # クリア
            self.app._clear_input_and_reset()
            
            # 定期的なガベージコレクション
            if (i + 1) % 10 == 0:
                gc.collect()
                current_objects = len(gc.get_objects())
                print(f"反復 {i+1}: オブジェクト数 {current_objects}")
        
        # 最終ガベージコレクション
        gc.collect()
        final_objects = len(gc.get_objects())
        
        # メモリリーク確認（オブジェクト数の大幅な増加がないこと）
        object_increase = final_objects - initial_objects
        max_allowed_increase = test_iterations * 2  # 許容される増加量
        
        print(f"初期オブジェクト数: {initial_objects}")
        print(f"最終オブジェクト数: {final_objects}")
        print(f"オブジェクト増加数: {object_increase}")
        print(f"許容増加数: {max_allowed_increase}")
        
        self.assertLess(object_increase, max_allowed_increase, 
                       f"メモリリークの可能性: オブジェクト数が{object_increase}増加しました")
        
        print("✅ メモリ使用量安定性テスト完了")
    
    def test_concurrent_operations(self):
        """並行操作テスト"""
        print("\n=== 並行操作テスト ===")
        
        self.app = self._create_mock_app()
        
        # 複数の操作を短時間で実行
        operations_completed = []
        
        def generate_qr(text):
            """QR生成操作"""
            try:
                self.app.text_input.get.return_value = text
                self.app._is_placeholder_active = False
                self.app._handle_generate_qr()
                operations_completed.append(f"生成: {text}")
            except Exception as e:
                operations_completed.append(f"エラー: {str(e)}")
        
        def copy_to_clipboard():
            """クリップボードコピー操作"""
            try:
                with patch.object(self.app.clipboard_service, 'is_clipboard_available', return_value=True):
                    with patch.object(self.app.clipboard_service, 'copy_image_to_clipboard', return_value=True):
                        self.app._handle_copy_to_clipboard()
                        operations_completed.append("コピー完了")
            except Exception as e:
                operations_completed.append(f"コピーエラー: {str(e)}")
        
        def clear_and_reset():
            """クリアとリセット操作"""
            try:
                self.app._clear_input_and_reset()
                operations_completed.append("クリア完了")
            except Exception as e:
                operations_completed.append(f"クリアエラー: {str(e)}")
        
        # 操作シーケンス
        operations = [
            lambda: generate_qr("テスト1"),
            copy_to_clipboard,
            lambda: generate_qr("テスト2"),
            copy_to_clipboard,
            clear_and_reset,
            lambda: generate_qr("テスト3"),
            copy_to_clipboard,
        ]
        
        # 操作を順次実行（実際のGUIでは同期的に実行される）
        start_time = time.time()
        
        for operation in operations:
            operation()
            time.sleep(0.01)  # 短い間隔
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # 結果確認
        print(f"実行された操作: {len(operations_completed)}")
        for op in operations_completed:
            print(f"  - {op}")
        
        print(f"総実行時間: {total_time:.3f}秒")
        
        # 全操作が完了したことを確認
        self.assertEqual(len(operations_completed), len(operations))
        
        # エラーがないことを確認
        error_operations = [op for op in operations_completed if "エラー" in op]
        self.assertEqual(len(error_operations), 0, f"エラーが発生した操作: {error_operations}")
        
        print("✅ 並行操作テスト完了")
    
    def test_edge_cases_handling(self):
        """エッジケース処理テスト"""
        print("\n=== エッジケース処理テスト ===")
        
        self.app = self._create_mock_app()
        
        edge_cases = [
            ("空文字列", ""),
            ("スペースのみ", "   "),
            ("改行文字", "テスト\nメッセージ"),
            ("タブ文字", "テスト\tメッセージ"),
            ("非常に長いテキスト", "A" * 1000),
            ("Unicode文字", "🎉🚀💻🌟"),
            ("制御文字", "テスト\x00メッセージ"),
            ("NULL文字", "テスト\0メッセージ"),
        ]
        
        for case_name, test_text in edge_cases:
            print(f"テスト中: {case_name}")
            
            self.app.text_input.get.return_value = test_text
            self.app._is_placeholder_active = False if test_text.strip() else True
            
            try:
                self.app._handle_generate_qr()
                
                if test_text.strip():  # 空でない場合
                    # 生成成功または適切なエラー処理を確認
                    if self.app.app_state.is_qr_generated:
                        print(f"  ✅ {case_name}: 生成成功")
                    else:
                        print(f"  ⚠️ {case_name}: 生成失敗（適切な処理）")
                else:  # 空の場合
                    # エラーメッセージが表示されることを確認
                    self.assertFalse(self.app.app_state.is_qr_generated)
                    print(f"  ✅ {case_name}: 適切にエラー処理")
                
            except Exception as e:
                # 予期しないエラーは失敗
                self.fail(f"{case_name}で予期しないエラー: {str(e)}")
        
        print("✅ エッジケース処理テスト完了")


def run_comprehensive_tests():
    """包括的テストの実行"""
    print("=" * 80)
    print("包括的統合テスト開始")
    print("=" * 80)
    
    # テストスイートを作成
    test_suite = unittest.TestSuite()
    test_suite.addTest(unittest.makeSuite(ComprehensiveIntegrationTest))
    
    # テストランナーを作成して実行
    runner = unittest.TextTestRunner(verbosity=2)
    start_time = time.time()
    result = runner.run(test_suite)
    end_time = time.time()
    
    # 結果サマリー
    total_time = end_time - start_time
    print(f"\n{'='*80}")
    print("包括的統合テスト結果サマリー")
    print(f"{'='*80}")
    print(f"実行テスト数: {result.testsRun}")
    print(f"失敗: {len(result.failures)}")
    print(f"エラー: {len(result.errors)}")
    print(f"総実行時間: {total_time:.3f}秒")
    
    if result.testsRun > 0:
        success_rate = ((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun) * 100
        print(f"成功率: {success_rate:.1f}%")
    
    if result.failures:
        print(f"\n失敗したテスト:")
        for test, traceback in result.failures:
            print(f"  - {test}")
    
    if result.errors:
        print(f"\nエラーが発生したテスト:")
        for test, traceback in result.errors:
            print(f"  - {test}")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_comprehensive_tests()
    
    if success:
        print("\n🎉 すべての包括的統合テストが成功しました！")
        print("タスク12の統合テスト要件が満たされています。")
        sys.exit(0)
    else:
        print("\n❌ 一部の包括的統合テストが失敗しました。")
        sys.exit(1)
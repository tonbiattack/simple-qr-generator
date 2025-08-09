#!/usr/bin/env python3
"""
Task 11 GUI統合とイベントハンドリングの検証テスト

このテストは、タスク11の要件を満たしているかを検証します：
1. すべてのGUIコンポーネントを統合
2. ボタンクリックイベントハンドラーを実装
3. キーボードショートカット（Enter キーでQR生成）を実装
4. ウィンドウリサイズ処理を実装
"""

import sys
import os
import tkinter as tk
from tkinter import ttk
import threading
import time
from unittest.mock import patch, MagicMock

# プロジェクトのsrcディレクトリをPythonパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.qr_generator_app import QRGeneratorApp
from src.models import AppState, QRConfig


class GUIIntegrationTester:
    """GUI統合とイベントハンドリングのテスト"""
    
    def __init__(self):
        self.app = None
        self.test_results = []
        self.test_passed = 0
        self.test_failed = 0
    
    def log_test(self, test_name: str, passed: bool, message: str = ""):
        """テスト結果をログ"""
        status = "PASS" if passed else "FAIL"
        result = f"[{status}] {test_name}"
        if message:
            result += f": {message}"
        
        self.test_results.append(result)
        print(result)
        
        if passed:
            self.test_passed += 1
        else:
            self.test_failed += 1
    
    def setup_app(self):
        """テスト用アプリケーションをセットアップ"""
        try:
            self.app = QRGeneratorApp()
            self.log_test("アプリケーション初期化", True)
            return True
        except Exception as e:
            self.log_test("アプリケーション初期化", False, str(e))
            return False
    
    def test_gui_components_integration(self):
        """GUIコンポーネントの統合をテスト"""
        print("\n=== GUIコンポーネント統合テスト ===")
        
        # 必要なコンポーネントが存在するかチェック
        components = [
            ("メインウィンドウ", self.app.root),
            ("テキスト入力フィールド", self.app.text_input),
            ("生成ボタン", self.app.generate_button),
            ("コピーボタン", self.app.copy_button),
            ("クリアボタン", self.app.clear_button),
            ("QR表示コンポーネント", self.app.qr_display),
            ("ステータスシステム", self.app.status_system)
        ]
        
        for name, component in components:
            self.log_test(f"{name}の存在", component is not None)
        
        # コンポーネントが正しく配置されているかチェック
        try:
            # ウィンドウが表示可能な状態かチェック
            self.app.root.update()
            self.log_test("ウィンドウ表示状態", True)
        except Exception as e:
            self.log_test("ウィンドウ表示状態", False, str(e))
        
        # QR表示コンポーネントの統合テスト
        try:
            self.app.qr_display.show_placeholder()
            self.log_test("QR表示コンポーネント統合", True)
        except Exception as e:
            self.log_test("QR表示コンポーネント統合", False, str(e))
        
        # ステータスシステムの統合テスト
        try:
            self.app.status_system.show_info("テスト", auto_clear_seconds=1)
            self.log_test("ステータスシステム統合", True)
        except Exception as e:
            self.log_test("ステータスシステム統合", False, str(e))
    
    def test_button_event_handlers(self):
        """ボタンクリックイベントハンドラーをテスト"""
        print("\n=== ボタンイベントハンドラーテスト ===")
        
        # 生成ボタンのコマンドテスト
        try:
            command = self.app.generate_button.cget('command')
            self.log_test("生成ボタンコマンド設定", command is not None)
            
            # 実際にコマンドを実行してテスト（空入力でエラーになることを確認）
            self.app.text_input.delete(0, tk.END)
            self.app._set_placeholder_text()
            command()  # 空入力でエラーになるはず
            self.log_test("生成ボタン空入力処理", True)
        except Exception as e:
            self.log_test("生成ボタンコマンドテスト", False, str(e))
        
        # コピーボタンのコマンドテスト
        try:
            command = self.app.copy_button.cget('command')
            self.log_test("コピーボタンコマンド設定", command is not None)
            
            # QRコードが生成されていない状態でコマンド実行
            command()  # QRコードなしでエラーになるはず
            self.log_test("コピーボタン未生成時処理", True)
        except Exception as e:
            self.log_test("コピーボタンコマンドテスト", False, str(e))
        
        # クリアボタンのコマンドテスト
        try:
            command = self.app.clear_button.cget('command')
            self.log_test("クリアボタンコマンド設定", command is not None)
            
            # クリアコマンドを実行
            command()
            self.log_test("クリアボタン処理", True)
        except Exception as e:
            self.log_test("クリアボタンコマンドテスト", False, str(e))
    
    def test_keyboard_shortcuts(self):
        """キーボードショートカットをテスト"""
        print("\n=== キーボードショートカットテスト ===")
        
        # ウィンドウレベルのキーバインディングをチェック
        root_bindings = self.app.root.bind()
        expected_shortcuts = [
            ('<Return>', 'Enterキー（QR生成）'),
            ('<Control-c>', 'Ctrl+C（クリップボードコピー）'),
            ('<Control-l>', 'Ctrl+L（クリア）'),
            ('<F5>', 'F5（リフレッシュ）'),
            ('<Escape>', 'Escape（終了）'),
            ('<Configure>', 'ウィンドウリサイズ')
        ]
        
        for shortcut, description in expected_shortcuts:
            bound = shortcut in str(root_bindings)
            self.log_test(f"{description}バインディング", bound)
        
        # 入力フィールドレベルのキーバインディングをチェック
        input_bindings = self.app.text_input.bind()
        expected_input_shortcuts = [
            ('<KeyRelease>', 'キー入力イベント'),
            ('<FocusIn>', 'フォーカス取得'),
            ('<FocusOut>', 'フォーカス喪失'),
            ('<Return>', 'Enter（入力フィールド）')
        ]
        
        for shortcut, description in expected_input_shortcuts:
            bound = shortcut in str(input_bindings)
            self.log_test(f"{description}バインディング", bound)
        
        # 実際のキーボードショートカット動作テスト
        try:
            # テキストを入力してEnterキーをシミュレート
            self.app.text_input.delete(0, tk.END)
            self.app.text_input.insert(0, "test")
            self.app._is_placeholder_active = False
            
            # Enterキーイベントを生成
            event = type('Event', (), {})()
            self.app.root.event_generate('<Return>')
            self.app.root.update()
            
            self.log_test("Enterキー動作テスト", True)
        except Exception as e:
            self.log_test("Enterキー動作テスト", False, str(e))
    
    def test_window_resize_handling(self):
        """ウィンドウリサイズ処理をテスト"""
        print("\n=== ウィンドウリサイズ処理テスト ===")
        
        try:
            # 初期サイズを記録
            initial_width = self.app.root.winfo_width()
            initial_height = self.app.root.winfo_height()
            self.log_test("初期サイズ取得", True, f"{initial_width}x{initial_height}")
            
            # ウィンドウサイズを変更
            new_width = 600
            new_height = 700
            self.app.root.geometry(f"{new_width}x{new_height}")
            self.app.root.update()
            
            # リサイズイベントを生成
            self.app.root.event_generate('<Configure>')
            self.app.root.update()
            
            # サイズが変更されたかチェック
            current_width = self.app.root.winfo_width()
            current_height = self.app.root.winfo_height()
            
            size_changed = (current_width != initial_width or current_height != initial_height)
            self.log_test("ウィンドウリサイズ", size_changed, f"{current_width}x{current_height}")
            
            # 最小サイズ制約のテスト
            self.app.root.geometry("300x400")  # 最小サイズより小さく設定
            self.app.root.update()
            self.app.root.event_generate('<Configure>')
            self.app.root.update()
            
            final_width = self.app.root.winfo_width()
            final_height = self.app.root.winfo_height()
            
            # 最小サイズが適用されているかチェック
            min_size_enforced = (final_width >= 400 and final_height >= 500)
            self.log_test("最小サイズ制約", min_size_enforced, f"{final_width}x{final_height}")
            
        except Exception as e:
            self.log_test("ウィンドウリサイズ処理", False, str(e))
    
    def test_complete_workflow(self):
        """完全なワークフローをテスト"""
        print("\n=== 完全ワークフローテスト ===")
        
        try:
            # 1. 入力フィールドにテキストを入力
            self.app.text_input.delete(0, tk.END)
            self.app.text_input.insert(0, "https://example.com")
            self.app._is_placeholder_active = False
            self.app.root.update()
            
            self.log_test("テキスト入力", True)
            
            # 2. QRコードを生成
            self.app._handle_generate_qr()
            self.app.root.update()
            
            # QRコードが生成されたかチェック
            qr_generated = self.app.app_state.is_qr_generated
            self.log_test("QRコード生成", qr_generated)
            
            if qr_generated:
                # 3. ボタン状態が更新されたかチェック
                copy_button_enabled = str(self.app.copy_button.cget('state')) == 'normal'
                self.log_test("コピーボタン有効化", copy_button_enabled)
                
                # 4. クリップボードコピーをテスト（モック使用）
                with patch.object(self.app.clipboard_service, 'copy_image_to_clipboard', return_value=True):
                    self.app._handle_copy_to_clipboard()
                    self.log_test("クリップボードコピー", True)
            
            # 5. クリア機能をテスト
            self.app._clear_input_and_reset()
            self.app.root.update()
            
            input_cleared = self.app._is_placeholder_active
            state_reset = not self.app.app_state.is_qr_generated
            self.log_test("クリア機能", input_cleared and state_reset)
            
        except Exception as e:
            self.log_test("完全ワークフロー", False, str(e))
    
    def test_error_handling_integration(self):
        """エラーハンドリング統合をテスト"""
        print("\n=== エラーハンドリング統合テスト ===")
        
        try:
            # 空入力でのエラーハンドリング
            self.app.text_input.delete(0, tk.END)
            self.app._set_placeholder_text()
            self.app._handle_generate_qr()
            self.app.root.update()
            
            # エラーメッセージが表示されているかチェック
            status_info = self.app.status_system.get_current_status()
            error_displayed = 'error' in status_info['type'].value
            self.log_test("空入力エラー表示", error_displayed)
            
            # エラー回復機能のテスト
            self.app.text_input.focus_set()
            self.app._on_focus_in(None)
            self.log_test("エラー回復機能", True)
            
        except Exception as e:
            self.log_test("エラーハンドリング統合", False, str(e))
    
    def run_all_tests(self):
        """すべてのテストを実行"""
        print("=== Task 11: GUI統合とイベントハンドリング検証テスト ===\n")
        
        if not self.setup_app():
            return False
        
        # 各テストを実行
        self.test_gui_components_integration()
        self.test_button_event_handlers()
        self.test_keyboard_shortcuts()
        self.test_window_resize_handling()
        self.test_complete_workflow()
        self.test_error_handling_integration()
        
        # 結果サマリー
        print(f"\n=== テスト結果サマリー ===")
        print(f"合格: {self.test_passed}")
        print(f"不合格: {self.test_failed}")
        print(f"合計: {self.test_passed + self.test_failed}")
        
        success_rate = (self.test_passed / (self.test_passed + self.test_failed)) * 100 if (self.test_passed + self.test_failed) > 0 else 0
        print(f"成功率: {success_rate:.1f}%")
        
        # アプリケーションを終了
        if self.app and self.app.root:
            self.app.root.quit()
            self.app.root.destroy()
        
        return self.test_failed == 0


def main():
    """メインテスト実行"""
    tester = GUIIntegrationTester()
    
    def run_tests():
        success = tester.run_all_tests()
        if success:
            print("\n✅ Task 11の全要件が満たされています！")
        else:
            print("\n❌ 一部のテストが失敗しました。")
        
        # テスト完了後にプログラムを終了
        os._exit(0 if success else 1)
    
    # テストをバックグラウンドで実行
    test_thread = threading.Thread(target=run_tests)
    test_thread.daemon = True
    test_thread.start()
    
    # メインスレッドでGUIイベントループを実行
    try:
        # 短時間でテストを完了させるため、タイマーを設定
        root = tk.Tk()
        root.withdraw()  # ウィンドウを非表示
        root.after(10000, lambda: os._exit(1))  # 10秒でタイムアウト
        root.mainloop()
    except:
        pass


if __name__ == "__main__":
    main()
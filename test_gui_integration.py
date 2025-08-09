#!/usr/bin/env python3
"""
GUI統合テスト

このスクリプトは、タスク11で実装されたGUI統合とイベントハンドリング機能をテストします。
"""

import sys
import os
import tkinter as tk
from unittest.mock import Mock, patch

# プロジェクトのsrcディレクトリをPythonパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_gui_integration():
    """GUI統合機能のテスト"""
    print("=== GUI統合テスト開始 ===")
    
    try:
        from qr_generator_app import QRGeneratorApp
        
        # アプリケーションインスタンスを作成
        app = QRGeneratorApp()
        
        # 1. すべてのGUIコンポーネントが統合されているかテスト
        print("1. GUIコンポーネント統合テスト...")
        
        required_components = [
            'text_input', 'generate_button', 'copy_button', 'clear_button',
            'qr_display', 'status_system'
        ]
        
        for component_name in required_components:
            component = getattr(app, component_name, None)
            if component is None:
                print(f"   ❌ {component_name} が初期化されていません")
                return False
            else:
                print(f"   ✅ {component_name} が正常に初期化されました")
        
        # 2. ボタンクリックイベントハンドラーのテスト
        print("\n2. ボタンイベントハンドラーテスト...")
        
        # 生成ボタンのコマンドテスト
        generate_command = app.generate_button.cget('command')
        if generate_command:
            print("   ✅ 生成ボタンのイベントハンドラーが設定されています")
        else:
            print("   ❌ 生成ボタンのイベントハンドラーが設定されていません")
            return False
        
        # コピーボタンのコマンドテスト
        copy_command = app.copy_button.cget('command')
        if copy_command:
            print("   ✅ コピーボタンのイベントハンドラーが設定されています")
        else:
            print("   ❌ コピーボタンのイベントハンドラーが設定されていません")
            return False
        
        # クリアボタンのコマンドテスト
        clear_command = app.clear_button.cget('command')
        if clear_command:
            print("   ✅ クリアボタンのイベントハンドラーが設定されています")
        else:
            print("   ❌ クリアボタンのイベントハンドラーが設定されていません")
            return False
        
        # 3. キーボードショートカットのテスト
        print("\n3. キーボードショートカットテスト...")
        
        # ウィンドウレベルのキーバインディングをチェック
        root_bindings = app.root.bind()
        expected_shortcuts = ['<Return>', '<Control-c>', '<Control-l>', '<F5>', '<Escape>', '<Configure>']
        
        for shortcut in expected_shortcuts:
            if shortcut in str(root_bindings):
                print(f"   ✅ {shortcut} キーボードショートカットが設定されています")
            else:
                print(f"   ❌ {shortcut} キーボードショートカットが設定されていません")
                return False
        
        # 入力フィールドのキーバインディングをチェック
        input_bindings = app.text_input.bind()
        expected_input_bindings = ['<KeyRelease>', '<FocusIn>', '<FocusOut>', '<Return>']
        
        for binding in expected_input_bindings:
            if binding in str(input_bindings):
                print(f"   ✅ 入力フィールドの{binding}イベントが設定されています")
            else:
                print(f"   ❌ 入力フィールドの{binding}イベントが設定されていません")
                return False
        
        # 4. ウィンドウリサイズ処理のテスト
        print("\n4. ウィンドウリサイズ処理テスト...")
        
        # リサイズイベントハンドラーが設定されているかチェック
        if '<Configure>' in str(root_bindings):
            print("   ✅ ウィンドウリサイズイベントハンドラーが設定されています")
        else:
            print("   ❌ ウィンドウリサイズイベントハンドラーが設定されていません")
            return False
        
        # 最小サイズが設定されているかチェック
        min_width = app.root.minsize()[0]
        min_height = app.root.minsize()[1]
        if min_width >= 400 and min_height >= 500:
            print(f"   ✅ 最小ウィンドウサイズが設定されています ({min_width}x{min_height})")
        else:
            print(f"   ❌ 最小ウィンドウサイズが正しく設定されていません ({min_width}x{min_height})")
            return False
        
        # 5. ウィンドウクローズ処理のテスト
        print("\n5. ウィンドウクローズ処理テスト...")
        
        # WM_DELETE_WINDOWプロトコルが設定されているかチェック
        try:
            close_handler = app.root.protocol("WM_DELETE_WINDOW")
            if close_handler:
                print("   ✅ ウィンドウクローズハンドラーが設定されています")
            else:
                print("   ❌ ウィンドウクローズハンドラーが設定されていません")
                return False
        except Exception as e:
            print(f"   ❌ ウィンドウクローズハンドラーのチェックでエラー: {e}")
            return False
        
        # 6. ボタン状態管理のテスト
        print("\n6. ボタン状態管理テスト...")
        
        # 初期状態でのボタン状態をチェック
        generate_state = app.generate_button.cget('state')
        copy_state = app.copy_button.cget('state')
        clear_state = app.clear_button.cget('state')
        
        print(f"   生成ボタン状態: {generate_state}")
        print(f"   コピーボタン状態: {copy_state}")
        print(f"   クリアボタン状態: {clear_state}")
        
        # クリアボタンは常に有効であるべき
        if clear_state == 'normal':
            print("   ✅ クリアボタンが正常に有効化されています")
        else:
            print("   ❌ クリアボタンが無効化されています")
            return False
        
        # コピーボタンは初期状態では無効であるべき
        if copy_state == 'disabled':
            print("   ✅ コピーボタンが初期状態で正しく無効化されています")
        else:
            print("   ❌ コピーボタンの初期状態が正しくありません")
            return False
        
        print("\n=== すべてのGUI統合テストが成功しました ===")
        
        # アプリケーションを終了
        app._cleanup_resources()
        app.root.destroy()
        
        return True
        
    except Exception as e:
        print(f"❌ テスト中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_event_handling():
    """イベントハンドリング機能のテスト"""
    print("\n=== イベントハンドリングテスト開始 ===")
    
    try:
        from qr_generator_app import QRGeneratorApp
        
        # アプリケーションインスタンスを作成
        app = QRGeneratorApp()
        
        # テスト用のテキストを入力
        test_text = "テストQRコード"
        app.text_input.delete(0, tk.END)
        app.text_input.insert(0, test_text)
        app._is_placeholder_active = False
        
        # ボタン状態更新のテスト
        print("1. ボタン状態更新テスト...")
        app._update_button_states()
        
        generate_state = app.generate_button.cget('state')
        if generate_state == 'normal':
            print("   ✅ テキスト入力後に生成ボタンが有効化されました")
        else:
            print("   ❌ テキスト入力後に生成ボタンが有効化されませんでした")
            return False
        
        # QRコード生成のテスト
        print("\n2. QRコード生成イベントテスト...")
        success = app._handle_generate_qr()
        
        if app.app_state.is_qr_generated:
            print("   ✅ QRコード生成イベントが正常に処理されました")
        else:
            print("   ❌ QRコード生成イベントの処理に失敗しました")
            return False
        
        # ボタン状態の再確認
        app._update_button_states()
        copy_state = app.copy_button.cget('state')
        if copy_state == 'normal':
            print("   ✅ QRコード生成後にコピーボタンが有効化されました")
        else:
            print("   ❌ QRコード生成後にコピーボタンが有効化されませんでした")
            return False
        
        # クリア機能のテスト
        print("\n3. クリア機能テスト...")
        app._clear_input_and_reset()
        
        input_text = app._get_input_text()
        if not input_text:
            print("   ✅ クリア機能が正常に動作しました")
        else:
            print("   ❌ クリア機能が正常に動作しませんでした")
            return False
        
        print("\n=== すべてのイベントハンドリングテストが成功しました ===")
        
        # アプリケーションを終了
        app._cleanup_resources()
        app.root.destroy()
        
        return True
        
    except Exception as e:
        print(f"❌ イベントハンドリングテスト中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("GUI統合とイベントハンドリングのテストを開始します...\n")
    
    # GUI統合テスト
    gui_test_result = test_gui_integration()
    
    # イベントハンドリングテスト
    event_test_result = test_event_handling()
    
    # 結果の表示
    print("\n" + "="*50)
    print("テスト結果:")
    print(f"GUI統合テスト: {'✅ 成功' if gui_test_result else '❌ 失敗'}")
    print(f"イベントハンドリングテスト: {'✅ 成功' if event_test_result else '❌ 失敗'}")
    
    if gui_test_result and event_test_result:
        print("\n🎉 すべてのテストが成功しました！")
        print("タスク11「GUI統合とイベントハンドリングの実装」が完了しました。")
        sys.exit(0)
    else:
        print("\n❌ 一部のテストが失敗しました。")
        sys.exit(1)
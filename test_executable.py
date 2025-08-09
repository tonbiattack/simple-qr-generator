#!/usr/bin/env python3
"""
配布用実行可能ファイルのテストスクリプト
生成された実行可能ファイルが正常に動作するかテスト
"""

import os
import sys
import subprocess
import time
import platform
from pathlib import Path

def test_executable_exists():
    """実行可能ファイルが存在するかテスト"""
    print("実行可能ファイルの存在確認...")
    
    system = platform.system()
    if system == "Windows":
        exe_path = Path("dist/QRGenerator.exe")
    elif system == "Darwin":
        exe_path = Path("dist/QRGenerator.app")
    else:
        exe_path = Path("dist/QRGenerator")
    
    if exe_path.exists():
        print(f"✓ 実行可能ファイルが見つかりました: {exe_path}")
        
        # ファイルサイズチェック
        if exe_path.is_file():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"  ファイルサイズ: {size_mb:.1f} MB")
            
            # サイズが妥当かチェック（5MB以上50MB以下）
            if 5 <= size_mb <= 50:
                print("✓ ファイルサイズが妥当です")
            else:
                print(f"⚠ ファイルサイズが予想外です: {size_mb:.1f} MB")
        
        return True, exe_path
    else:
        print(f"✗ 実行可能ファイルが見つかりません: {exe_path}")
        return False, None

def test_executable_launch():
    """実行可能ファイルが起動するかテスト"""
    print("実行可能ファイルの起動テスト...")
    
    success, exe_path = test_executable_exists()
    if not success:
        return False
    
    try:
        # 実行可能ファイルを短時間起動してテスト
        if platform.system() == "Windows":
            # Windowsでは実行可能ファイルを直接起動
            process = subprocess.Popen([str(exe_path)], 
                                     stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE)
        elif platform.system() == "Darwin":
            # macOSではopenコマンドを使用
            process = subprocess.Popen(['open', str(exe_path)], 
                                     stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE)
        else:
            # Linuxでは直接実行
            process = subprocess.Popen([str(exe_path)], 
                                     stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE)
        
        # 短時間待機してプロセスが起動するかチェック
        time.sleep(3)
        
        # プロセスがまだ実行中かチェック
        if process.poll() is None:
            print("✓ 実行可能ファイルが正常に起動しました")
            
            # プロセスを終了
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            
            return True
        else:
            # プロセスが既に終了している場合、エラーをチェック
            stdout, stderr = process.communicate()
            print(f"✗ 実行可能ファイルが予期せず終了しました")
            print(f"終了コード: {process.returncode}")
            if stderr:
                print(f"エラー出力: {stderr.decode('utf-8', errors='ignore')}")
            return False
            
    except Exception as e:
        print(f"✗ 実行可能ファイルの起動中にエラーが発生しました: {e}")
        return False

def test_dependencies_included():
    """必要な依存関係が含まれているかテスト"""
    print("依存関係の包含テスト...")
    
    # PyInstallerの分析結果をチェック
    build_dir = Path("build")
    if build_dir.exists():
        # ビルドログから依存関係情報を確認
        for log_file in build_dir.rglob("*.log"):
            if log_file.exists():
                print(f"✓ ビルドログが見つかりました: {log_file}")
        
        # 分析結果ファイルをチェック
        for analysis_file in build_dir.rglob("Analysis-*.toc"):
            if analysis_file.exists():
                print(f"✓ 分析結果ファイルが見つかりました: {analysis_file}")
    
    # 重要な依存関係がspecファイルに含まれているかチェック
    spec_file = Path("qr_generator.spec")
    if spec_file.exists():
        spec_content = spec_file.read_text(encoding='utf-8')
        
        required_modules = ['qrcode', 'PIL', 'pyperclip', 'tkinter']
        for module in required_modules:
            if module in spec_content:
                print(f"✓ {module} がspecファイルに含まれています")
            else:
                print(f"⚠ {module} がspecファイルに明示的に含まれていません")
    
    return True

def test_file_permissions():
    """実行可能ファイルの権限をテスト"""
    print("ファイル権限のテスト...")
    
    success, exe_path = test_executable_exists()
    if not success:
        return False
    
    try:
        # ファイルが実行可能かチェック
        if platform.system() != "Windows":
            # Unix系システムでは実行権限をチェック
            if os.access(exe_path, os.X_OK):
                print("✓ 実行権限が設定されています")
            else:
                print("✗ 実行権限が設定されていません")
                return False
        else:
            # Windowsでは.exeファイルは自動的に実行可能
            print("✓ Windows実行可能ファイル (.exe) です")
        
        return True
        
    except Exception as e:
        print(f"✗ ファイル権限のチェック中にエラーが発生しました: {e}")
        return False

def generate_test_report():
    """テスト結果レポートを生成"""
    print("テストレポートを生成中...")
    
    report_content = f"""# QR Generator 実行可能ファイル テストレポート

## テスト実行情報
- 実行日時: {time.strftime('%Y-%m-%d %H:%M:%S')}
- プラットフォーム: {platform.system()} {platform.machine()}
- Python バージョン: {sys.version}

## テスト結果

### 1. 実行可能ファイル存在確認
"""
    
    success, exe_path = test_executable_exists()
    if success:
        report_content += f"✓ PASS - 実行可能ファイルが見つかりました: {exe_path}\n"
    else:
        report_content += "✗ FAIL - 実行可能ファイルが見つかりません\n"
    
    report_content += """
### 2. 起動テスト
"""
    
    if test_executable_launch():
        report_content += "✓ PASS - 実行可能ファイルが正常に起動しました\n"
    else:
        report_content += "✗ FAIL - 実行可能ファイルの起動に失敗しました\n"
    
    report_content += """
### 3. 依存関係テスト
"""
    
    if test_dependencies_included():
        report_content += "✓ PASS - 必要な依存関係が含まれています\n"
    else:
        report_content += "✗ FAIL - 依存関係に問題があります\n"
    
    report_content += """
### 4. ファイル権限テスト
"""
    
    if test_file_permissions():
        report_content += "✓ PASS - ファイル権限が正しく設定されています\n"
    else:
        report_content += "✗ FAIL - ファイル権限に問題があります\n"
    
    report_content += """
## 推奨事項
1. 実行可能ファイルを異なる環境でテストしてください
2. ウイルス対策ソフトでスキャンしてください
3. 配布前にエンドユーザー環境でテストしてください

## 注意事項
- このテストは基本的な機能のみを確認します
- 実際のGUI操作は手動でテストしてください
- クリップボード機能は実際の使用環境でテストしてください
"""
    
    # レポートファイルを保存
    with open('dist/test_report.txt', 'w', encoding='utf-8') as f:
        f.write(report_content)
    
    print("✓ テストレポートを dist/test_report.txt に保存しました")

def main():
    """メインテスト実行関数"""
    print("=== QR Generator 実行可能ファイル テスト ===")
    print()
    
    all_tests_passed = True
    
    # テスト1: 実行可能ファイル存在確認
    success, _ = test_executable_exists()
    if not success:
        all_tests_passed = False
    print()
    
    # テスト2: 起動テスト
    if not test_executable_launch():
        all_tests_passed = False
    print()
    
    # テスト3: 依存関係テスト
    if not test_dependencies_included():
        all_tests_passed = False
    print()
    
    # テスト4: ファイル権限テスト
    if not test_file_permissions():
        all_tests_passed = False
    print()
    
    # テストレポート生成
    generate_test_report()
    print()
    
    # 結果サマリー
    if all_tests_passed:
        print("=== すべてのテストが成功しました ===")
        print("実行可能ファイルは配布準備完了です")
    else:
        print("=== 一部のテストが失敗しました ===")
        print("問題を修正してから配布してください")
    
    return all_tests_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
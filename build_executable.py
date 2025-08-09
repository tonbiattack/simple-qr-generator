#!/usr/bin/env python3
"""
QR Generator実行可能ファイル生成スクリプト
PyInstallerを使用してスタンドアロン実行可能ファイルを作成
"""

import os
import sys
import subprocess
import shutil
import platform
from pathlib import Path

def check_dependencies():
    """必要な依存関係がインストールされているかチェック"""
    print("依存関係をチェック中...")
    
    try:
        import PyInstaller
        print(f"✓ PyInstaller {PyInstaller.__version__} が見つかりました")
    except ImportError:
        print("✗ PyInstallerがインストールされていません")
        print("pip install pyinstaller でインストールしてください")
        return False
    
    # 必要なライブラリをチェック
    required_libs = ['qrcode', 'PIL', 'pyperclip']
    for lib in required_libs:
        try:
            __import__(lib)
            print(f"✓ {lib} が見つかりました")
        except ImportError:
            print(f"✗ {lib} がインストールされていません")
            return False
    
    return True

def clean_build_directories():
    """以前のビルドファイルをクリーンアップ"""
    print("以前のビルドファイルをクリーンアップ中...")
    
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"✓ {dir_name} ディレクトリを削除しました")
    
    # .pycファイルも削除
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.pyc'):
                os.remove(os.path.join(root, file))

def build_executable():
    """PyInstallerを使用して実行可能ファイルをビルド"""
    print("実行可能ファイルをビルド中...")
    
    spec_file = 'qr_generator.spec'
    if not os.path.exists(spec_file):
        print(f"✗ {spec_file} が見つかりません")
        return False
    
    try:
        # PyInstallerを実行
        cmd = [sys.executable, '-m', 'PyInstaller', '--clean', spec_file]
        print(f"実行コマンド: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ ビルドが成功しました")
            return True
        else:
            print("✗ ビルドが失敗しました")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            return False
            
    except Exception as e:
        print(f"✗ ビルド中にエラーが発生しました: {e}")
        return False

def verify_executable():
    """生成された実行可能ファイルを検証"""
    print("生成された実行可能ファイルを検証中...")
    
    system = platform.system()
    if system == "Windows":
        exe_path = Path("dist/QRGenerator.exe")
    elif system == "Darwin":
        exe_path = Path("dist/QRGenerator.app")
    else:
        exe_path = Path("dist/QRGenerator")
    
    if exe_path.exists():
        print(f"✓ 実行可能ファイルが生成されました: {exe_path}")
        
        # ファイルサイズを表示
        if exe_path.is_file():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"  ファイルサイズ: {size_mb:.1f} MB")
        elif exe_path.is_dir():
            # macOSアプリバンドルの場合
            total_size = sum(f.stat().st_size for f in exe_path.rglob('*') if f.is_file())
            size_mb = total_size / (1024 * 1024)
            print(f"  アプリバンドルサイズ: {size_mb:.1f} MB")
        
        return True
    else:
        print(f"✗ 実行可能ファイルが見つかりません: {exe_path}")
        return False

def create_distribution_info():
    """配布用の情報ファイルを作成"""
    print("配布用情報ファイルを作成中...")
    
    system = platform.system()
    arch = platform.machine()
    
    info_content = f"""# QR Generator 配布パッケージ

## システム情報
- OS: {system}
- アーキテクチャ: {arch}
- Python バージョン: {sys.version}

## 実行方法
"""
    
    if system == "Windows":
        info_content += """
Windows:
1. QRGenerator.exe をダブルクリックして実行
2. または、コマンドプロンプトから ./QRGenerator.exe を実行
"""
    elif system == "Darwin":
        info_content += """
macOS:
1. QRGenerator.app をダブルクリックして実行
2. または、ターミナルから open QRGenerator.app を実行
"""
    else:
        info_content += """
Linux:
1. ターミナルから ./QRGenerator を実行
2. 実行権限が必要な場合: chmod +x QRGenerator
"""
    
    info_content += """
## 注意事項
- このアプリケーションはスタンドアロンで動作し、Python環境は不要です
- 初回起動時は少し時間がかかる場合があります
- ウイルス対策ソフトが警告を出す場合がありますが、安全なアプリケーションです

## トラブルシューティング
- アプリケーションが起動しない場合は、管理者権限で実行してみてください
- クリップボード機能が動作しない場合は、システムのクリップボードアクセス権限を確認してください
"""
    
    with open('dist/README.txt', 'w', encoding='utf-8') as f:
        f.write(info_content)
    
    print("✓ README.txt を作成しました")

def main():
    """メイン実行関数"""
    print("=== QR Generator 実行可能ファイル生成スクリプト ===")
    print(f"プラットフォーム: {platform.system()} {platform.machine()}")
    print()
    
    # 依存関係チェック
    if not check_dependencies():
        print("依存関係の問題により、ビルドを中止します")
        sys.exit(1)
    
    print()
    
    # クリーンアップ
    clean_build_directories()
    print()
    
    # ビルド実行
    if not build_executable():
        print("ビルドに失敗しました")
        sys.exit(1)
    
    print()
    
    # 検証
    if not verify_executable():
        print("実行可能ファイルの検証に失敗しました")
        sys.exit(1)
    
    print()
    
    # 配布用情報作成
    create_distribution_info()
    
    print()
    print("=== ビルド完了 ===")
    print("dist/ ディレクトリに実行可能ファイルが生成されました")
    print("配布前に実行可能ファイルをテストしてください")

if __name__ == "__main__":
    main()
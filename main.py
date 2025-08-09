#!/usr/bin/env python3
"""
Private Simple QR Generator
メインアプリケーションエントリーポイント
"""

import sys
import os

# プロジェクトのsrcディレクトリをPythonパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def main():
    """アプリケーションのメインエントリーポイント"""
    try:
        print("QR Code Generator starting...")
        from qr_generator_app import QRGeneratorApp
        app = QRGeneratorApp()
        app.run()
    except Exception as e:
        print(f"Application failed to start: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
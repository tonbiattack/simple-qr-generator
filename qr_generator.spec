# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# アプリケーション情報
app_name = 'QRGenerator'
main_script = 'main.py'

# データファイルとhidden importsの収集
datas = []
hiddenimports = []

# qrcodeライブラリの依存関係
hiddenimports.extend([
    'qrcode',
    'qrcode.image',
    'qrcode.image.pil',
    'qrcode.image.svg',
    'qrcode.constants',
    'qrcode.util',
])

# PILの依存関係
hiddenimports.extend([
    'PIL',
    'PIL.Image',
    'PIL.ImageTk',
    'PIL.ImageDraw',
    'PIL.ImageFont',
])

# pyperclipの依存関係
hiddenimports.extend([
    'pyperclip',
])

# プラットフォーム固有の依存関係
if sys.platform == 'win32':
    hiddenimports.extend([
        'win32clipboard',
        'win32con',
        'win32gui',
        'pywintypes',
    ])
elif sys.platform == 'darwin':
    hiddenimports.extend([
        'pasteboard',
        'AppKit',
        'Foundation',
    ])

# tkinterの依存関係
hiddenimports.extend([
    'tkinter',
    'tkinter.ttk',
    'tkinter.messagebox',
    'tkinter.filedialog',
])

# srcディレクトリのモジュール
src_modules = [
    'qr_generator_app',
    'qr_generator',
    'clipboard_service',
    'qr_display',
    'status_feedback',
    'error_handler',
    'app_controller',
    'models',
]
hiddenimports.extend(src_modules)

a = Analysis(
    [main_script],
    pathex=['.', 'src'],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 不要なモジュールを除外してサイズを削減
        'matplotlib',
        'numpy',
        'scipy',
        'pandas',
        'jupyter',
        'IPython',
        'pytest',
        'unittest',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name=app_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # GUIアプリケーションなのでコンソールを非表示
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # アイコンファイルがある場合はここに指定
)

# macOS用のアプリケーションバンドル
if sys.platform == 'darwin':
    app = BUNDLE(
        exe,
        name=f'{app_name}.app',
        icon=None,
        bundle_identifier='com.private.qrgenerator',
        info_plist={
            'NSPrincipalClass': 'NSApplication',
            'NSAppleScriptEnabled': False,
            'CFBundleDocumentTypes': [],
        },
    )
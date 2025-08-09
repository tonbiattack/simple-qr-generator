
# Private Simple QR Generator

PythonとTkinterで作成された、シンプルかつ軽量なQRコード生成ツールです。直感的なGUIでテキストからQRコードを生成し、クリップボードへのコピーやスタンドアロン実行ファイルとしての配布が可能です。

---

## 🚀 特徴

- **高速QR生成**: 入力したテキストから即座にQRコードを生成（1秒以内）
- **リアルタイム表示**: 生成したQRコード画像をウィンドウ上に即座に表示
- **クリップボード統合**: ワンクリックでQRコード画像をクリップボードにコピー
- **クロスプラットフォーム**: Windows、macOS、Linux対応
- **スタンドアロン配布**: PyInstallerによるexe/app/バイナリファイル生成
- **軽量GUI**: Tkinterベースの直感的で軽快な操作性
- **包括的エラーハンドリング**: ユーザーフレンドリーなエラーメッセージとリカバリー機能
- **パフォーマンス最適化**: メモリ効率とレスポンス性を重視した設計
- **多言語サポート**: 日本語メッセージと国際化対応

---

## 📋 動作環境・システム要件

### 基本要件
- **Python**: 3.8以上
- **RAM**: 最小256MB、推奨512MB以上
- **ディスク容量**: 100MB以上の空き容量
- **OS**: Windows 10+、macOS 10.14+、Ubuntu 18.04+

### 必要ライブラリ
- `qrcode[pil]==7.4.2` - QRコード生成エンジン
- `Pillow==10.0.1` - 画像処理ライブラリ
- `pyperclip==1.8.2` - クリップボード操作
- `tkinter` - GUI フレームワーク（Python標準ライブラリ）

### プラットフォーム固有の依存関係
- **Windows**: `pywin32>=223` - Windows API統合
- **macOS**: `pasteboard>=1.0` - macOSクリップボード連携

---

## 🏗️ プロジェクト構造

```
private-simple-qr-generator/
├── main.py                        # アプリケーションエントリーポイント
├── requirements.txt               # Python依存関係
├── qr_generator.spec             # PyInstaller設定ファイル
├── build_executable.py          # 実行ファイル生成スクリプト
├── src/                          # メインソースコード
│   ├── qr_generator_app.py       # メインアプリケーションクラス
│   ├── qr_generator.py           # QR生成ロジック
│   ├── clipboard_service.py      # クロスプラットフォームクリップボード
│   ├── qr_display.py            # QR表示コンポーネント
│   ├── status_feedback.py       # ユーザーフィードバックシステム
│   ├── error_handler.py         # エラーハンドリング
│   ├── models.py                # データモデル
│   ├── localization.py          # 国際化サポート
│   ├── performance_optimizer.py  # パフォーマンス最適化
│   └── ui_polish.py             # UI向上機能
├── tests/                        # ユニットテスト
├── test_*.py                     # 統合・検証テスト
└── README.md                     # このファイル
```

---

## ⚡ クイックスタート

### 1. インストール
```bash
# リポジトリをクローン
git clone https://github.com/tonbiattack/private-simple-qr-generator.git
cd private-simple-qr-generator

# 仮想環境の作成（推奨）
python -m venv venv

# 仮想環境のアクティベート
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 依存関係をインストール
pip install -r requirements.txt
```

### 2. アプリケーション実行
```bash
python main.py
```

### 3. 基本的な使用方法
1. アプリケーションが起動したらテキスト入力欄にQRコードにしたいテキストを入力
2. 「QR生成」ボタンをクリック
3. 生成されたQRコードが画面に表示される
4. 必要に応じて「コピー」ボタンでクリップボードにコピー
5. 「クリア」ボタンで入力内容と表示をリセット

---

## 🔧 高度な機能

### キーボードショートカット
- `Enter` - QRコード生成
- `Ctrl+C` - クリップボードにコピー
- `Ctrl+L` - 入力欄をクリア
- `F5` - アプリケーション再読み込み

### 入力サポート
- **URL**: HTTPSリンク、ウェブサイトアドレス
- **テキスト**: 日本語、英語、Unicode文字
- **Email**: メールアドレス
- **電話番号**: 国際形式サポート
- **WiFi情報**: SSID、パスワード情報
- **地理座標**: 緯度・経度データ

### エラーハンドリング
- リアルタイム入力検証
- 自動エラー回復機能
- 詳細なエラーメッセージ表示
- ユーザーガイダンス機能

---

## 📦 スタンドアロン実行ファイルの作成

### 自動ビルドスクリプト使用（推奨）
```bash
python build_executable.py
```

### 手動ビルド
```bash
# PyInstallerをインストール
pip install pyinstaller

# 設定ファイルを使用してビルド
pyinstaller --clean qr_generator.spec

# 生成されたファイルをテスト
python test_executable.py
```

生成された実行ファイルは`dist/`フォルダに配置されます：
- **Windows**: `QRGenerator.exe`
- **macOS**: `QRGenerator.app`
- **Linux**: `QRGenerator`

---

## 🧪 テストとクオリティ保証

### テスト実行
```bash
# すべてのユニットテストを実行
python -m unittest discover tests/

# 包括的統合テスト
python test_comprehensive_integration.py

# パフォーマンステスト
python test_performance_verification.py

# GUI統合テスト
python test_gui_integration.py

# 最終統合検証
python test_final_integration.py
```

### パフォーマンス基準
- **起動時間**: 3秒以内
- **QR生成時間**: 1秒以内
- **メモリ使用量**: 50MB以下（通常動作時）
- **レスポンス時間**: ボタンクリック後0.1秒以内でフィードバック

### テストカバレッジ
- ユニットテスト: 95%以上
- 統合テスト: エンドツーエンドワークフロー
- UI テスト: 全主要操作パス
- エラーシナリオ: 異常系テストケース
- パフォーマンステスト: 負荷・メモリテスト

---

## 🛠️ 開発ガイド

### 開発環境のセットアップ
```bash
# 開発用依存関係のインストール
pip install -r requirements.txt
pip install pyinstaller  # ビルド用

# プリコミットフック（オプション）
git config core.hooksPath .githooks
```

### コード構造
- **エントリーポイント**: `main.py`
- **メインアプリケーション**: `src/qr_generator_app.py`
- **コア機能**: `src/` ディレクトリ内の各モジュール
- **テスト**: `tests/` ディレクトリとルートの統合テスト

### 開発ベストプラクティス
1. **テスト駆動開発**: 新機能実装前にテストを作成
2. **型ヒント**: すべての関数に型注釈を追加
3. **日本語ドキュメント**: コメントとドキュメントは日本語で記述
4. **エラーハンドリング**: 包括的なエラー処理とユーザーフィードバック
5. **パフォーマンス**: メモリ効率とレスポンス性を常に考慮

### コードスタイル
- **命名規則**: snake_case（関数・変数）、PascalCase（クラス）
- **インデント**: スペース4つ
- **行長**: 最大88文字
- **インポート**: 標準ライブラリ、サードパーティ、ローカルモジュールの順序

---

## 🐛 トラブルシューティング

### よくある問題と解決方法

#### アプリケーションが起動しない
```bash
# Python環境を確認
python --version

# 依存関係を再インストール
pip install -r requirements.txt --force-reinstall

# 仮想環境を再作成
deactivate
rm -rf venv  # Windowsの場合: rmdir /s venv
python -m venv venv
```

#### クリップボード機能が動作しない
- **Windows**: pywin32が正しくインストールされているか確認
- **macOS**: pureboardライブラリとアクセス権限を確認
- **Linux**: xclipまたはxselがインストールされているか確認

#### パフォーマンスが遅い
```bash
# パフォーマンステストを実行
python test_performance_verification.py

# メモリ使用量をチェック
python -c "import psutil; print(f'Available RAM: {psutil.virtual_memory().available // 1024**2}MB')"
```

#### 実行ファイルが生成されない
```bash
# PyInstallerを再インストール
pip uninstall pyinstaller
pip install pyinstaller

# ビルドディレクトリをクリーンアップ
python build_executable.py  # 自動クリーンアップ機能付き
```

---

## 📊 技術仕様

### サポートするQRコード仕様
- **バージョン**: 1-40（自動選択）
- **エラー訂正レベル**: L、M、Q、H（デフォルト：M）
- **エンコーディング**: UTF-8、ISO-8859-1、Shift_JIS
- **最大データ容量**: 3KB（テキスト）
- **画像形式**: PNG（高品質）

### システムリソース
- **CPU使用率**: 通常時5%以下、生成時30%以下
- **メモリ使用量**: ベース25MB、QR生成時追加20MB
- **ディスクI/O**: 最小限（設定保存時のみ）
- **ネットワーク**: 不要（完全オフライン動作）

---

## 🤝 コントリビューション

### 貢献方法
1. このリポジトリをフォーク
2. フィーチャーブランチを作成 (`git checkout -b feature/amazing-feature`)
3. 変更をコミット (`git commit -m 'Add some amazing feature'`)
4. ブランチにプッシュ (`git push origin feature/amazing-feature`)
5. プルリクエストを作成

### 開発ガイドライン
- 新機能にはテストを含める
- 日本語でのドキュメント更新
- パフォーマンス影響の考慮
- 既存コードスタイルの遵守

---

## 📄 ライセンス

このプロジェクトは MIT ライセンスの下で公開されています。詳細は [LICENSE](LICENSE) ファイルをご確認ください。

---

## 📞 サポート・連絡先

- **Issues**: [GitHub Issues](https://github.com/tonbiattack/private-simple-qr-generator/issues)
- **Discussions**: [GitHub Discussions](https://github.com/tonbiattack/private-simple-qr-generator/discussions)

---

## 🙏 謝辞

- QRコード生成: [qrcode](https://pypi.org/project/qrcode/) ライブラリ
- 画像処理: [Pillow](https://python-pillow.org/) ライブラリ  
- クリップボード操作: [pyperclip](https://pypi.org/project/pyperclip/) ライブラリ
- 実行ファイル生成: [PyInstaller](https://www.pyinstaller.org/) ツール

---

*最終更新: 2025年*
# 設計文書

## 概要

Private Simple QR Generatorは、PythonとTkinterを使用して構築されたデスクトップアプリケーションで、テキスト入力からQRコードを生成するための清潔で直感的なインターフェースを提供します。アプリケーションは関心の分離とコードの整理を維持するために、シンプルなModel-View-Controller（MVC）パターンに従います。

## アーキテクチャ

### 高レベルアーキテクチャ

```mermaid
graph TB
    A[ユーザーインターフェース層 - Tkinter] --> B[アプリケーションコントローラー]
    B --> C[QRコード生成サービス]
    B --> D[クリップボードサービス]
    C --> E[QRコードライブラリ - qrcode]
    D --> F[システムクリップボードAPI]
    E --> G[PIL/Pillow画像処理]
```

アプリケーションは階層化アーキテクチャを使用します：
- **プレゼンテーション層**: TkinterのGUIコンポーネント
- **ビジネスロジック層**: QRコード生成とクリップボード操作
- **サービス層**: 外部ライブラリ統合（qrcode、PIL）

### コンポーネント相互作用フロー

```mermaid
sequenceDiagram
    participant U as ユーザー
    participant GUI as Tkinter GUI
    participant Controller as アプリコントローラー
    participant QRService as QR生成器
    participant ClipService as クリップボードサービス
    
    U->>GUI: テキスト入力と生成ボタンクリック
    GUI->>Controller: handle_generate_qr()
    Controller->>QRService: generate_qr_code(text)
    QRService->>Controller: QR画像を返す
    Controller->>GUI: update_qr_display(image)
    GUI->>U: QRコードを表示
    
    U->>GUI: クリップボードにコピーボタンクリック
    GUI->>Controller: handle_copy_to_clipboard()
    Controller->>ClipService: copy_image_to_clipboard(image)
    ClipService->>Controller: 成功ステータスを返す
    Controller->>GUI: show_copy_feedback()
    GUI->>U: 成功メッセージを表示
```

## コンポーネントとインターフェース

### 1. メインアプリケーションクラス（QRGeneratorApp）

**責任:**
- メインアプリケーションウィンドウの初期化と管理
- GUIコンポーネントとサービス間の調整
- アプリケーションライフサイクルの処理

**主要メソッド:**
- `__init__()`: アプリケーションの初期化
- `setup_ui()`: GUIコンポーネントの作成とレイアウト
- `run()`: アプリケーションメインループの開始

### 2. GUIコンポーネント

**テキスト入力コンポーネント:**
- `tkinter.Entry`: QRコード内容のテキスト入力フィールド
- `tkinter.Label`: 入力フィールドラベル
- 入力検証とプレースホルダーテキストサポート

**ボタンコンポーネント:**
- 生成ボタン: QRコード作成をトリガー
- クリップボードにコピーボタン: QRコードをシステムクリップボードにコピー
- ボタン状態管理（有効/無効）

**表示コンポーネント:**
- QRコード表示用の画像サポート付き`tkinter.Label`
- 動的画像サイズ調整と配置
- QRコードが生成されていない時のプレースホルダー画像

**ステータス/フィードバックコンポーネント:**
- ユーザーフィードバック用のステータスバーまたはメッセージエリア
- エラーメッセージ表示
- 成功確認メッセージ

### 3. QRコード生成サービス

**インターフェース:**
```python
class QRCodeGenerator:
    def generate_qr_code(self, text: str, size: tuple = (200, 200)) -> PIL.Image:
        """テキスト入力からQRコードを生成"""
        pass
    
    def validate_input(self, text: str) -> bool:
        """QRコード生成用の入力テキストを検証"""
        pass
```

**責任:**
- qrcodeライブラリを使用したQRコード生成
- QRコード設定の処理（サイズ、エラー訂正など）
- 入力検証とサニタイゼーション
- GUI表示用の画像フォーマット変換

### 4. クリップボードサービス

**インターフェース:**
```python
class ClipboardService:
    def copy_image_to_clipboard(self, image: PIL.Image) -> bool:
        """PIL画像をシステムクリップボードにコピー"""
        pass
    
    def is_clipboard_available(self) -> bool:
        """クリップボード操作が利用可能かチェック"""
        pass
```

**責任:**
- システムクリップボード操作の処理
- PIL画像をクリップボード互換フォーマットに変換
- クロスプラットフォームクリップボードサポートの提供
- クリップボード操作のエラーハンドリング

### 5. エラーハンドラー

**インターフェース:**
```python
class ErrorHandler:
    def handle_generation_error(self, error: Exception) -> str:
        """QRコード生成エラーを処理"""
        pass
    
    def handle_clipboard_error(self, error: Exception) -> str:
        """クリップボード操作エラーを処理"""
        pass
```

## データモデル

### QRコード設定
```python
@dataclass
class QRConfig:
    version: int = 1
    error_correction: int = qrcode.constants.ERROR_CORRECT_L
    box_size: int = 10
    border: int = 4
    fill_color: str = "black"
    back_color: str = "white"
```

### アプリケーション状態
```python
@dataclass
class AppState:
    current_text: str = ""
    current_qr_image: Optional[PIL.Image] = None
    is_qr_generated: bool = False
    last_error: Optional[str] = None
```

## エラーハンドリング

### エラーカテゴリ

1. **入力検証エラー**
   - 空の入力テキスト
   - QRコード生成には長すぎるテキスト
   - 無効な文字またはエンコーディング問題

2. **QR生成エラー**
   - ライブラリ初期化失敗
   - メモリ割り当て問題
   - 画像処理エラー

3. **クリップボードエラー**
   - クリップボードアクセス拒否
   - サポートされていない画像フォーマット
   - システムクリップボード利用不可

4. **GUIエラー**
   - ウィジェット初期化失敗
   - 画像表示エラー
   - ウィンドウ管理問題

### エラーハンドリング戦略

- **グレースフル・デグラデーション**: 重要でない機能が失敗してもアプリケーションは動作を継続
- **ユーザーフレンドリーメッセージ**: 技術的エラーを理解しやすいメッセージに変換
- **ログ記録**: デバッグ目的ですべてのエラーをログ記録
- **回復オプション**: ユーザーに問題解決のための明確な手順を提供

### エラー表示実装
```python
def show_error_message(self, error_type: str, message: str):
    """適切なスタイリングでGUIにエラーメッセージを表示"""
    # 重要なエラーにはtkinter.messageboxを使用
    # 軽微な検証エラーにはステータスバーを使用
    # 解決のためのコンテキストヘルプを提供
```

## テスト戦略

### ユニットテスト
- **QRコード生成**: 様々な入力タイプとエッジケースをテスト
- **クリップボード操作**: テスト用にシステムクリップボードをモック
- **入力検証**: 境界条件と無効な入力をテスト
- **エラーハンドリング**: 適切なエラー伝播と処理を検証

### 統合テスト
- **GUI統合**: 完全なユーザーワークフローをテスト
- **サービス統合**: コンポーネント間の相互作用をテスト
- **クロスプラットフォームテスト**: 異なるオペレーティングシステムでの機能を検証

### パフォーマンステスト
- **起動時間**: アプリケーション起動パフォーマンスを測定
- **QR生成速度**: 様々な入力サイズでの生成時間をテスト
- **メモリ使用量**: 動作中のメモリ消費を監視
- **ストレステスト**: 連続して複数のQRコードを生成

### テストフレームワーク
- **pytest**: 主要テストフレームワーク
- **unittest.mock**: 外部依存関係のモック用
- **tkinter.test**: GUIコンポーネントテスト用
- **Coverage.py**: コードカバレッジ分析用

## 実装ノート

### 依存関係
- **Python 3.8+**: 最小Python版要件
- **tkinter**: GUIフレームワーク（Python標準ライブラリに含まれる）
- **qrcode**: QRコード生成ライブラリ
- **Pillow (PIL)**: 画像処理と操作
- **pyperclip**: クロスプラットフォームクリップボード操作（プラットフォーム固有ソリューションの代替）

### クロスプラットフォーム考慮事項
- **ファイルパス**: クロスプラットフォームパス処理に`os.path`または`pathlib`を使用
- **クリップボード操作**: プラットフォーム固有のクリップボード処理を実装
- **GUIスケーリング**: 異なるDPI設定と画面解像度を処理
- **フォントレンダリング**: プラットフォーム間で一貫したフォントレンダリングを保証

### パフォーマンス最適化
- **遅延読み込み**: 必要な時のみ重い依存関係を読み込み
- **画像キャッシュ**: 生成されたQRコードをキャッシュして再生成を回避
- **メモリ管理**: メモリリークを防ぐためにPIL画像を適切に破棄
- **スレッド処理**: 大きな入力に対してバックグラウンドQR生成を検討（必要に応じて）

### セキュリティ考慮事項
- **入力サニタイゼーション**: すべてのユーザー入力を検証・サニタイズ
- **クリップボードセキュリティ**: クリップボード内の機密データに注意
- **ファイルシステムアクセス**: 必要な操作のみにファイルシステムアクセスを制限
- **依存関係セキュリティ**: すべての依存関係を最新の安全なバージョンに保持
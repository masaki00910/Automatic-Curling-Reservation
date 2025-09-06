# デバッグガイド

このガイドでは、システムを段階的にデバッグし、どのコードがどの処理をしているかを確認する方法を説明します。

## 🔧 デバッグ環境のセットアップ

### 1. デバッグ用設定ファイルの作成

`.env` ファイルに以下のデバッグ設定を追加：

```bash
# デバッグ設定
DEBUG_MODE=true              # 詳細なデバッグ情報を表示
STEP_BY_STEP=true           # ステップごとに一時停止
SAVE_SCREENSHOTS=true      # 各ステップでスクリーンショットを保存
SAVE_PAGE_SOURCE=true      # 各ステップでページソースを保存
HEADLESS_MODE=false        # ブラウザを表示して動作を確認
LOG_LEVEL=DEBUG            # より詳細なログを出力
```

### 2. デバッグ実行

```bash
# デバッグメニューを使用した実行
python debug_main.py

# 特定のテストのみ実行
python debug_main.py nav        # 基本ナビゲーション
python debug_main.py login_page # ログインページアクセス
python debug_main.py analyze    # ログインフォーム分析
python debug_main.py login      # ログインプロセス
python debug_main.py interactive # 対話的デバッグ
```

## 🔍 デバッグ機能の説明

### DebugHelper クラスの主要機能

#### 1. ステップ実行 (`debug_step()`)
```python
debug_helper.debug_step("login_attempt", "ログイン情報を入力中")
```
- 各処理ステップで自動的にスクリーンショット保存
- ページソースの保存
- 現在のURLの表示
- ステップバイステップモードでは手動進行

#### 2. 要素検索デバッグ (`find_elements_debug()`)
```python
elements = debug_helper.find_elements_debug(By.CSS_SELECTOR, "input[type='text']", "Text inputs")
```
- 要素の検索結果を詳細表示
- 見つかった要素の属性情報を表示
- 要素のテキスト内容を表示

#### 3. 要素情報の詳細表示 (`log_element_info()`)
```python
debug_helper.log_element_info(element, "ログインボタン")
```
- 要素のタグ名、テキスト、属性を表示
- 表示状態、有効状態を確認

#### 4. 要素のハイライト (`highlight_element()`)
```python
debug_helper.highlight_element(login_button)
```
- 対象要素を赤枠で強調表示
- 視覚的に要素を確認可能

#### 5. 対話的デバッグセッション (`interactive_element_selector()`)
ブラウザの画面を見ながら、リアルタイムで要素を調査：

```bash
# 使用可能なコマンド
find input[type='text']     # CSS セレクタで要素検索
xpath //button[@type='submit']  # XPath で要素検索
url                         # 現在のURLを表示
title                       # ページタイトルを表示
screenshot                  # スクリーンショット撮影
source                      # ページソース保存
quit                        # セッション終了
```

## 📁 デバッグファイルの構成

デバッグ実行時に以下のファイルが生成されます：

```
debug/
├── screenshots/           # スクリーンショット
│   ├── step_01_20241210_143022_basic_navigation.png
│   ├── step_02_20241210_143025_login_page_access.png
│   └── ...
└── pagesource/           # ページソース
    ├── step_01_20241210_143022_basic_navigation.html
    ├── step_02_20241210_143025_login_page_access.html
    └── ...
```

## 🎯 デバッグのベストプラクティス

### 1. 段階的なテスト
1. **基本ナビゲーション**: サイトへのアクセス確認
2. **ログインページ**: ログインページの読み込み確認
3. **フォーム分析**: ログインフォームの要素調査
4. **ログインテスト**: 実際のログイン処理

### 2. 問題の特定方法

#### エラーが発生した場合
1. **ログを確認**: エラーメッセージとスタックトレース
2. **スクリーンショット**: その時点のブラウザ画面
3. **ページソース**: HTML構造の確認
4. **要素検索**: 対象要素の存在確認

#### セレクタが見つからない場合
```python
# 対話的セッションで調査
python debug_main.py interactive

# セッション内で要素を探す
find input                  # 全入力フィールドを検索
find button                 # 全ボタンを検索
xpath //form               # フォーム要素をXPathで検索
```

### 3. ログイン問題のデバッグ手順

1. **ログインページアクセス確認**
   ```bash
   python debug_main.py login_page
   ```

2. **フォーム要素の分析**
   ```bash
   python debug_main.py analyze
   ```

3. **セレクタの調整**
   - `src/auth/login.py` の `_input_credentials()` メソッド
   - `id_selectors` と `password_selectors` のリストを調整

4. **ログイン処理のテスト**
   ```bash
   python debug_main.py login
   ```

## 📝 コード修正の指針

### ログイン機能の修正例

`src/auth/login.py` の `_input_credentials()` メソッド:

```python
# 元のセレクタで見つからない場合
id_selectors = [
    "input[name='login_id']",    # デフォルト
    "input[name='username']",
    # サイト固有のセレクタを追加
    "input[name='userId']",      # 実際のサイトに合わせて追加
    "input[id='login-field']",   # 実際のid属性
]
```

### 空き状況チェック機能の修正例

`src/monitoring/availability_checker.py` の `_get_available_slots()` メソッド:

```python
# 実際のサイトの構造に合わせてセレクタを調整
slot_selectors = [
    "//div[@class='time-slot']",     # デフォルト
    "//td[@class='available']",
    # 実際のサイト構造に合わせて追加
    "//div[contains(@class, 'slot-available')]",
    "//button[contains(@class, 'reserve-btn')]",
]
```

## 🔄 継続的なデバッグ

システムを本格運用する前に：

1. **全機能のテスト**: 各機能を個別にテスト
2. **エラーハンドリングの確認**: 異常系のテスト
3. **長時間動作テスト**: 安定性の確認
4. **ログ出力の調整**: 本番用のログレベル設定

## 🆘 よくある問題と解決法

### 1. 要素が見つからない
- **原因**: セレクタの不一致、ページ読み込み未完了
- **対処**: 対話的デバッグで実際の要素を確認し、セレクタを修正

### 2. ログインに失敗する
- **原因**: フォームフィールドの識別ミス、CSRF対策など
- **対処**: ログインフォーム分析でフィールドを特定

### 3. 予約処理が動作しない
- **原因**: 予約フローの変更、新しい確認画面の追加
- **対処**: 予約フロー全体を段階的にデバッグ

このデバッグガイドを活用して、段階的にシステムを完成させてください。
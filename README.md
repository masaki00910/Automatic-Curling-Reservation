# カーリング場自動予約システム

SeleniumとPythonを使用した、カーリング場の空き状況監視と自動予約システムです。
Dockerコンテナ内で動作し、定期的な監視と予約を自動化できます。

## 機能

- **ログイン機能**: 予約サイトへの自動ログイン
- **空き状況監視**: 指定日の空き状況を定期的にチェック
- **自動予約**: 空きを検出した際の自動予約実行
- **スケジュール予約**: 月1回の定期予約
- **ログ出力**: 詳細なログによる動作状況の記録

## プロジェクト構成

```
Automatic-Curling-Reservation/
├── main.py                      # メイン実行ファイル
├── config.py                    # 設定管理
├── requirements.txt             # Python依存パッケージ
├── Dockerfile                   # Docker設定
├── docker-compose.yml           # Docker Compose設定
├── .env.example                 # 環境変数テンプレート
├── .gitignore                   # Git無視設定
├── README.md                    # このファイル
├── src/                         # ソースコード
│   ├── auth/                    # 認証関連
│   │   ├── __init__.py
│   │   └── login.py            # ログイン機能
│   ├── monitoring/              # 監視関連
│   │   ├── __init__.py
│   │   └── availability_checker.py  # 空き状況チェック
│   ├── reservation/             # 予約関連
│   │   ├── __init__.py
│   │   └── reservation_executor.py  # 予約実行
│   └── utils/                   # ユーティリティ
│       ├── __init__.py
│       ├── driver_manager.py    # Seleniumドライバー管理
│       └── logger.py           # ログ設定
├── logs/                        # ログファイル格納
└── tests/                       # テストファイル（今後追加）
```

## セットアップ

### 1. リポジトリのクローン

```bash
git clone https://github.com/your-username/Automatic-Curling-Reservation.git
cd Automatic-Curling-Reservation
```

### 2. 環境設定

`.env.example` を参考に `.env` ファイルを作成し、設定を編集してください：

```bash
cp .env.example .env
```

`.env` ファイルの主要設定項目：

```bash
# 予約サイトの設定
SITE_URL=https://your-curling-site.com
LOGIN_URL=https://your-curling-site.com/login

# ログイン認証情報
LOGIN_ID=your_login_id
LOGIN_PASSWORD=your_password

# 予約設定
RESERVATION_DAY=1          # 毎月の予約実行日
RESERVATION_TIME=09:00     # 予約実行時刻
TARGET_DATE_OFFSET=30      # 何日先の予約を取るか

# 監視設定
CHECK_INTERVAL=300         # 空き状況チェック間隔（秒）
MONITOR_START_TIME=08:00   # 監視開始時刻
MONITOR_END_TIME=22:00     # 監視終了時刻
```

### 3. Docker環境での実行

```bash
# イメージのビルドと起動
docker-compose up --build

# バックグラウンド実行
docker-compose up -d

# ログの確認
docker-compose logs -f
```

### 4. ローカル環境での実行

```bash
# 依存パッケージのインストール
pip install -r requirements.txt

# 対話型モードで実行
python main.py

# 特定のモードで実行
python main.py check      # 空き状況チェック
python main.py monitor    # 継続監視
python main.py schedule   # スケジュール実行
```

## 使用方法

### 対話型モード

`python main.py` でシステムを起動すると、以下のメニューが表示されます：

1. **空き状況チェック**: 一度だけ空き状況をチェック
2. **空き状況監視**: 継続的に空き状況を監視
3. **定期予約のスケジュール開始**: 月1回の定期予約を開始
4. **終了**: システム終了

### コマンドラインモード

```bash
# 空き状況の単発チェック
python main.py check

# 空き状況の継続監視
python main.py monitor

# 定期予約のスケジュール実行
python main.py schedule
```

## 主要クラスと関数

### LoginManager (src/auth/login.py)
- `login()`: サイトにログイン
- `is_logged_in()`: ログイン状態の確認
- `logout()`: ログアウト

### AvailabilityChecker (src/monitoring/availability_checker.py)
- `check_availability(date, time_slot)`: 指定日時の空き状況チェック
- `monitor_availability(dates, callback)`: 複数日の継続監視

### ReservationExecutor (src/reservation/reservation_executor.py)
- `make_reservation(date, time_slot, info)`: 予約実行
- `cancel_reservation(reservation_id)`: 予約キャンセル

### DriverManager (src/utils/driver_manager.py)
- `create_driver()`: Seleniumドライバーの作成
- `quit_driver()`: ドライバーの終了

## ログ

システムの動作ログは `logs/reservation.log` に出力されます。
ログレベルは環境変数 `LOG_LEVEL` で調整可能です。

## カスタマイズ

### 特定のサイトに対応する場合

各モジュールのセレクタやXPathを、対象サイトに合わせて調整してください：

- `src/auth/login.py`: ログインフォームのセレクタ
- `src/monitoring/availability_checker.py`: 空き状況表示のセレクタ
- `src/reservation/reservation_executor.py`: 予約フォームのセレクタ

### 追加設定

`config.py` に新しい設定項目を追加して、システムをカスタマイズできます。

## 注意事項

1. **利用規約の確認**: 対象サイトの利用規約を必ず確認してください
2. **アクセス頻度**: サーバーに負荷をかけないよう、適切な間隔を設定してください
3. **認証情報の管理**: ログイン情報は適切に管理し、外部に漏れないよう注意してください
4. **法的責任**: 自動化による問題については利用者の責任となります

## トラブルシューティング

### よくある問題

1. **ログインに失敗する**
   - 認証情報を確認
   - サイトのセレクタが変更されていないかチェック

2. **空き状況が取得できない**
   - ページ構造の変更を確認
   - 待機時間の調整

3. **予約に失敗する**
   - 入力フォームの要素をチェック
   - 必須項目の入力漏れを確認

### ログの確認

```bash
# リアルタイムでログを確認
tail -f logs/reservation.log

# エラーログのみを確認
grep "ERROR" logs/reservation.log
```

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## 貢献

バグ報告や改善提案は、GitHubのIssueまでお願いします。
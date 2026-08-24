# Programming Quantum Computers 章別クイズ（個人学習用）

`Teleportation` / `One Qubit` / `Multi Qubit` / `Arithmetic` の4章から、各30問（計120問）の
4択クイズを収録したローカル専用アプリです。配布は想定していません。

## セットアップ

```bash
cd quiz_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 起動

```bash
python3 app.py
```

ブラウザで http://127.0.0.1:5001 を開いてください。

## 使い方

- ホーム画面で章（または全章まとめて）を選んでクイズ開始。問題の出題順は毎回固定です（前の問題の結果を参照する設問があるため）。
- 選択肢をクリックして回答。正誤とその場で解説が表示されます。
- 間違えた問題は自動で `quiz.db`（SQLite）に記録されます。
- ヘッダーの「間違い履歴」から、これまでに間違えた回数の多い問題を確認できます（クリアも可能）。
- ヘッダー右上で 日本語 / English / ไทย を切り替え可能です。問題文・選択肢・解説・画面表示すべてが選択した言語で表示されます。

## データ構成

- `data/ch1.yaml` 〜 `data/ch4.yaml`: 問題データ（YAML）。各30問、`ja`/`en`/`th` の3言語を保持。
- `static/images/ch1〜4/`: 教科書PDFから抽出した図版。
- `quiz.db`: 実行時に自動生成されるSQLiteデータベース（間違い回答ログ）。gitignore等で除外推奨。

# Git設定とリモートリポジトリ接続ガイド

## ステップ1: Gitのユーザー情報を設定

コミットするには、まずGitにあなたの名前とメールアドレスを登録する必要があります。

### 方法1: グローバル設定（推奨）

すべてのGitリポジトリで使える設定：

```bash
git config --global user.name "あなたの名前"
git config --global user.email "your.email@example.com"
```

### 方法2: このリポジトリのみに設定

このプロジェクトだけで使う設定：

```bash
git config user.name "あなたの名前"
git config user.email "your.email@example.com"
```

**例：**
```bash
git config --global user.name "soulk"
git config --global user.email "soulk@example.com"
```

## ステップ2: リモートリポジトリを作成（GitHubなどの場合）

### GitHubで新しいリポジトリを作成

1. GitHubにログイン
2. 右上の「+」→「New repository」をクリック
3. リポジトリ名を入力（例: `kindle_to_pdf`）
4. 「Public」または「Private」を選択
5. 「Initialize this repository with a README」は**チェックしない**
6. 「Create repository」をクリック

### リポジトリのURLをコピー

作成後、表示されるURLをコピーしてください：
- HTTPS: `https://github.com/ユーザー名/kindle_to_pdf.git`
- SSH: `git@github.com:ユーザー名/kindle_to_pdf.git`

## ステップ3: リモートリポジトリを追加

```bash
git remote add origin https://github.com/ユーザー名/リポジトリ名.git
```

（実際のURLに置き換えてください）

## ステップ4: ファイルをコミット

ユーザー情報を設定した後：

```bash
git commit -m "Initial commit: Kindle to PDF converter with OCR functionality"
```

## ステップ5: リモートにプッシュ

```bash
git push -u origin main
```

## まとめ

1. ✅ Gitユーザー情報を設定
2. ✅ リモートリポジトリを作成（GitHubなど）
3. ✅ `git remote add origin <URL>` でリモートを追加
4. ✅ `git commit` でコミット
5. ✅ `git push -u origin main` でプッシュ

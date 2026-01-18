# Tesseract OCR 日本語データのインストール手順

## 概要

このスクリプトでOCR機能を使用するには、Tesseract OCRと日本語データファイルが必要です。
Tesseract OCRのインストール時に日本語を選択できなかった場合でも、後から日本語データを追加できます。

## 手順

### 1. Tesseract OCRのインストール確認

まず、Tesseract OCRがインストールされているか確認してください。

**Windowsの場合:**
- 通常のインストールパス: `C:\Program Files\Tesseract-OCR\`
- コマンドプロンプトで `tesseract --version` を実行して確認

### 2. 日本語データファイルのダウンロード

以下のURLから日本語データファイルをダウンロードしてください:

**直接ダウンロード:**
- https://github.com/tesseract-ocr/tessdata/raw/main/jpn.traineddata

または、GitHubリポジトリから:
- https://github.com/tesseract-ocr/tessdata
- `jpn.traineddata` ファイルをダウンロード

### 3. データファイルの配置

ダウンロードした `jpn.traineddata` を以下のフォルダに配置してください:

```
C:\Program Files\Tesseract-OCR\tessdata\jpn.traineddata
```

**注意:**
- 管理者権限が必要な場合があります
- フォルダパスはインストール場所によって異なる場合があります

### 4. インストールの確認

以下のコマンドで日本語データが正しくインストールされたか確認できます:

```bash
python -c "import pytesseract; print(pytesseract.get_languages())"
```

出力に `jpn` が含まれていれば成功です。

## トラブルシューティング

### 日本語データが見つからない場合

1. **パスの確認:**
   - Tesseractのインストールパスを確認
   - `tessdata` フォルダが存在するか確認

2. **ファイル名の確認:**
   - ファイル名は正確に `jpn.traineddata` である必要があります
   - 拡張子が `.txt` などになっていないか確認

3. **権限の確認:**
   - 管理者権限でファイルをコピーしてみてください

### 英語のみで使用する場合

日本語データが不要な場合は、以下のように英語のみでOCRを実行できます:

```bash
python kindle_capture.py --ocr --ocr-lang eng
```

## 参考リンク

- Tesseract OCR公式: https://github.com/tesseract-ocr/tesseract
- 言語データリポジトリ: https://github.com/tesseract-ocr/tessdata
- Windows版インストーラー: https://github.com/UB-Mannheim/tesseract/wiki

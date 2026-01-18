# OCR機能の使い方と確認方法

## OCR機能とは？

OCR（Optical Character Recognition）機能により、画像からテキストを抽出してPDFに埋め込むことができます。これにより、生成されたPDFで**テキスト検索**が可能になります。

## 基本的な使い方

### 1. OCR付きでPDFを生成（新規作成）

```bash
python kindle_capture.py --ocr
```

これで、キャプチャした画像からテキストを抽出し、検索可能なPDFが生成されます。

### 2. 既存のPDFにOCRを追加

既に作成済みのPDFファイルにOCRテキストレイヤーを追加することもできます：

```bash
# 基本的な使い方（出力ファイル名は自動生成: 元のファイル名_ocr.pdf）
python kindle_capture.py --add-ocr-to-pdf existing_file.pdf

# 出力ファイル名を指定
python kindle_capture.py --add-ocr-to-pdf existing_file.pdf --output output_with_ocr.pdf

# 言語を指定（日本語のみ）
python kindle_capture.py --add-ocr-to-pdf existing_file.pdf --ocr-lang jpn

# DPIを指定（高品質、ただし処理が遅い）
python kindle_capture.py --add-ocr-to-pdf existing_file.pdf --ocr-dpi 300
```

**注意**: 既存PDFにOCRを追加するには、`pdf2image`ライブラリと`poppler`が必要です。

### 2. OCR機能のテスト（推奨）

実際にPDFを生成する前に、OCRが正しく動作するかテストできます：

```bash
# 既存の画像ファイルでテスト
python test_ocr.py captured_pages_temp\page_0001_20260115_212530.jpg

# または、画像パスを指定しないと最初に見つかった画像で自動テスト
python test_ocr.py
```

テストスクリプトは以下を表示します：
- 利用可能な言語データ
- 抽出されたテキストブロック数
- 信頼度の統計
- 抽出されたテキストのサンプル

## OCRが正しく動作しているかの確認方法

### 方法1: PDFで検索機能を試す（最も簡単）

1. **OCR付きでPDFを生成**
   ```bash
   python kindle_capture.py --ocr --output test_ocr.pdf
   ```

2. **PDFを開く**
   - Adobe Acrobat Reader、Chrome、Edgeなどで開く

3. **検索機能を使用**
   - **Windows**: `Ctrl + F`
   - **Mac**: `Cmd + F`
   - PDF内のテキストを検索してみてください

4. **確認**
   - 検索でテキストが見つかれば → **OCRは正しく動作しています！**
   - 検索で何も見つからない場合 → OCRが正しく動作していない可能性があります

### 方法2: テストスクリプトを使用

```bash
python test_ocr.py <画像ファイルのパス>
```

出力例：
```
利用可能な言語: eng, jpn, jpn_vert, osd
抽出されたテキストブロック数: 115
平均信頼度: 89.2%
[成功] OCRテスト成功！
```

### 方法3: 抽出されたテキストを確認

テストスクリプトを実行すると、抽出されたテキストが表示されます。これで、OCRが正しくテキストを認識しているか確認できます。

## よくある質問

### Q: OCRなしのPDFとOCRありのPDFの違いは？

**OCRなし:**
- 画像のみのPDF
- テキスト検索ができない
- ファイルサイズが小さい
- 生成が速い

**OCRあり:**
- 画像 + 透明なテキストレイヤー
- テキスト検索ができる
- ファイルサイズがやや大きい
- 生成に時間がかかる（1ページあたり数秒）

### Q: OCRの精度を上げるには？

1. **画像の品質を上げる**
   - 鮮明なスクリーンショットを取得
   - 解像度を高くする

2. **適切な言語を指定**
   - 日本語のみ: `--ocr-lang jpn`
   - 英語のみ: `--ocr-lang eng`
   - 日本語+英語: `--ocr-lang jpn+eng` (デフォルト)

3. **信頼度の低いテキストは自動的に除外されます**
   - 信頼度30%未満のテキストはPDFに埋め込まれません

### Q: OCR処理が遅い

OCR処理は時間がかかります（1ページあたり数秒）。これは正常な動作です。
- ページ数が多い場合は、処理に時間がかかります
- 進捗状況が表示されますので、しばらくお待ちください

### Q: 検索で見つからない

以下の可能性があります：
1. OCRが正しく実行されていない
   - テストスクリプトで確認してください
2. PDFビューアの問題
   - 別のPDFビューアで試してみてください（Chrome、Edge、Adobe Readerなど）
3. テキストが画像として認識されていない
   - 画像の品質が低い可能性があります

## トラブルシューティング

### エラー: "Tesseract not found"

Tesseract OCRがインストールされていません。インストールしてください。

### エラー: "Language data not found"

日本語データがインストールされていません。`OCR_SETUP_GUIDE.md`を参照してください。

### OCRの精度が低い

- 画像の品質を確認
- テストスクリプトで信頼度を確認
- 必要に応じて画像の前処理を行う

## まとめ

### 新規PDF作成時
1. **テスト**: `python test_ocr.py` でOCRをテスト
2. **生成**: `python kindle_capture.py --ocr` でPDFを生成
3. **確認**: PDFを開いて `Ctrl+F` で検索機能を試す

### 既存PDFにOCR追加
1. **追加**: `python kindle_capture.py --add-ocr-to-pdf existing.pdf` でOCRを追加
2. **確認**: 生成されたPDFを開いて `Ctrl+F` で検索機能を試す

検索でテキストが見つかれば、OCRは正しく動作しています！

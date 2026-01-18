# 既存PDFにOCRを追加する方法

## 基本的な使い方

既存のPDFファイルにOCRを追加するのは、コマンドを1つ実行するだけです！

### ステップ1: コマンドプロンプトまたはPowerShellを開く

1. **Windowsキーを押す**
2. **「cmd」または「powershell」と入力**
3. **Enterキーを押す**

### ステップ2: プロジェクトフォルダに移動

以下のコマンドを入力してEnterキーを押します：

```bash
cd C:\Users\soulk\AIcode\kindle_to_pdf
```

（フォルダの場所が違う場合は、そのパスに変更してください）

### ステップ3: OCRを追加するコマンドを実行

#### パターン1: 同じフォルダにあるPDFファイルの場合

```bash
python kindle_capture.py --add-ocr-to-pdf kindle_book.pdf
```

これで、`kindle_book_ocr.pdf` というファイルが生成されます。

#### パターン2: 出力ファイル名を指定する場合

```bash
python kindle_capture.py --add-ocr-to-pdf kindle_book.pdf --output my_ocr_file.pdf
```

#### パターン3: 別のフォルダにあるPDFファイルの場合

```bash
python kindle_capture.py --add-ocr-to-pdf "C:\Users\soulk\Documents\my_file.pdf"
```

（パスにスペースが含まれる場合は、ダブルクォートで囲んでください）

## 実際の例

プロジェクト内にあるPDFファイルで試してみましょう：

```bash
# kindle_book.pdfにOCRを追加
python kindle_capture.py --add-ocr-to-pdf kindle_book.pdf

# search inside yourself.pdfにOCRを追加
python kindle_capture.py --add-ocr-to-pdf "search inside yourself.pdf"
```

## popplerが見つからない場合

もし「popplerが見つかりません」というエラーが出た場合：

### 方法1: 環境変数PATHを確認

1. **コマンドプロンプトを開く**
2. **以下のコマンドを実行**：
   ```bash
   echo %PATH%
   ```
3. **出力の中にpopplerのbinフォルダのパスが含まれているか確認**

含まれていない場合：
- 環境変数の設定を確認してください
- **コマンドプロンプトを完全に閉じて、再度開いてください**
- それでもダメな場合は、PCを再起動してみてください

### 方法2: 環境変数POPPLER_PATHを設定

1. **Windowsキーを押して「環境変数」と入力**
2. **「環境変数を編集」をクリック**
3. **「新規」ボタンをクリック**
4. **以下を入力**：
   - 変数名: `POPPLER_PATH`
   - 変数値: popplerのbinフォルダのパス
     - 例: `C:\poppler\Release-23.11.0-0\Library\bin`
5. **「OK」をクリック**
6. **コマンドプロンプトを再起動**

### 方法3: popplerのインストール場所を確認

popplerをどこにインストールしたか覚えていますか？

- ダウンロードフォルダに解凍した場合
- デスクトップに解凍した場合
- Cドライブの直下に解凍した場合

その場所を確認して、`bin`フォルダのパスを環境変数に設定してください。

## よくある質問

### Q: PDFファイルをどうやって指定すればいい？

**A:** コマンドの後にPDFファイルのパスを書くだけです。

- 同じフォルダにある場合: `kindle_book.pdf`
- 別のフォルダにある場合: `"C:\Users\soulk\Documents\file.pdf"`

### Q: 複数のPDFに一度にOCRを追加できる？

**A:** 現在は1つずつ処理する必要があります。複数のPDFがある場合は、それぞれ個別にコマンドを実行してください。

### Q: 処理にどのくらい時間がかかる？

**A:** PDFのページ数によります。1ページあたり数秒かかります。
- 10ページ: 約1-2分
- 100ページ: 約10-20分

### Q: 元のPDFファイルはどうなる？

**A:** 元のPDFファイルはそのまま残ります。新しいファイル（`元のファイル名_ocr.pdf`）が生成されます。

## トラブルシューティング

### エラー: "指定されたPDFファイルが見つかりません"

**原因**: PDFファイルのパスが間違っている

**解決方法**:
1. PDFファイルの場所を確認
2. パスが正しいか確認（スペースがある場合はダブルクォートで囲む）
3. ファイル名の大文字小文字を確認

### エラー: "popplerが見つかりません"

**解決方法**: 上記の「popplerが見つからない場合」を参照

### エラー: "Tesseract not found"

**解決方法**: Tesseract OCRがインストールされているか確認してください

## 次のステップ

OCRが追加されたPDFを開いて、`Ctrl+F`で検索機能を試してみてください！
検索でテキストが見つかれば、OCRは正しく動作しています。

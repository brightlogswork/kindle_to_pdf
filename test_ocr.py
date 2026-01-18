"""
OCR機能のテストスクリプト
既存の画像ファイルでOCRが正しく動作するか確認できます。
"""

import os
import sys
import pytesseract
from PIL import Image
from kindle_capture import setup_tesseract_path, perform_ocr, check_tesseract_languages

def test_ocr_on_image(image_path, lang='jpn+eng', show_text=True):
    """
    指定された画像でOCRをテストします。
    
    Args:
        image_path: テストする画像ファイルのパス
        lang: OCR言語コード
        show_text: 抽出されたテキストを表示するか
    """
    print("=" * 60)
    print("OCR機能のテスト")
    print("=" * 60)
    
    # Tesseractのパスを設定
    setup_tesseract_path()
    
    # 利用可能な言語を確認
    print("\n1. 利用可能な言語を確認中...")
    available_langs = check_tesseract_languages()
    if available_langs:
        print(f"   利用可能な言語: {', '.join(available_langs)}")
    else:
        print("   警告: 言語データが見つかりません")
        return False
    
    # 画像ファイルの存在確認
    if not os.path.exists(image_path):
        print(f"\nエラー: 画像ファイルが見つかりません: {image_path}")
        return False
    
    print(f"\n2. 画像ファイルを読み込み中: {image_path}")
    try:
        image = Image.open(image_path)
        print(f"   画像サイズ: {image.size[0]} x {image.size[1]} pixels")
    except Exception as e:
        print(f"   エラー: 画像を読み込めませんでした: {e}")
        return False
    
    # OCR実行
    print(f"\n3. OCRを実行中 (言語: {lang})...")
    try:
        text_blocks, img_size = perform_ocr(image_path, lang)
        
        if not text_blocks:
            print("   警告: テキストが抽出されませんでした")
            print("   画像が不鮮明か、テキストが含まれていない可能性があります")
            return False
        
        print(f"   抽出されたテキストブロック数: {len(text_blocks)}")
        
        # 信頼度の統計
        confidences = [block['conf'] for block in text_blocks if block['conf'] > 0]
        if confidences:
            avg_conf = sum(confidences) / len(confidences)
            min_conf = min(confidences)
            max_conf = max(confidences)
            print(f"   平均信頼度: {avg_conf:.1f}%")
            print(f"   最小信頼度: {min_conf:.1f}%")
            print(f"   最大信頼度: {max_conf:.1f}%")
        
        # 抽出されたテキストを表示
        if show_text:
            print("\n4. 抽出されたテキスト:")
            print("-" * 60)
            full_text = ""
            for i, block in enumerate(text_blocks[:20], 1):  # 最初の20ブロックのみ表示
                if block['conf'] > 30:  # 信頼度が低いものは除外
                    print(f"   [{i}] {block['text']} (信頼度: {block['conf']:.1f}%)")
                    full_text += block['text'] + " "
            
            if len(text_blocks) > 20:
                print(f"   ... 他 {len(text_blocks) - 20} ブロック")
            
            print("-" * 60)
            print(f"\n   全テキスト (最初の500文字):")
            print(f"   {full_text[:500]}...")
        
        print("\n[成功] OCRテスト成功！")
        return True
        
    except Exception as e:
        print(f"   エラー: OCRの実行に失敗しました: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """メイン関数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="OCR機能のテストスクリプト")
    parser.add_argument("image", nargs="?", help="テストする画像ファイルのパス")
    parser.add_argument("--lang", type=str, default="jpn+eng", help="OCR言語コード")
    parser.add_argument("--no-text", action="store_true", help="抽出されたテキストを表示しない")
    
    args = parser.parse_args()
    
    # 画像パスが指定されていない場合、captured_pages_tempフォルダから最初の画像を探す
    if not args.image:
        temp_dir = os.path.join(os.getcwd(), "captured_pages_temp")
        if os.path.exists(temp_dir):
            jpg_files = [f for f in os.listdir(temp_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            if jpg_files:
                args.image = os.path.join(temp_dir, sorted(jpg_files)[0])
                print(f"画像パスが指定されていないため、最初に見つかった画像を使用します:")
                print(f"  {args.image}\n")
            else:
                print("エラー: テストする画像ファイルを指定してください")
                print("使用方法: python test_ocr.py <画像ファイルのパス>")
                print("または: captured_pages_tempフォルダに画像ファイルを配置してください")
                return
        else:
            print("エラー: テストする画像ファイルを指定してください")
            print("使用方法: python test_ocr.py <画像ファイルのパス>")
            return
    
    # OCRテスト実行
    success = test_ocr_on_image(args.image, args.lang, show_text=not args.no_text)
    
    if success:
        print("\n" + "=" * 60)
        print("次のステップ:")
        print("1. 実際のPDF生成でOCRを使用: python kindle_capture.py --ocr")
        print("2. 生成されたPDFを開いて、Ctrl+Fで検索機能を試してください")
        print("3. PDF内のテキストが検索できれば、OCRは正しく動作しています")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("OCRテストに失敗しました。")
        print("Tesseract OCRと日本語データが正しくインストールされているか確認してください。")
        print("=" * 60)
        sys.exit(1)

if __name__ == "__main__":
    main()

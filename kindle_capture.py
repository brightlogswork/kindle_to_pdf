import pyautogui
import time
import os
import argparse
from PIL import Image
import img2pdf
from datetime import datetime
import pytesseract
from pypdf import PdfWriter, PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.utils import ImageReader
from io import BytesIO
import tempfile
import subprocess
import sys
from pdf2image import convert_from_path

# Auto-detect Tesseract installation path on Windows
def setup_tesseract_path():
    """Automatically detect and set Tesseract path on Windows."""
    if sys.platform == 'win32':
        common_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        ]
        for path in common_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                return path
    return None

# Setup Tesseract path on import
setup_tesseract_path()

def check_tesseract_languages():
    """
    Check which Tesseract languages are available.
    Returns a list of available language codes.
    """
    try:
        result = pytesseract.get_languages(config='')
        return result
    except Exception as e:
        print(f"Warning: Could not check Tesseract languages: {e}")
        return []

def check_language_available(lang_code):
    """
    Check if the specified language(s) are available.
    
    Args:
        lang_code: Language code (e.g., 'jpn', 'eng', 'jpn+eng')
    
    Returns:
        Tuple of (is_available, missing_languages)
    """
    available_langs = check_tesseract_languages()
    if not available_langs:
        return False, []
    
    # Split language codes (e.g., 'jpn+eng' -> ['jpn', 'eng'])
    required_langs = lang_code.split('+')
    missing = [lang for lang in required_langs if lang not in available_langs]
    
    return len(missing) == 0, missing

def perform_ocr(image_path, lang='jpn+eng'):
    """
    Perform OCR on an image and return the extracted text with bounding boxes.
    
    Args:
        image_path: Path to the image file
        lang: Language code for OCR (default: 'jpn+eng' for Japanese and English)
    
    Returns:
        List of dictionaries containing text and bounding box information
    """
    try:
        image = Image.open(image_path)
        
        # Get OCR data with bounding boxes
        ocr_data = pytesseract.image_to_data(image, lang=lang, output_type=pytesseract.Output.DICT)
        
        # Extract text with positions
        text_blocks = []
        n_boxes = len(ocr_data['text'])
        for i in range(n_boxes):
            text = ocr_data['text'][i].strip()
            if text:  # Only include non-empty text
                text_blocks.append({
                    'text': text,
                    'left': ocr_data['left'][i],
                    'top': ocr_data['top'][i],
                    'width': ocr_data['width'][i],
                    'height': ocr_data['height'][i],
                    'conf': ocr_data['conf'][i]
                })
        
        return text_blocks, image.size
    except Exception as e:
        print(f"OCR error for {image_path}: {e}")
        return [], None

def create_pdf_with_ocr(image_paths, output_pdf_path, lang='jpn+eng'):
    """
    Create a PDF from images with OCR text layer embedded.
    
    Args:
        image_paths: List of image file paths
        output_pdf_path: Output PDF file path
        lang: Language code for OCR
    """
    # Check if required languages are available
    is_available, missing = check_language_available(lang)
    if not is_available:
        print(f"\n警告: 以下の言語データが見つかりません: {', '.join(missing)}")
        print("OCRの精度が低下する可能性があります。")
        print("\n日本語データをインストールする方法:")
        print("1. 以下のURLから日本語データファイルをダウンロード:")
        print("   https://github.com/tesseract-ocr/tessdata/raw/main/jpn.traineddata")
        print("2. Tesseractのインストールフォルダ内の 'tessdata' フォルダに配置")
        print("   (通常は C:\\Program Files\\Tesseract-OCR\\tessdata\\)")
        print("3. 英語のみで続行する場合は --ocr-lang eng を使用してください")
        print("\n続行しますか? (y/n): ", end='')
        
        # For non-interactive mode, continue with warning
        try:
            response = input().strip().lower()
            if response != 'y':
                print("OCR処理をスキップします。")
                # Fallback to regular PDF
                create_pdf_from_images(image_paths, output_pdf_path, use_ocr=False)
                return
        except:
            # If input is not available, continue with warning
            print("(自動的に続行します)")
    
    print(f"Generating PDF with OCR: {output_pdf_path}...")
    print("This may take a while depending on the number of pages...")
    
    # Show OCR statistics
    total_text_blocks = 0
    
    try:
        # First, create a base PDF from images using img2pdf
        temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        temp_pdf.close()
        
        with open(temp_pdf.name, "wb") as f:
            f.write(img2pdf.convert(image_paths))
        
        # Now add OCR text layer
        pdf_writer = PdfWriter()
        pdf_reader = PdfReader(temp_pdf.name)
        
        for page_num, (image_path, page) in enumerate(zip(image_paths, pdf_reader.pages)):
            print(f"Processing OCR for page {page_num + 1}/{len(image_paths)}...")
            
            # Perform OCR
            text_blocks, img_size = perform_ocr(image_path, lang)
            total_text_blocks += len(text_blocks)
            
            if text_blocks and img_size:
                # Create a text layer PDF
                text_pdf_buffer = BytesIO()
                img_width, img_height = img_size
                
                # Get page dimensions from the original PDF
                page_width = float(page.mediabox.width)
                page_height = float(page.mediabox.height)
                
                # Calculate scaling factors
                scale_x = page_width / img_width
                scale_y = page_height / img_height
                
                # Create text layer
                text_canvas = canvas.Canvas(text_pdf_buffer, pagesize=(page_width, page_height))
                
                for block in text_blocks:
                    # Skip low confidence text
                    if block['conf'] < 30:
                        continue
                    
                    # Scale coordinates to match PDF page size
                    x = block['left'] * scale_x
                    y = page_height - (block['top'] + block['height']) * scale_y
                    width = block['width'] * scale_x
                    height = block['height'] * scale_y
                    
                    # Add invisible text (white text on white background, or transparent)
                    text_canvas.setFillColorRGB(1, 1, 1)  # White color
                    text_canvas.setFillAlpha(0.01)  # Almost transparent
                    text_canvas.setFont("Helvetica", max(8, height * 0.8))
                    text_canvas.drawString(x, y, block['text'])
                
                text_canvas.save()
                
                # Merge text layer with image page
                text_pdf_buffer.seek(0)
                text_pdf_reader = PdfReader(text_pdf_buffer)
                text_page = text_pdf_reader.pages[0]
                
                # Merge pages
                page.merge_page(text_page)
            
            pdf_writer.add_page(page)
        
        # Write final PDF
        with open(output_pdf_path, "wb") as output_file:
            pdf_writer.write(output_file)
        
        # Cleanup
        os.unlink(temp_pdf.name)
        
        print(f"\nPDF generation with OCR successful!")
        print(f"Total text blocks extracted: {total_text_blocks}")
        print(f"Average text blocks per page: {total_text_blocks / len(image_paths):.1f}")
        print("\n検索機能の確認方法:")
        print("1. 生成されたPDFを開く")
        print("2. Ctrl+F (または Cmd+F) で検索ダイアログを開く")
        print("3. PDF内のテキストを検索してみてください")
        print("   検索できれば、OCRは正しく動作しています！")
        
    except Exception as e:
        print(f"Error generating PDF with OCR: {e}")
        # Fallback to regular PDF creation
        print("Falling back to regular PDF creation without OCR...")
        with open(output_pdf_path, "wb") as f:
            f.write(img2pdf.convert(image_paths))

def find_poppler_path():
    """
    Try to find poppler installation path.
    Returns the path if found, None otherwise.
    """
    # Check environment variable
    poppler_path = os.environ.get('POPPLER_PATH')
    if poppler_path and os.path.exists(poppler_path):
        return poppler_path
    
    # Check common installation paths
    common_paths = [
        r'C:\poppler\bin',
        r'C:\Program Files\poppler\bin',
        r'C:\Program Files (x86)\poppler\bin',
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            return path
    
    # Try to find in PATH
    try:
        result = subprocess.run(['pdftoppm', '-h'], 
                              capture_output=True, 
                              text=True,
                              timeout=5)
        if result.returncode == 0 or 'pdftoppm' in result.stderr.lower():
            # poppler is in PATH
            return None  # None means use system PATH
    except:
        pass
    
    return None

def add_ocr_to_existing_pdf(input_pdf_path, output_pdf_path, lang='jpn+eng', dpi=200):
    """
    Add OCR text layer to an existing PDF file.
    
    Args:
        input_pdf_path: Path to the input PDF file
        output_pdf_path: Path to the output PDF file (with OCR)
        lang: Language code for OCR
        dpi: DPI for image extraction (higher = better quality but slower)
    """
    print(f"Adding OCR to existing PDF: {input_pdf_path}")
    print(f"Output will be saved to: {output_pdf_path}")
    
    # Check poppler installation
    poppler_path = find_poppler_path()
    if poppler_path is None:
        # Check if poppler is in PATH
        try:
            result = subprocess.run(['pdftoppm', '-h'], 
                                  capture_output=True, 
                                  text=True,
                                  timeout=5)
            if result.returncode != 0 and 'pdftoppm' not in result.stderr.lower():
                raise FileNotFoundError
        except:
            print("\n" + "=" * 60)
            print("エラー: popplerが見つかりません")
            print("=" * 60)
            print("\n既存のPDFにOCRを追加するには、popplerが必要です。")
            print("\nインストール方法:")
            print("1. 以下のファイルを参照してください:")
            print("   POPPLER_INSTALL_GUIDE.md")
            print("\n2. または、以下のURLからダウンロード:")
            print("   https://github.com/oschwartz10612/poppler-windows/releases/")
            print("\n3. ダウンロード後:")
            print("   - zipファイルを解凍")
            print("   - binフォルダのパスを環境変数PATHに追加")
            print("   - 詳細は POPPLER_INSTALL_GUIDE.md を参照")
            print("=" * 60)
            return False
    
    # Check if required languages are available
    is_available, missing = check_language_available(lang)
    if not is_available:
        print(f"\n警告: 以下の言語データが見つかりません: {', '.join(missing)}")
        print("OCRの精度が低下する可能性があります。")
        print("\n続行しますか? (y/n): ", end='')
        try:
            response = input().strip().lower()
            if response != 'y':
                print("OCR処理をキャンセルしました。")
                return False
        except:
            print("(自動的に続行します)")
    
    try:
        # Extract images from PDF
        print(f"\nExtracting images from PDF (DPI: {dpi})...")
        print("This may take a while depending on the number of pages...")
        
        # Set poppler path if found
        if poppler_path:
            images = convert_from_path(input_pdf_path, dpi=dpi, poppler_path=poppler_path)
        else:
            images = convert_from_path(input_pdf_path, dpi=dpi)
        print(f"Extracted {len(images)} pages from PDF")
        
        # Save images temporarily
        temp_dir = tempfile.mkdtemp()
        temp_image_paths = []
        
        for i, image in enumerate(images):
            temp_path = os.path.join(temp_dir, f"page_{i+1:04d}.jpg")
            image.save(temp_path, "JPEG", quality=95)
            temp_image_paths.append(temp_path)
        
        # Read the original PDF
        pdf_reader = PdfReader(input_pdf_path)
        pdf_writer = PdfWriter()
        
        total_text_blocks = 0
        
        # Process each page
        for page_num, (image_path, page) in enumerate(zip(temp_image_paths, pdf_reader.pages)):
            print(f"Processing OCR for page {page_num + 1}/{len(temp_image_paths)}...")
            
            # Perform OCR
            text_blocks, img_size = perform_ocr(image_path, lang)
            total_text_blocks += len(text_blocks)
            
            if text_blocks and img_size:
                # Create a text layer PDF
                text_pdf_buffer = BytesIO()
                img_width, img_height = img_size
                
                # Get page dimensions from the original PDF
                page_width = float(page.mediabox.width)
                page_height = float(page.mediabox.height)
                
                # Calculate scaling factors
                scale_x = page_width / img_width
                scale_y = page_height / img_height
                
                # Create text layer
                text_canvas = canvas.Canvas(text_pdf_buffer, pagesize=(page_width, page_height))
                
                for block in text_blocks:
                    # Skip low confidence text
                    if block['conf'] < 30:
                        continue
                    
                    # Scale coordinates to match PDF page size
                    x = block['left'] * scale_x
                    y = page_height - (block['top'] + block['height']) * scale_y
                    width = block['width'] * scale_x
                    height = block['height'] * scale_y
                    
                    # Add invisible text (white text on white background, or transparent)
                    text_canvas.setFillColorRGB(1, 1, 1)  # White color
                    text_canvas.setFillAlpha(0.01)  # Almost transparent
                    text_canvas.setFont("Helvetica", max(8, height * 0.8))
                    text_canvas.drawString(x, y, block['text'])
                
                text_canvas.save()
                
                # Merge text layer with original page
                text_pdf_buffer.seek(0)
                text_pdf_reader = PdfReader(text_pdf_buffer)
                text_page = text_pdf_reader.pages[0]
                
                # Merge pages
                page.merge_page(text_page)
            
            pdf_writer.add_page(page)
        
        # Write final PDF
        print(f"\nWriting PDF with OCR text layer...")
        with open(output_pdf_path, "wb") as output_file:
            pdf_writer.write(output_file)
        
        # Cleanup temporary files
        import shutil
        shutil.rmtree(temp_dir)
        
        print(f"\n[成功] OCR追加が完了しました！")
        print(f"Total text blocks extracted: {total_text_blocks}")
        print(f"Average text blocks per page: {total_text_blocks / len(temp_image_paths):.1f}")
        print("\n検索機能の確認方法:")
        print("1. 生成されたPDFを開く")
        print("2. Ctrl+F (または Cmd+F) で検索ダイアログを開く")
        print("3. PDF内のテキストを検索してみてください")
        print("   検索できれば、OCRは正しく動作しています！")
        
        return True
        
    except Exception as e:
        print(f"エラー: OCR追加に失敗しました: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_pdf_from_images(image_paths, output_pdf_path, use_ocr=False, ocr_lang='jpn+eng'):
    """
    Create PDF from images, optionally with OCR text layer.
    
    Args:
        image_paths: List of image file paths
        output_pdf_path: Output PDF file path
        use_ocr: Whether to add OCR text layer
        ocr_lang: Language code for OCR
    """
    if use_ocr:
        create_pdf_with_ocr(image_paths, output_pdf_path, ocr_lang)
    else:
        print(f"Generating PDF: {output_pdf_path}...")
        try:
            with open(output_pdf_path, "wb") as f:
                f.write(img2pdf.convert(image_paths))
            print("PDF generation successful!")
        except Exception as e:
            print(f"Error generating PDF: {e}")

from PIL import Image, ImageChops
import math
import operator
from functools import reduce

def rmsdiff(im1, im2):
    "Calculate the root-mean-square difference between two images"
    # Ensure images are same mode and size
    if im1.mode != im2.mode or im1.size != im2.size:
        return 1000.0 # Return large difference if dimensions mismatch
        
    h = ImageChops.difference(im1, im2).histogram()
    return math.sqrt(reduce(operator.add,
        map(lambda h, i: h*(i**2), h, range(256))
    ) / (float(im1.size[0]) * im1.size[1]))

def capture_pages(max_pages, output_dir, start_delay=5, turn_delay=2.0):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    print(f"Preparation time: {start_delay} seconds.")
    print("Please focus the Kindle window and move the mouse to the corner.")
    print("Capturing will start soon... (Press Ctrl+C in terminal to stop manually)")
    
    time.sleep(start_delay)
    
    screenshot_paths = []
    previous_image = None
    
    try:
        # Use a large number if max_pages is generic, but allow loop to break
        for i in range(max_pages):
            print(f"Capturing page {i+1}...")
            
            # Take screenshot
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"page_{i+1:04d}_{timestamp}.jpg"
            filepath = os.path.join(output_dir, filename)
            
            # Capture
            screenshot = pyautogui.screenshot()
            screenshot = screenshot.convert("RGB")
            
            # Check for duplicate (End of book detection)
            if previous_image is not None:
                diff = rmsdiff(screenshot, previous_image)
                # If difference is very small, we assume page didn't turn
                if diff < 5.0:  # Threshold for "identical"
                    print("Page content is identical to previous page. Reached end of book?")
                    print(f"Stopping capture. (Difference score: {diff:.2f})")
                    break
            
            # Save current
            screenshot.save(filepath, "JPEG", quality=90)
            screenshot_paths.append(filepath)
            previous_image = screenshot
            
            # Turn page (Modified to LEFT for Japanese books/reversed logic)
            pyautogui.press('left')
            
            # Wait for animation
            time.sleep(turn_delay)
            
    except KeyboardInterrupt:
        print("\nCapture interrupted by user.")
    
    return screenshot_paths

def sanitize_filename(filename):
    # Remove invalid characters for Windows filenames
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename

import tkinter as tk
from tkinter import simpledialog, messagebox

def get_title_via_gui():
    """Opens a popup window to get the book title."""
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    
    # Bring dialog to front (might need focus force on some systems)
    root.attributes('-topmost', True)
    
    title = simpledialog.askstring("PDF Creation", "Enter the PDF filename (without extension):\n(Leave empty for timestamp)", parent=root)
    
    root.destroy()
    return title

def main():
    parser = argparse.ArgumentParser(description="Kindle Cloud Reader to PDF Automation")
    parser.add_argument("--pages", type=int, default=1000, help="Maximum number of pages to capture (stops if duplicate detected)")
    parser.add_argument("--output", type=str, help="Output PDF filename (optional, overrides interactive input)")
    parser.add_argument("--delay", type=float, default=2.0, help="Delay between page turns (seconds)")
    parser.add_argument("--start_delay", type=float, default=5.0, help="Delay before starting (seconds)")
    parser.add_argument("--ocr", action="store_true", help="Enable OCR to make PDF searchable (slower but adds text layer)")
    parser.add_argument("--ocr-lang", type=str, default="jpn+eng", help="OCR language code (default: jpn+eng for Japanese and English)")
    parser.add_argument("--add-ocr-to-pdf", type=str, metavar="PDF_FILE", help="Add OCR text layer to an existing PDF file")
    parser.add_argument("--ocr-dpi", type=int, default=200, help="DPI for PDF image extraction (default: 200, higher = better quality but slower)")
    parser.add_argument("--poppler-path", type=str, help="Path to poppler bin folder (if not in PATH)")
    
    args = parser.parse_args()
    
    # Handle existing PDF OCR addition
    if args.add_ocr_to_pdf:
        if not os.path.exists(args.add_ocr_to_pdf):
            print(f"エラー: 指定されたPDFファイルが見つかりません: {args.add_ocr_to_pdf}")
            return
        
        # Determine output filename
        if args.output:
            output_filename = args.output
        else:
            # Generate output filename by adding _ocr suffix
            base_name = os.path.splitext(args.add_ocr_to_pdf)[0]
            output_filename = f"{base_name}_ocr.pdf"
        
        print(f"既存のPDFにOCRを追加します:")
        print(f"  入力: {args.add_ocr_to_pdf}")
        print(f"  出力: {output_filename}")
        print()
        
        # Check OCR language availability
        print("Checking Tesseract OCR language support...")
        available_langs = check_tesseract_languages()
        if available_langs:
            print(f"Available languages: {', '.join(available_langs)}")
        else:
            print("Warning: Could not detect Tesseract languages. Make sure Tesseract OCR is installed.")
        
        is_available, missing = check_language_available(args.ocr_lang)
        if not is_available:
            print(f"\n注意: 指定された言語データ ({args.ocr_lang}) の一部が見つかりません。")
            print(f"不足している言語: {', '.join(missing)}")
        
        # Override poppler path if specified
        if args.poppler_path:
            os.environ['POPPLER_PATH'] = args.poppler_path
        
        # Add OCR to existing PDF
        success = add_ocr_to_existing_pdf(args.add_ocr_to_pdf, output_filename, args.ocr_lang, args.ocr_dpi)
        
        if success:
            print(f"\n完了！OCR付きPDFが保存されました: {output_filename}")
        else:
            print("\nエラー: OCR追加に失敗しました。")
        
        return
    
    # Check OCR language availability if OCR is enabled
    if args.ocr:
        print("Checking Tesseract OCR language support...")
        available_langs = check_tesseract_languages()
        if available_langs:
            print(f"Available languages: {', '.join(available_langs)}")
        else:
            print("Warning: Could not detect Tesseract languages. Make sure Tesseract OCR is installed.")
        
        is_available, missing = check_language_available(args.ocr_lang)
        if not is_available:
            print(f"\n注意: 指定された言語データ ({args.ocr_lang}) の一部が見つかりません。")
            print(f"不足している言語: {', '.join(missing)}")
            print("\n日本語データを後からインストールする方法:")
            print("=" * 60)
            print("1. 以下のURLから日本語データファイルをダウンロード:")
            print("   https://github.com/tesseract-ocr/tessdata/raw/main/jpn.traineddata")
            print("\n2. Tesseractのインストールフォルダを確認:")
            try:
                tesseract_cmd = pytesseract.pytesseract.tesseract_cmd
                if tesseract_cmd:
                    tesseract_dir = os.path.dirname(tesseract_cmd)
                    tessdata_dir = os.path.join(tesseract_dir, 'tessdata')
                    print(f"   Tesseractパス: {tesseract_dir}")
                    print(f"   tessdataフォルダ: {tesseract_dir}\\tessdata")
                    print(f"   → ここに jpn.traineddata を配置してください")
            except:
                print("   (通常は C:\\Program Files\\Tesseract-OCR\\tessdata\\)")
            print("\n3. ダウンロードした jpn.traineddata を tessdata フォルダにコピー")
            print("=" * 60)
            print()
    
    # Determine output filename
    if args.output:
        output_filename = args.output
    else:
        # GUI Interactive input
        user_title = get_title_via_gui()
        
        # If user clicked Cancel (None), we should probably exit
        if user_title is None:
            print("Operation cancelled by user.")
            return

        user_title = user_title.strip()
        
        if user_title:
            safe_title = sanitize_filename(user_title)
            output_filename = f"{safe_title}.pdf"
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"kindle_book_{timestamp}.pdf"
            
    # Create a temporary directory for images
    temp_dir = os.path.join(os.getcwd(), "captured_pages_temp")
    
    try:
        images = capture_pages(args.pages, temp_dir, args.start_delay, args.delay)
        
        if images:
            create_pdf_from_images(images, output_filename, use_ocr=args.ocr, ocr_lang=args.ocr_lang)
            print(f"Done! Saved to {output_filename}")
            
            # Use a popup to notify completion as well
            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            messagebox.showinfo("Success", f"PDF created successfully!\n{output_filename}")
            root.destroy()
            
            # Cleanup option could go here
            print(f"Raw images are preserved in {temp_dir}")
        else:
            print("No images were captured.")
            
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        # Error popup
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
        root.destroy()

if __name__ == "__main__":
    main()

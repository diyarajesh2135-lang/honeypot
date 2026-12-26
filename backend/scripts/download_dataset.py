"""Dataset downloader for CICIDS2017 MachineLearningCSV.zip."""

import sys
import time
import zipfile
import urllib.request
from pathlib import Path

DATA_URL = "https://huggingface.co/datasets/bencorn/CICIDS2017/resolve/main/csvs/MachineLearningCSV.zip"
TARGET_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
TARGET_ZIP = TARGET_DIR / "MachineLearningCSV.zip"


def download_progress_hook(count, block_size, total_size):
    """Logs download progress every 10% or 10MB."""
    global last_log_time, last_percent
    current_time = time.time()
    if total_size > 0:
        downloaded = count * block_size
        percent = int(downloaded * 100 / total_size)
        if percent != last_percent and (percent % 10 == 0 or current_time - last_log_time > 5):
            print(f"Downloading CICIDS2017: {percent}% ({downloaded // (1024*1024)}MB / {total_size // (1024*1024)}MB)")
            last_percent = percent
            last_log_time = current_time


last_log_time = 0
last_percent = -1


def download_and_extract():
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    
    # Check if CSV files already exist
    existing_csvs = list(TARGET_DIR.glob("*.csv")) + list(TARGET_DIR.glob("**/*.csv"))
    if existing_csvs:
        print(f"Found {len(existing_csvs)} existing CSV files in {TARGET_DIR}. Skipping download.")
        return True

    print(f"Initiating download of MachineLearningCSV.zip (~225 MB) from:\n{DATA_URL}")
    print(f"Destination: {TARGET_ZIP}")
    
    try:
        req = urllib.request.Request(
            DATA_URL,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        )
        with urllib.request.urlopen(req, timeout=60) as response, open(TARGET_ZIP, "wb") as out_file:
            total_size = int(response.headers.get("Content-Length", 0))
            downloaded = 0
            block_size = 1024 * 1024  # 1 MB blocks
            last_print = 0
            
            while True:
                chunk = response.read(block_size)
                if not chunk:
                    break
                out_file.write(chunk)
                downloaded += len(chunk)
                
                pct = int(downloaded * 100 / total_size) if total_size else 0
                if pct // 10 > last_print:
                    last_print = pct // 10
                    print(f"Downloaded: {pct}% ({downloaded // (1024*1024)}MB / {total_size // (1024*1024)}MB)")
                    
        print("Download complete. Extracting archive...")
        with zipfile.ZipFile(TARGET_ZIP, 'r') as zip_ref:
            zip_ref.extractall(TARGET_DIR)
        print("Extraction complete. Extracted files:")
        for f in TARGET_DIR.rglob("*.csv"):
            print(f" - {f.name} ({f.stat().st_size // (1024*1024)} MB)")
        return True
    except Exception as exc:
        print(f"Error during dataset download/extraction: {exc}", file=sys.stderr)
        return False


if __name__ == "__main__":
    success = download_and_extract()
    sys.exit(0 if success else 1)

import os
import argparse
import logging
from pathlib import Path
from typing import Set

# 設定日誌記錄器
logging.basicConfig(
    level=logging.INFO,
    format="[%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# 預設忽略目錄
DEFAULT_IGNORE_DIRS = {
    '.git', '__pycache__', 'node_modules', 'venv', 
    'dist', 'build', '.idea', '.vscode'
}

def is_text_file(filepath: Path) -> bool:
    """
    嘗試以 UTF-8 讀取檔案前 1024 bytes，判定是否為純文字檔。
    避免讀取到二進位檔案 (Binary) 導致解碼錯誤。
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            f.read(1024)
        return True
    except (UnicodeDecodeError, OSError):
        return False

def merge_project_files(target_dir: Path, output_filepath: Path, ignore_dirs: Set[str]) -> None:
    """
    遍歷指定目錄，過濾系統或編譯資料夾後，將所有純文字檔合併為單一檔案。
    """
    target_dir = target_dir.resolve()
    output_filepath = output_filepath.resolve()
    
    # 若輸出檔案已存在且位於掃描目錄中，將其加入忽略名單以防無限迴圈
    output_filename = output_filepath.name
    
    try:
        with open(output_filepath, 'w', encoding='utf-8') as outfile:
            # 寫入專案結構樹狀圖標頭
            outfile.write(f"=== PROJECT STRUCTURE ROOT: {target_dir.name} ===\n\n")
            
            for root, dirs, files in os.walk(target_dir):
                # 動態修改 dirs 列表，防止 os.walk 進入需要忽略的目錄
                dirs[:] = [d for d in dirs if d not in ignore_dirs]
                
                current_root = Path(root)
                
                for file in files:
                    # 防呆機制：跳過輸出檔案本身
                    if file == output_filename:
                        continue
                        
                    file_path = current_root / file
                    
                    if is_text_file(file_path):
                        relative_path = file_path.relative_to(target_dir)
                        
                        # 寫入檔案分隔標記
                        outfile.write(f"\n{'=' * 60}\n")
                        outfile.write(f"FILE_PATH: {relative_path}\n")
                        outfile.write(f"{'=' * 60}\n\n")
                        
                        try:
                            with open(file_path, 'r', encoding='utf-8', errors='ignore') as infile:
                                outfile.write(infile.read() + "\n")
                        except Exception as e:
                            logger.error("讀取檔案失敗 [%s]: %s", relative_path, e)
                            outfile.write(f"[Error reading file: {e}]\n")
                            
        file_size_kb = output_filepath.stat().st_size / 1024
        logger.info("合併完成！檔案已儲存至: %s", output_filepath)
        logger.info("輸出檔案大小: %.2f KB", file_size_kb)

    except IOError as e:
        logger.error("無法寫入輸出檔案: %s", e)

def main() -> None:
    # 建立 CLI 參數解析器
    parser = argparse.ArgumentParser(
        description="專案原始碼合併工具 (Project Context Merger) - 將目錄下的純文字檔合併為單一文件，便於提供給 LLM 作為上下文。"
    )
    parser.add_argument(
        "-d", "--dir",
        type=str,
        default=".",
        help="要掃描的目標目錄路徑 (預設為當前目錄)"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default="project_context_merged.txt",
        help="合併後的輸出檔案名稱 (預設為 project_context_merged.txt)"
    )
    parser.add_argument(
        "-i", "--ignore",
        nargs="+",
        default=[],
        help="額外要忽略的目錄名稱 (以空白分隔)"
    )
    
    args = parser.parse_args()
    
    target_dir = Path(args.dir)
    output_filepath = Path(args.output)
    
    # 合併預設忽略清單與使用者自訂忽略清單
    final_ignore_dirs = DEFAULT_IGNORE_DIRS.union(set(args.ignore))
    
    if not target_dir.is_dir():
        logger.error("找不到目標目錄或路徑無效: %s", target_dir)
        return
        
    logger.info("開始掃描目錄: %s", target_dir.resolve())
    merge_project_files(target_dir, output_filepath, final_ignore_dirs)

if __name__ == "__main__":
    main()
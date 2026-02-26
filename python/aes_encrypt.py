import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from Crypto.Random import get_random_bytes

# --- 設定區 ---
ENCRYPT_IN_DIR = 'encrypt_input'
AES_OUT_DIR = 'aes_files'
KEY_DIR = 'keys'

def setup():
    os.makedirs(ENCRYPT_IN_DIR, exist_ok=True)
    os.makedirs(AES_OUT_DIR, exist_ok=True)
    os.makedirs(KEY_DIR, exist_ok=True)

def encrypt_files():
    files_found = False
    
    for filename in os.listdir(ENCRYPT_IN_DIR):
        filepath = os.path.join(ENCRYPT_IN_DIR, filename)
        
        if not os.path.isfile(filepath) or filename.endswith('.aes'):
            continue
            
        files_found = True
        
        base, ext = os.path.splitext(filename)
        counter = 1
        target_filename = filename
        out_aes_path = os.path.join(AES_OUT_DIR, target_filename + '.aes')
        out_key_path = os.path.join(KEY_DIR, target_filename + '.key')
        
        while os.path.exists(out_aes_path) or os.path.exists(out_key_path):
            target_filename = f"{base}({counter}){ext}"
            out_aes_path = os.path.join(AES_OUT_DIR, target_filename + '.aes')
            out_key_path = os.path.join(KEY_DIR, target_filename + '.key')
            counter += 1

        key = get_random_bytes(16)
        with open(out_key_path, 'wb') as f:
            f.write(key)

        with open(filepath, 'rb') as f:
            file_data = f.read()

        cipher = AES.new(key, AES.MODE_CBC)
        encrypted_data = cipher.encrypt(pad(file_data, AES.block_size))

        with open(out_aes_path, 'wb') as f:
            f.write(cipher.iv + encrypted_data)
            
        print(f"[INFO] 加密成功: {filename}")
        print(f"       ├── 輸出檔案: {AES_OUT_DIR}/{os.path.basename(out_aes_path)}")
        print(f"       └── 專屬金鑰: {KEY_DIR}/{os.path.basename(out_key_path)}")

    if not files_found:
        print(f"[WARN] {ENCRYPT_IN_DIR} 資料夾裡面沒有可以加密的檔案。")

if __name__ == '__main__':
    setup()
    print("=" * 50)
    print(" AES 檔案加密管線 (Encryption Pipeline)")
    print("=" * 50)
    encrypt_files()
    print("-" * 50)
    print("[INFO] 加密流程結束。")
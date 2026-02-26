import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

# --- 設定區 ---
AES_OUT_DIR = 'aes_files'
DECRYPT_OUT_DIR = 'decrypt_output'
KEY_DIR = 'keys'

def setup():
    os.makedirs(AES_OUT_DIR, exist_ok=True)
    os.makedirs(DECRYPT_OUT_DIR, exist_ok=True)
    os.makedirs(KEY_DIR, exist_ok=True)

def get_unique_filepath(directory, filename):
    base, ext = os.path.splitext(filename)
    counter = 1
    out_filepath = os.path.join(directory, filename)
    
    while os.path.exists(out_filepath):
        new_filename = f"{base}({counter}){ext}"
        out_filepath = os.path.join(directory, new_filename)
        counter += 1
        
    return out_filepath

def decrypt_files():
    files_found = False
    
    for filename in os.listdir(AES_OUT_DIR):
        if not filename.endswith('.aes'):
            continue
            
        files_found = True
        aes_filepath = os.path.join(AES_OUT_DIR, filename)
        
        orig_filename = filename[:-4]
        key_filename = orig_filename + '.key'
        key_filepath = os.path.join(KEY_DIR, key_filename)

        if not os.path.exists(key_filepath):
            print(f"[ERROR] 略過 {filename}: 找不到對應的金鑰 ({KEY_DIR}/{key_filename})")
            continue

        with open(key_filepath, 'rb') as f:
            key = f.read()

        with open(aes_filepath, 'rb') as f:
            iv = f.read(16)
            encrypted_data = f.read()

        try:
            cipher = AES.new(key, AES.MODE_CBC, iv)
            decrypted_data = unpad(cipher.decrypt(encrypted_data), AES.block_size)
            
            out_filepath = get_unique_filepath(DECRYPT_OUT_DIR, orig_filename)
            
            with open(out_filepath, 'wb') as f:
                f.write(decrypted_data)
                
            final_saved_name = os.path.basename(out_filepath)
            print(f"[SUCCESS] 解密成功: {filename} -> {DECRYPT_OUT_DIR}/{final_saved_name}")
        except ValueError:
            print(f"[ERROR] 解密失敗: {filename} (金鑰錯誤或檔案損毀)")

    if not files_found:
        print(f"[WARN] {AES_OUT_DIR} 資料夾裡面沒有找到 .aes 加密檔。")

if __name__ == '__main__':
    setup()
    print("=" * 50)
    print(" AES 檔案解密管線 (Decryption Pipeline)")
    print("=" * 50)
    decrypt_files()
    print("-" * 50)
    print("[INFO] 解密流程結束。")
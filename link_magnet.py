import pyperclip
import time
import os

URLS_FILE = "urls.txt"

def main():
    print("========================================")
    print("      Link Magnet (链接磁铁) 已启动")
    print("========================================")
    print("1. 请保持此窗口开启")
    print("2. 在浏览器中对着链接 -> 右键 -> '复制链接地址'")
    print(f"3. 链接将自动吸入 {URLS_FILE}")
    print("4. 按 Ctrl+C 停止")
    print("----------------------------------------")

    # Load existing URLs to prevent duplicates
    existing_urls = set()
    if os.path.exists(URLS_FILE):
        with open(URLS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                existing_urls.add(line.strip())
    
    print(f"Loaded {len(existing_urls)} existing URLs.")
    
    last_paste = pyperclip.paste()
    
    try:
        while True:
            time.sleep(0.5)
            current_paste = pyperclip.paste()
            
            if current_paste != last_paste:
                last_paste = current_paste
                content = current_paste.strip()
                
                # Simple check if it looks like a URL
                if content.startswith("http://") or content.startswith("https://"):
                    if content in existing_urls:
                        print(f"[Duplicate] {content[:50]}...")
                    else:
                        with open(URLS_FILE, "a", encoding="utf-8") as f:
                            f.write(content + "\n")
                        existing_urls.add(content)
                        print(f"[SAVED] {content[:60]}...")
                else:
                    # Not a URL, ignore
                    pass
                    
    except KeyboardInterrupt:
        print("\nStopping...")

if __name__ == "__main__":
    main()

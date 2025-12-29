import time
import random
from duckduckgo_search import DDGS
from urllib.parse import urlparse
import os

# Configuration
# ==========================================
# [设置代理] 如果你有VPN，请在这里填入本地代理端口
# 常见端口: 7890 (Clash), 10809 (v2ray), etc.
# 如果不需要代理，请设为 None
PROXY = "http://127.0.0.1:7890" 
# 示例: PROXY = "http://127.0.0.1:7890"
# ==========================================

SEARCH_YEARS = [2016, 2019, 2021, 2023]
MEDIA_MAP = {
    "中国妇女报": ["cnwomen.com.cn", "paper.cnwomen.com.cn", "women.org.cn"],
    "人民日报": ["people.com.cn"],
    "四川日报": ["scdaily.cn", "sichuan.scol.com.cn"],
    "南方周末": ["infzm.com"],
    "三联生活周刊": ["lifeweek.com.cn"],
    "河南日报": ["henandaily.cn", "dahe.cn"],
    "钱江晚报": ["qjwb.com.cn", "thehour.cn", "zjol.com.cn"]
}

OUTPUT_FILE = "urls.txt"

def get_ddgs_instance():
    """Returns a DDGS instance with proxy if configured."""
    if PROXY:
        print(f"Using Proxy: {PROXY}")
        return DDGS(proxy=PROXY, timeout=20)
    return DDGS(timeout=20)

def is_valid_domain(url, domains):
    try:
        parsed = urlparse(url)
        netloc = parsed.netloc
        for d in domains:
            if d in netloc:
                return True
    except:
        pass
    return False

def collect_urls():
    found_urls = set()
    
    # Load existing
    try:
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    found_urls.add(line.strip())
    except FileNotFoundError:
        pass

    print(f"Loaded {len(found_urls)} existing URLs.")
    
    try:
        ddgs = get_ddgs_instance()
    except Exception as e:
        print(f"Error initializing search engine: {e}")
        print("Check your proxy settings or network connection.")
        return

    # Google Dorks style advanced queries
    # Format: site:domain (GroupA) (GroupB) (GroupC)
    
    # 困难户名单：这些媒体官网很难搜，我们去澎湃和新浪挖
    SCARCE_MEDIA = ["四川日报", "南方周末", "三联生活周刊", "河南日报", "钱江晚报"]
    
    for media_name, domains in MEDIA_MAP.items():
        print(f"\n--- Searching for {media_name} ---")
        
        queries = []
        
        # 策略分流
        if media_name in SCARCE_MEDIA:
            print(f"  [Mode] Aggregator Search (借力搜: 澎湃/新浪)")
            # 简化查询语法，避免 DuckDuckGo 解析失败
            # 移除复杂的 OR 和括号，直接用空格（默认为 AND）
            queries.extend([
                # 1. 基础组合 (简化版)
                f'site:thepaper.cn {media_name} 农村 直播',
                f'site:news.sina.com.cn {media_name} 农村 直播',
                
                # 2. 妇联组合
                f'site:thepaper.cn {media_name} 妇联 直播',
                f'site:news.sina.com.cn {media_name} 妇联 直播',
                
                # 3. 补充
                f'site:thepaper.cn {media_name} 农妇 带货',
            ])
        else:
            print(f"  [Mode] Official Site Search (官网搜)")
            # 针对每个域名构建高级查询
            for domain in domains:
                # 方案1：简化版精准
                queries.append(f'site:{domain} 农村 直播 妇女')
                
                # 方案2：官方话语体系 (简化)
                queries.append(f'site:{domain} 妇联 直播')
                queries.append(f'site:{domain} 巾帼 电商')
                queries.append(f'site:{domain} 巧娘 直播')

        for query in queries:
            print(f"Query: {query}")
            
            try:
                # 使用代理请求
                results = list(ddgs.text(query, region='cn-zh', max_results=30))
                
                if not results:
                    print("  No results.")
                    continue

                print(f"  Found {len(results)} results.")
                    
                new_count = 0
                for r in results:
                    url = r['href']
                    title = r['title']
                    
                    # Basic validity check
                    if url in found_urls:
                        continue
                    
                    # 简单的扩展名过滤
                    if url.endswith('.pdf') or url.endswith('.doc'):
                        continue

                    found_urls.add(url)
                    new_count += 1
                    
                    # Write immediately
                    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
                        f.write(url + "\n")
                        
                    print(f"    [+] {title[:30]}... ({url})")

                if new_count == 0:
                    print("  (All duplicates or filtered)")
                
                time.sleep(random.uniform(2, 4))
                
            except Exception as e:
                print(f"  Error: {e}")
                # 如果代理不稳定，可能会报错，稍微停顿一下
                time.sleep(3)

    print(f"\nCollection complete. Total URLs: {len(found_urls)}")

if __name__ == "__main__":
    collect_urls()

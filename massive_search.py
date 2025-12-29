from duckduckgo_search import DDGS
import time
import random
import os

# 目标：凑够 100 篇+
# 策略：暴力组合关键词 + 政府网站深挖 + 典型案例搜索

KEYWORDS_IDENTITY = [
    "农村妇女", "乡村女性", "农妇", "留守妇女", "返乡女大学生", 
    "巾帼", "妇联", "巧娘", "宝妈", "村嫂", "第一书记 妇女",
    "村播", "电商带头人", "致富带头人"
]

KEYWORDS_ACTION = [
    "直播带货", "电商直播", "短视频创业", "网红", "直播助农", "网上卖货",
    "云带货", "直播培训", "电商培训"
]

KEYWORDS_TYPE = [
    "典型案例", "先进事迹", "工作动态", "经验做法", "示范基地"
]

KEYWORDS_MEDIA = [
    "人民网", "新华网", "央视网", "中国妇女报", "农民日报", 
    "澎湃新闻", "新浪新闻", "搜狐新闻", "网易新闻",
    "中国农村网", "中国农业新闻网"
]

OUTPUT_FILE = "urls.txt"
TARGET_COUNT = 150 # 提高目标到 150 以确保最后有 100+ 有效的

def load_existing_urls():
    if not os.path.exists(OUTPUT_FILE):
        return set()
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f if line.strip())

def main():
    print("========================================")
    print("      MASSIVE SEARCH V2 (政府/案例深挖版)      ")
    print("========================================")
    
    existing_urls = load_existing_urls()
    print(f"当前已有链接数: {len(existing_urls)}")
    
    ddgs = DDGS()
    
    # 1. 组合关键词搜索
    search_queries = []
    
    # A. 身份 + 动作 (基础)
    for identity in KEYWORDS_IDENTITY[:5]: # 取前几个核心的
        for action in KEYWORDS_ACTION:
            search_queries.append(f'"{identity}" "{action}" 报道')

    # B. 政府/公文模式 (新增! 极其有效)
    # site:gov.cn 农村妇女 直播
    search_queries.append('site:gov.cn "农村妇女" "直播带货"')
    search_queries.append('site:gov.cn "巾帼" "电商直播"')
    search_queries.append('site:gov.cn "妇联" "直播培训"')
    
    # C. 典型案例模式 (新增! 内容质量高)
    for identity in ["农村妇女", "巾帼", "返乡创业"]:
        for type_ in KEYWORDS_TYPE:
            search_queries.append(f'"{identity}" 直播 "{type_}"')

    # D. 媒体 + 动作
    for media in KEYWORDS_MEDIA:
        search_queries.append(f'"{media}" 农村妇女 直播带货')
    
    # Randomize order
    random.shuffle(search_queries)
    
    total_found = 0
    
    for i, query in enumerate(search_queries):
        print(f"\n[{i+1}/{len(search_queries)}] Searching: {query}")
        
        try:
            results = list(ddgs.text(query, region='cn-zh', max_results=25))
            
            if not results:
                print("  No results.")
                continue
                
            new_in_batch = 0
            with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
                for r in results:
                    url = r['href']
                    title = r['title']
                    
                    # Skip garbage
                    if url in existing_urls:
                        continue
                    if any(x in url for x in ['.pdf', '.doc', 'youtube', 'facebook', 'twitter']):
                        continue
                        
                    existing_urls.add(url)
                    f.write(url + "\n")
                    new_in_batch += 1
                    total_found += 1
                    print(f"  [+] {title[:40]}...")
            
            print(f"  Batch added: {new_in_batch} (Total new: {total_found})")
            
            # Check if we reached target (e.g. adding 50 more)
            if total_found >= 60:
                print("\n已新增 60+ 条链接，建议先处理一波！")
                break
                
            time.sleep(random.uniform(2, 5))
            
        except Exception as e:
            print(f"  Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()

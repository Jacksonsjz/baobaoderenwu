from duckduckgo_search import DDGS
import time
import random
import os

OUTPUT_FILE = "urls.txt"
EXISTING_URLS = set()

if os.path.exists(OUTPUT_FILE):
    with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            EXISTING_URLS.add(line.strip())

def save_url(url):
    if url not in EXISTING_URLS:
        with open(OUTPUT_FILE, 'a', encoding='utf-8') as f:
            f.write(url + "\n")
        EXISTING_URLS.add(url)
        return True
    return False

def search_batch():
    ddgs = DDGS()
    
    # 50 distinct queries to ensure diversity
    queries = [
        # Corporate CSR (大厂助农)
        '快手 "幸福乡村带头人" 妇女 直播',
        '抖音 "乡村守护人" 女性 直播',
        '淘宝直播 "村播计划" 妇女 案例',
        '拼多多 "新农人" 妇女 故事',
        '京东 "奔富计划" 农村妇女',
        
        # Specific Industries (细分行业)
        '农村妇女 "手工" 直播带货',
        '乡村女性 "非遗" 直播',
        '女大学生 "返乡" 卖水果 直播',
        '大姐 "土特产" 直播带货',
        '宝妈 "兼职" 直播助农',
        
        # Official Awards/Titles (荣誉称号)
        '"全国三八红旗手" 直播带货',
        '"巾帼建功标兵" 助农直播',
        '"最美乡村教师" 直播带货',
        '"第一书记" 代言 妇女',
        
        # Regional Deep Dive (全省地毯式搜索)
        '四川省妇联 "巾帼" 电商',
        '贵州省妇联 "锦绣计划" 直播',
        '甘肃省妇联 "陇原巧手" 直播',
        '陕西省妇联 "秦女子" 直播',
        '湖南省妇联 "湘妹子" 直播',
        '湖北省妇联 "楚凤" 直播',
        '江西省妇联 "赣鄱" 女性 直播',
        '安徽省妇联 "徽姑娘" 直播',
        '福建省妇联 "闽姊" 直播',
        '广东省妇联 "南粤" 妇女 直播',
        '广西妇联 "金绣球" 直播',
        '云南省妇联 "云岭" 妇女 直播',
        '海南省妇联 "天涯" 女性 直播',
        '山西省妇联 "三晋" 妇女 直播',
        '河北省妇联 "燕赵" 女性 直播',
        '黑龙江省妇联 "龙江" 妇女 直播',
        '吉林省妇联 "吉林" 姐妹 直播',
        '辽宁省妇联 "辽宁" 女性 直播',
        '江苏省妇联 "莫愁" 妇女 直播',
        '浙江省妇联 "伊家" 直播',
        
        # Topics (特殊话题)
        '农村妇女 "短视频" 创业 案例',
        '乡村 "网红" 妇女 现状',
        '县长 直播 妇女 合作',
        '妇联主席 直播带货',
        '农村妇女 数字化就业 直播',
        '残疾妇女 直播带货 励志',
        '"妈妈岗" 直播 灵活就业',
        
        # Media Specific (官方媒体深挖)
        'site:people.com.cn 农村妇女 直播',
        'site:xinhuanet.com 乡村女性 电商',
        'site:chinanews.com 妇女 带货',
        'site:news.cctv.com 农妇 直播',
        'site:cnr.cn 乡村 直播 妇女',
        'site:farmer.com.cn 妇女 直播',
        'site:cyol.com 大学生 村官 直播',
        'site:m.thepaper.cn 农村妇女 直播',
        'site:bjnews.com.cn 乡村 直播'
    ]
    
    total_new = 0
    print(f"Starting Super Search for 50+ new links...")
    print(f"Current database size: {len(EXISTING_URLS)}")
    
    for i, q in enumerate(queries):
        print(f"[{i+1}/{len(queries)}] Searching: {q}")
        try:
            results = list(ddgs.text(q, region='cn-zh', max_results=8))
            count = 0
            for r in results:
                url = r['href']
                title = r['title']
                
                # Basic filter
                if "video" in url or "tieba" in url or "weibo" in url:
                    continue
                if save_url(url):
                    count += 1
                    total_new += 1
                    print(f"  + Added: {title[:30]}...")
            
            print(f"  Found {count} new links. Total new this session: {total_new}")
            
            if total_new >= 70: # Aim high to account for later filtering
                print("\nTarget reached! Stopping search.")
                print(f"Successfully added {total_new} new URLs.")
                return
                
            time.sleep(random.uniform(1.0, 2.0)) # Be polite
            
        except Exception as e:
            print(f"  Error: {e}")
            time.sleep(3)

if __name__ == "__main__":
    search_batch()

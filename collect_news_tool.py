import os
import pandas as pd
from newspaper import Article, Config
import datetime
import re
import time
import random
from urllib.parse import quote

# Configuration
KEYWORDS = ["农村女性", "直播"]
YEARS = [2016, 2019, 2021, 2023]
MEDIA_MAP = {
    "中国妇女报": ["cnwomen.com.cn", "paper.cnwomen.com.cn"],
    "人民日报": ["people.com.cn", "paper.people.com.cn"],
    "四川日报": ["scdaily.cn"],
    "南方周末": ["infzm.com"],
    "三联生活周刊": ["lifeweek.com.cn"],
    "河南日报": ["henandaily.cn", "dahe.cn"],
    "钱江晚报": ["qjwb.com.cn", "thehour.cn", "zjol.com.cn"]
}

OUTPUT_FILE = "rural_women_livestreaming_data.xlsx"
URLS_FILE = "urls.txt"
DASHBOARD_FILE = "search_dashboard.html"

def generate_dashboard():
    """Generates an HTML file with clickable search links."""
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>News Collection Dashboard</title>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 20px; }}
            .media-section {{ margin-bottom: 30px; border: 1px solid #ccc; padding: 15px; border-radius: 5px; }}
            h2 {{ color: #333; }}
            .links {{ display: flex; flex-wrap: wrap; gap: 10px; }}
            .link-btn {{ 
                display: inline-block; padding: 8px 15px; background-color: #007bff; color: white; 
                text-decoration: none; border-radius: 4px; margin-right: 10px; margin-bottom: 10px;
            }}
            .link-btn:hover {{ background-color: #0056b3; }}
            .baidu {{ background-color: #2932e1; }}
            .bing {{ background-color: #00897b; }}
            textarea {{ width: 100%; height: 150px; margin-top: 20px; }}
        </style>
    </head>
    <body>
        <h1>News Collection Tool</h1>
        <p><strong>Instructions:</strong></p>
        <ol>
            <li>Click the search links below for each media and year.</li>
            <li>In the search results, find relevant articles about "Rural Women Livestreaming".</li>
            <li>Copy the URL of the article.</li>
            <li>Paste the URLs into the <code>urls.txt</code> file in this folder (one URL per line).</li>
            <li>Run the script <code>python collect_news_tool.py --process</code> to scrape the data.</li>
        </ol>

        <div id="container">
    """

    for media, domains in MEDIA_MAP.items():
        html_content += f'<div class="media-section"><h2>{media}</h2><div class="links">'
        
        # 针对"内容较少"的媒体，采用特殊策略
        is_scarce_media = media in ["四川日报", "南方周末", "三联生活周刊", "河南日报", "钱江晚报"]
        
        for year in YEARS:
            # 1. 宽泛组合 (最推荐，容易出结果)
            general_query = f'"{media}" 农村 (直播 OR 带货) (女性 OR 妇女) {year}'
            # URL Encode the query to handle quotes and spaces safely in HTML
            general_url = f"https://www.google.com/search?q={quote(general_query)}"
            
            # 2. 平衡搜索 / 强力挖掘
            if is_scarce_media:
                # 强力挖掘模式：不限域名，只搜媒体名+关键词
                # 这种能搜到被新浪/网易转载的文章
                force_query = f'"{media}" (农村 OR 乡村) (直播 OR 带货) {year}'
                force_url = f"https://www.google.com/search?q={quote(force_query)}"
                btn_text = "全网挖掘 (搜转载)"
                btn_color = "#fbbc05" # Yellow/Orange
            else:
                # 正常模式：site:域名
                intitle_query = f'site:{domains[0]} (intitle:直播 OR intitle:带货) 农村 (女性 OR 妇女)'
                force_url = f"https://www.google.com/search?q={quote(intitle_query)}"
                btn_text = "平衡搜索 (标题含直播)"
                btn_color = "#4285F4" # Blue

            # 3. 借力搜索 (Aggregators) - The most effective way for local media
            # Query: site:thepaper.cn "四川日报" 农村 直播
            agg_query = f'site:thepaper.cn "{media}" 农村 (直播 OR 带货)'
            agg_url = f"https://www.google.com/search?q={quote(agg_query)}"
            
            # Sina Aggregator
            sina_query = f'site:news.sina.com.cn "{media}" 农村 (直播 OR 带货)'
            sina_url = f"https://www.google.com/search?q={quote(sina_query)}"

            html_content += f"""
            <div style="margin-right: 20px; margin-bottom: 10px; border-bottom: 1px dashed #eee; padding-bottom: 5px;">
                <strong>{year}:</strong>
                <!-- Standard -->
                <a href="{general_url}" target="_blank" class="link-btn" style="background-color: #34a853; font-size: 12px;">宽泛搜</a>
                <a href="{force_url}" target="_blank" class="link-btn" style="background-color: {btn_color}; font-size: 12px;">{btn_text}</a>
                <br>
                <!-- Aggregators -->
                <span style="font-size: 12px; color: #666;">借力搜:</span>
                <a href="{agg_url}" target="_blank" class="link-btn" style="background-color: #000000; font-size: 12px;">搜澎湃新闻 (推荐)</a>
                <a href="{sina_url}" target="_blank" class="link-btn" style="background-color: #d81e06; font-size: 12px;">搜新浪新闻</a>
            </div>
            """
        html_content += '</div></div>'

    html_content += """
        </div>
    </body>
    </html>
    """
    
    with open(DASHBOARD_FILE, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"Dashboard generated: {os.path.abspath(DASHBOARD_FILE)}")

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import textwrap

# Try to register a Chinese font (SimHei usually exists on Windows)
try:
    pdfmetrics.registerFont(TTFont('SimHei', 'C:/Windows/Fonts/simhei.ttf'))
    FONT_NAME = 'SimHei'
except:
    FONT_NAME = 'Helvetica' # Fallback
    print("Warning: SimHei font not found. PDF Chinese might be garbled.")

def generate_pdf(article_data, output_folder="pdfs"):
    """Generates a PDF file for the article."""
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    # Clean filename
    safe_title = "".join(c for c in article_data['Title'] if c.isalnum() or c in (' ', '-', '_')).strip()[:50]
    filename = f"{article_data['Date']}_{safe_title}.pdf"
    filepath = os.path.join(output_folder, filename)
    
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter
    
    # Header
    c.setFont(FONT_NAME, 16)
    c.drawString(50, height - 50, f"Title: {article_data['Title']}")
    
    c.setFont(FONT_NAME, 10)
    c.drawString(50, height - 80, f"Media: {article_data['Media']}")
    c.drawString(200, height - 80, f"Date: {article_data['Date']}")
    c.drawString(350, height - 80, f"Page: {article_data.get('Page', 'N/A')}")
    c.drawString(450, height - 80, f"Column: {article_data.get('Column', 'N/A')}")
    c.drawString(50, height - 100, f"Link: {article_data['Link']}")
    
    # Line
    c.line(50, height - 110, width - 50, height - 110)
    
    # Content
    c.setFont(FONT_NAME, 12)
    y_position = height - 140
    
    # Simple text wrapping
    text_content = article_data['Content']
    lines = []
    for para in text_content.split('\n'):
        lines.extend(textwrap.wrap(para, width=45)) # approx char width
    
    for line in lines:
        if y_position < 50:
            c.showPage()
            c.setFont(FONT_NAME, 12)
            y_position = height - 50
            
        c.drawString(50, y_position, line)
        y_position -= 20
        
    c.save()
    return filepath

def get_article_content(url):
    """Downloads and parses article content, extracting Page/Column."""
    user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    config = Config()
    config.browser_user_agent = user_agent
    config.request_timeout = 15
    config.language = 'zh'

    try:
        article = Article(url, config=config)
        article.download()
        article.parse()
        
        # --- Attempt to extract Page/Column from HTML (Enhanced) ---
        page_info = "Unknown"
        column_info = "Unknown"
        
        html = article.html
        
        # 1. Page Extraction (Targeting "第xx版")
        # Pattern 1: 第 05 版 (Common in headers)
        page_match = re.search(r'第\s*(\d+)\s*版', html)
        if page_match:
            page_info = f"第{page_match.group(1)}版"
        # Pattern 2: 版次：01 (Common in footers)
        elif "版次" in html:
            bc_match = re.search(r'版次[：:]\s*(\d+)', html)
            if bc_match:
                page_info = f"第{bc_match.group(1)}版"
        
        # 2. Column Extraction (Targeting Breadcrumbs & Metas)
        # Strategy A: Meta tags
        meta_catalog = re.search(r'<meta\s+name=["\']catalogs["\']\s+content=["\'](.*?)["\']', html, re.IGNORECASE)
        meta_column = re.search(r'<meta\s+name=["\']column["\']\s+content=["\'](.*?)["\']', html, re.IGNORECASE)
        
        if meta_catalog:
            column_info = meta_catalog.group(1)
        elif meta_column:
            column_info = meta_column.group(1)
        
        # Strategy B: Breadcrumbs (Common structure: Home > Category > Article)
        # Look for text like "首页 > 经济 >" or "人民网 >> 政治 >>"
        if column_info == "Unknown":
            # Remove HTML tags to search in clean text
            clean_text = re.sub(r'<[^>]+>', ' ', html) 
            # Look for "People's Daily" style breadcrumbs
            # e.g., "人民网>>时政>>..."
            bread_match = re.search(r'(?:人民网|首页)\s*(?:>>|&gt;|/|\|)\s*(\w{2,6})\s*(?:>>|&gt;|/|\|)', html)
            if bread_match:
                column_info = bread_match.group(1)
            
            # Special case for "China Women's News"
            if "cnwomen" in url:
                 # Try to find the category in the title prefix or surrounding text
                 pass

        return {
            "title": article.title,
            "text": article.text,
            "publish_date": article.publish_date,
            "page": page_info,
            "column": column_info,
            "success": True
        }
    except Exception as e:
        print(f"Error extracting {url}: {e}")
        return {"success": False, "error": str(e)}

def extract_date_from_url_or_text(url, text):
    """Tries to extract date from URL."""
    date_patterns = [
        r'/(\d{4})/(\d{2})/(\d{2})/',
        r'/(\d{4})-(\d{2})-(\d{2})/',
        r'/(\d{4})(\d{2})(\d{2})/',
        r'(\d{4})-(\d{2})-(\d{2})',
    ]
    for pattern in date_patterns:
        match = re.search(pattern, url)
        if match:
            try:
                return datetime.datetime(int(match.group(1)), int(match.group(2)), int(match.group(3)))
            except:
                continue
    return None

def determine_media_from_url(url):
    for media, domains in MEDIA_MAP.items():
        for domain in domains:
            if domain in url:
                return media
    return "Unknown"

def check_relevance(title, text):
    """Checks if the content is relevant to the topic."""
    score = 0
    
    # 1. Title Keywords (High weight)
    for kw in KEYWORDS:
        if kw in title:
            score += 3
            
    # 2. Text Keywords (Medium weight)
    for kw in KEYWORDS:
        if kw in text:
            score += 1
            
    # 3. Content Length Check (Anti-Garbage)
    if len(text) < 150: # Increased from 50 to 150
        return 0, "Reject (Too Short)"
        
    # 4. Anti-Spam (Simple)
    if "赌博" in text or "彩票" in text:
        return 0, "Reject (Spam)"

    if score >= 2: # At least 2 points required
        return score, "Pass"
    else:
        return score, "Reject (Low Relevance)"

def is_valid_source(url):
    """Filters out low-quality UGC platforms and non-news sites."""
    # 1. Hard Blocklist (UGC / Social Media / Encyclopedia)
    blocked_patterns = [
        "baidu.com", "zhihu.com", "weibo.com", "douban.com", 
        "bilibili.com", "youtube.com", "facebook.com", "twitter.com",
        "163.com/dy/", "sohu.com/a/", "baijiahao", "toutiao.com",
        "k.sina.com.cn" # Sina Kandian (UGC)
    ]
    for b in blocked_patterns:
        if b in url:
            return False, f"Blocked Source ({b})"
            
    # 2. Trusted Whitelist (Official Media & Gov)
    trusted_patterns = [
        "people.com.cn", "xinhuanet.com", "cctv.com", "cnr.cn", 
        "chinanews.com", "thepaper.cn", "bjnews.com.cn", 
        ".gov.cn", ".org.cn", "women", "farmer", "cyol", "youth",
        "news.sina.com.cn", "news.sohu.com", "news.163.com", "news.qq.com",
        "southcn.com", "rednet.cn", "zjol.com.cn", "huanqiu.com",
        "workercn.cn", "gmw.cn", "china.com.cn", "chinadaily.com.cn",
        "paper", "daily", "news" # Generic news keywords in domain
    ]
    
    for t in trusted_patterns:
        if t in url:
            return True, "Trusted Source"
            
    # 3. Grey Area (Allow but mark)
    return True, "Unknown Source"

def process_urls():
    if not os.path.exists(URLS_FILE):
        print(f"File {URLS_FILE} not found. Please create it and add URLs.")
        return

    results = []
    # Load existing if available
    if os.path.exists(OUTPUT_FILE):
        try:
            existing_df = pd.read_excel(OUTPUT_FILE)
            # Ensure new columns exist
            if "Status" not in existing_df.columns:
                existing_df["Status"] = "Unknown"
            results = existing_df.to_dict('records')
            print(f"Loaded {len(results)} existing records.")
        except:
            pass
    
    processed_links = set(r['Link'] for r in results)

    urls_to_process = []
    seen_in_batch = set() # New: Dedup within the current file
    
    with open(URLS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            url = line.strip()
            # Check against Excel history AND current batch
            if url and url not in processed_links and url not in seen_in_batch:
                urls_to_process.append(url)
                seen_in_batch.add(url)
            elif url in seen_in_batch:
                print(f"  [Duplicate in file] Ignoring: {url[:50]}...")
    
    print(f"Found {len(urls_to_process)} unique URLs to process.")

    for url in urls_to_process:
            
        print(f"Processing: {url}")
        
        # --- Source Check ---
        is_valid, source_msg = is_valid_source(url)
        if not is_valid:
            print(f"  [SKIPPED] {source_msg}")
            continue

        content_data = get_article_content(url)
        
        if content_data['success']:
            media = determine_media_from_url(url)
            date = content_data['publish_date']
            if not date:
                date = extract_date_from_url_or_text(url, content_data['text'])
            
            # Format date
            date_str = date.strftime('%Y-%m-%d') if date else "Unknown"
            year = date.year if date else "Unknown"
            
            # Relevance Check
            score, status = check_relevance(content_data['title'], content_data['text'])
            
            # --- STRICT YEAR CHECK (Temporarily Disabled) ---
            # User request: Keep all years for now
            if year != "Unknown":
                try:
                    year_int = int(year)
                    if year_int not in YEARS:
                        # Just mark it, don't reject
                        status = f"Auto-Pass (Year: {year_int})" # Modified to pass
                except:
                    pass
            # ---------------------------------------------------

            if "Reject" in status:
                print(f"  [SKIPPED] {status} - {content_data['title'][:20]}")
                continue

            article_record = {
                "Media": media,
                "Year": year,
                "Title": content_data['title'],
                "Date": date_str,
                "Link": url,
                "Content": content_data['text'],
                "Page": content_data.get('page', 'Unknown'),
                "Column": content_data.get('column', 'Unknown'),
                "Status": status
            }
            
            # Generate PDF
            try:
                pdf_path = generate_pdf(article_record)
                article_record["PDF_Path"] = pdf_path
            except Exception as e:
                print(f"  [PDF FAILED] {e}")
                article_record["PDF_Path"] = "Failed"

            results.append(article_record)
            print(f"  [SUCCESS] {content_data['title'][:20]} ({status}) -> PDF: {article_record['PDF_Path']}")
        else:
            print(f"  [FAILED] {content_data.get('error')}")
        
        time.sleep(1) # Polite delay

    # Save
    if results:
        df = pd.DataFrame(results)
        
        # Clean illegal chars
        def clean_text(text):
            if isinstance(text, str):
                return ''.join(c for c in text if c.isprintable())
            return text
        df['Content'] = df['Content'].apply(clean_text)

        try:
            df.to_excel(OUTPUT_FILE, index=False)
            print(f"Saved {len(results)} articles to {OUTPUT_FILE}")
        except Exception as e:
            print(f"Error saving Excel: {e}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--process":
        process_urls()
    else:
        generate_dashboard()
        print("\nTo process URLs, add them to 'urls.txt' and run:")
        print("python collect_news_tool.py --process")

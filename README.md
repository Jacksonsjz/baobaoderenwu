# 农村女性直播报道统计工具

这是一个帮助你收集和整理新闻媒体报道的工具包。针对2016、2019、2021、2023年关于“农村女性直播”的报道。

## 包含的文件
1. `auto_collector.py`: 自动搜集新闻链接的脚本。
2. `collect_news_tool.py`: 主程序，用于抓取文章内容。
3. `search_dashboard.html`: 辅助搜索网页。
4. `rural_women_livestreaming_data.xlsx`: 最终生成的Excel数据文件。

## 使用方法

### 自动搜集（推荐）
直接运行以下命令，工具会自动去搜索引擎寻找相关链接，并尝试抓取内容：
```bash
python auto_collector.py
python collect_news_tool.py --process
```

### 手动补充（如果自动搜集不够）
1. 运行 `python collect_news_tool.py` 生成搜索面板。
2. 打开 `search_dashboard.html`，点击链接去搜索。
3. 将找到的链接复制到 `urls.txt`（如果没有这个文件请新建一个）。
4. 运行 `python collect_news_tool.py --process` 抓取内容。

### 查看结果
打开 `rural_women_livestreaming_data.xlsx` 查看已搜集的数据。
程序会自动去重，所以你可以多次运行自动搜集脚本。

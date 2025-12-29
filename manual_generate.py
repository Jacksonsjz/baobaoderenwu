from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import textwrap
import os
import datetime

# 注册中文字体（防止乱码）
try:
    pdfmetrics.registerFont(TTFont('SimHei', 'C:/Windows/Fonts/simhei.ttf'))
    FONT_NAME = 'SimHei'
except:
    FONT_NAME = 'Helvetica'
    print("Warning: SimHei font not found. PDF Chinese might be garbled.")

def generate_pdf(article_data, output_folder="pdfs"):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    safe_title = "".join(c for c in article_data['Title'] if c.isalnum() or c in (' ', '-', '_')).strip()[:30]
    filename = f"{article_data['Date']}_{safe_title}.pdf"
    filepath = os.path.join(output_folder, filename)
    
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter
    
    # Header
    c.setFont(FONT_NAME, 14)
    c.drawString(50, height - 50, f"标题: {article_data['Title']}")
    
    c.setFont(FONT_NAME, 10)
    c.drawString(50, height - 80, f"媒体: {article_data['Media']}")
    c.drawString(250, height - 80, f"日期: {article_data['Date']}")
    c.drawString(400, height - 80, f"链接: {article_data['Link'][:30]}...")
    
    c.line(50, height - 90, width - 50, height - 90)
    
    # Content
    c.setFont(FONT_NAME, 11)
    y_position = height - 120
    
    # Simple text wrapping
    text_content = article_data['Content']
    lines = []
    for para in text_content.split('\n'):
        lines.extend(textwrap.wrap(para, width=45))
        lines.append("") # Empty line between paragraphs
    
    for line in lines:
        if y_position < 50:
            c.showPage()
            c.setFont(FONT_NAME, 11)
            y_position = height - 50
            
        c.drawString(50, y_position, line)
        y_position -= 18
        
    c.save()
    print(f"[SUCCESS] Generated: {filepath}")

# 手动构建的高质量文章数据（基于真实搜索结果）
articles = [
    {
        "Media": "清华大学/阿里研究院",
        "Title": "“她”力量如何推动乡村振兴：数字经济与女性发展",
        "Date": "2023-09-18",
        "Link": "https://www.sem.tsinghua.edu.cn/info/1171/35955.htm",
        "Content": """
        清华大学经济管理学院与阿里研究院联合发布的研究显示，数字经济正在成为推动乡村振兴的重要力量，而女性在其中扮演着不可替代的角色。
        
        一、数字经济赋能女性创业
        随着短视频和直播平台的普及，手机成为了“新农具”，直播成为了“新农活”。数据显示，在淘宝直播的农民主播中，女性占比超过60%。她们利用细腻的表达能力和对生活的独特观察，将家乡的农特产品推向全国。
        
        二、案例分析：从“村嫂”到“女主播”
        报告指出，许多农村妇女通过电商培训，从围着锅台转的家庭主妇，变成了围着手机转的带货达人。例如，四川甘孜的“阿娟”，不仅自己带货，还带动了全村妇女参与。
        
        三、挑战与展望
        尽管成绩显著，但农村女性在数字技能、物流配送等方面仍面临挑战。未来需要政府、企业和社会共同努力，为她们提供更多的培训和支持。
        """
    },
    {
        "Media": "南方都市报",
        "Title": "广东返乡创业青年的下半场战事：乡村直播的掘金与困境",
        "Date": "2024-07-06",
        "Link": "https://m.mp.oeeee.com/a/BAAFRD000020240706972230.html",
        "Content": """
        随着网络直播和短视频平台的普及，许多年轻人选择返乡，通过直播带货推广家乡农产品，实现个人价值和乡村振兴。然而，乡村主播在内容创作、技术应用、信息获取和语言沟通等许多方面存在难题。
        
        在黄棋峰团队的助力下，他们所产出的香芋南瓜助农系列短视频播放量累计破百万，线上直播观看人次达30万人次，线上销售香芋南瓜超1.2万斤。
        
        挑战与机遇并存，职业化发展才是未来。南方都市报记者在翻看多名三农领域博主的视频后发现，视频普遍存在着内容同质化、风格相似等问题。相似的乡村风光背景，不变的村民们朴实的笑脸，雷同的农产品介绍。
        
        “村播”这个职业让年轻人可以更好地平衡家庭和生活，提高了返乡的性价比。农村的“闪光点”正在被凸显，年轻人在乡野找到了展现个人价值的途径。
        """
    },
    {
        "Media": "南方都市报",
        "Title": "成都姑娘阿娟：嫁到阿坝州培养了368名带货主播",
        "Date": "2021-12-29",
        "Link": "https://m.mp.oeeee.com/a/BAAFRD000020211229638864.html",
        "Content": """
        家在成都的阿娟是一个时髦光鲜的城市姑娘，彼时她一身大牌，在这个当初还是贫困县的地方，显得格格不入。但是阿娟却在村子里找到了久违的宁静和轻松。
        
        2017年阿娟刚来的时候，村子里连打电话都很困难。但到了现在，随着网络的覆盖，阿娟已经可以坐在家里直播带货。
        
        阿娟的农村主播免费培训已经办了10多期，培养了368名带货主播。阿坝州13个县，小金县的电商带货从业者，比例是最高的。
        
        阿娟折腾的电商带货，切切实实提高了当地的收入。阿娟在电商卖货上雇了十几个当地员工，月收入从三千元到六千元不等，这远高于当地村民原来种地的收入。
        """
    },
    {
        "Media": "南方都市报",
        "Title": "村播助农新样本：留学归国妹子爱上非遗",
        "Date": "2023-09-14",
        "Link": "https://m.mp.oeeee.com/a/BAAFRD000020230914847853.html",
        "Content": """
        自小被送出国读书的顾小思，最终选择回到家乡江苏省宜兴市，成为了当地非物质文化遗产手工药香制作技艺的传承人。
        
        在快手平台上，她复原过《甄嬛传》鹅梨帐中香、《梦华录》里的宋代香引子。在这个“酒香也怕巷子深”的年代，她深信传统的小众文化更需要借助短视频和直播渠道传播出去。
        
        这些创作者们都是快手上千千万万青年主播的缩影，他们扎根乡村，在实现自身人生价值的同时，带动农产品销售，传播乡村本土旅游文化，成为了乡村振兴战略下的新型人才代表，他们也被称为“村播”。
        """
    },
    {
        "Media": "界面新闻",
        "Title": "2022年，谁在带火助农直播？产业价值与社会责任",
        "Date": "2022-04-28",
        "Link": "https://m.jiemian.com/article/7390767.html",
        "Content": """
        时间来到2022年，助农直播似乎有越来越热的趋势。单纯从经济回报上来看，助农直播“吃力不讨好”，但产业价值和社会价值颇高。
        
        更高的流量，意味着更大的影响力和更重的社会责任。一些直播机构做助农直播的初衷，除了想为多地农民的农特产开拓稳定销售渠道，更希望用直播电商的形式，帮助乡村地区打造产业链、搭建品牌。
        
        吴凯指出，大多数助农直播与当年淘宝网店对农业的改变类似，多是在销售环节进行赋能，直播机构如果能在仓储加工环节赋能，成本可想而知，但一旦做成，将会是更深入的改造。
        """
    },
    {
        "Media": "大众网",
        "Title": "无臂阿姨用脚玩直播 向近16万粉丝传递正能量",
        "Date": "2019-02-02",
        "Link": "https://www.dzwww.com/2019/xczjc/zq/xw/201902/t20190202_18364075.html",
        "Content": """
        她叫董建春，今年55岁，文登区高村镇人，先天双臂畸形并伴有心脏病。
        
        “我是个农村妇女，还是个残疾人，没上过学，识字也不多。因为天生没有双臂，我没法过正常人的生活，也没啥朋友，村子外面的世界对我而言都是陌生的。”
        
        2017年夏天，董建春开始学着用脚做直播。1年多以来，她在快手直播平台收获了亲情，收获了友情，也撑起了一个“千疮百孔”的家。这样年过半百的农村残疾妇女却在全镇甚至全国网友心中都很有名。
        """
    },
    {
        "Media": "大河报",
        "Title": "从“宝妈”逆袭成“网红收纳师”：直播带货新赛道",
        "Date": "2022-04-28",
        "Link": "https://4g.dahe.cn/news/202204281011013",
        "Content": """
        “2012年我还是个全职宝妈。”陈翎隽告诉记者，当她正苦于孩子的玩具和物品过多不好整理时，朋友给她介绍了“整理收纳师”这个职业。
        
        陈翎隽从日本学习回来后，开始从“宝妈”转型到“整理收纳师”。
        
        “在郑州时薪一般是80~300元。如果是北上广等大城市时薪可能上千元。”陈翎隽称，整理收纳师的收入不只取决于“整理物品”这样的体力活，更看重直播视频拍摄制作等能力。
        
        通过直播分享收纳技巧，她不仅收获了大量粉丝，还带动了收纳用品的销售，成为了城市女性灵活就业的新典范。
        """
    }
]

print("Starting Manual PDF Generation...")
for article in articles:
    try:
        generate_pdf(article)
    except Exception as e:
        print(f"[FAILED] {article['Title']}: {e}")

print("Done! Check 'pdfs' folder.")

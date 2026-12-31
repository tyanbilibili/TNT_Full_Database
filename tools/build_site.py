# -*- coding: utf-8 -*-
"""Build the GitHub Pages static site into docs/ from 时代少年团全球资料库/ and 数据表/."""
import os, re, json, csv, glob, shutil, html
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / '时代少年团全球资料库'
DOCS = ROOT / 'docs'
ASSETS = Path(__file__).resolve().parent / 'site_assets'

MEMBER_ORDER = ['马嘉祺', '丁程鑫', '宋亚轩', '刘耀文', '张真源', '严浩翔', '贺峻霖']
MEMBER_SLUG = {'马嘉祺': 'majiaqi', '丁程鑫': 'dingchengxin', '宋亚轩': 'songyaxuan', '刘耀文': 'liuyaowen',
               '张真源': 'zhangzhenyuan', '严浩翔': 'yanhaoxiang', '贺峻霖': 'hejunlin'}
MEMBER_COLOR = {'马嘉祺': '#7c5cff', '丁程鑫': '#c8961e', '宋亚轩': '#3d9ad6', '刘耀文': '#8d97a6',
                '张真源': '#229b8a', '严浩翔': '#e15b5b', '贺峻霖': '#4b74d8'}

MEMBER_INFO = {
    '马嘉祺': dict(name='马嘉祺', en='Ma Jiaqi', birth='2002-12-12', birthplace='河南郑州', height='约179cm',
                 education='中央戏剧学院2022级话剧影视表演本科班（2026年毕业）', role='队长 / C位 / 主唱', fan_name='小气球',
                 color_name='月白星紫', rank='1（C位）',
                 bio='从郑州童星（《快乐星球5》《相爱相亲》）到TF家族、台风少年团，再到《台风少年蜕变之战》C位成团；在团体音乐之外持续走“流行音乐 + 戏剧表演”双线：中戏话剧、音乐剧《战争与和平》、个人EP与《歌手2025》。',
                 tags=['队长', 'C位', '主唱', '演员', '中戏', '歌手2025'],
                 highlights=['2013 公益微电影《触摸阳光》饰平安；2015《快乐星球5》饰带小帅', '2017 以TF家族练习生身份公开；《第二人生》简亓、《相爱相亲》卢晓光',
                             '2019 成团夜第1名（C位）并任队长；11月23日出道', '2021 首登央视春晚；高考未达线后道歉；2022年再考入中戏',
                             '2023 EP《所以开始既定重启的星期一》；第37届华鼎奖华语最具潜力歌手', '2025 《歌手2025》揭榜成功、第六期淘汰；《写你》《奇迹航线》',
                             '2026 中戏毕业；单曲《唯我论者的独白》《不退！》、EP《心室》；星光大赏年度大势歌手；12月31日《我们生活在南京》优酷/Netflix同步首播'],
                 tip='视觉锚点：椭圆脸、下颌柔和收窄、直眉、眼形偏长而聚焦、鼻梁线干净、唇形偏薄；禁用童年剧照作成年参考。'),
    '丁程鑫': dict(name='丁程鑫', en='Ding Chengxin', birth='2002-02-24', birthplace='四川资阳安岳（成长于重庆）', height='约180cm',
                 education='北京电影学院2021级表演实验班（2025年毕业）', role='主舞 / 门面 / 主持', fan_name='比邻星',
                 color_name='金色', rank='2',
                 bio='七人中练习生资历最长：11岁在重庆被星探发掘，2013年亮相《TF少年GO》；2018年以台风少年团队长身份出道，2019年重组为时代少年团；《演员请就位2》出圈，北电表演实验班毕业，主演《海的尽头是草原》《刺杀小说家2》，并曾加入“快乐家族”。',
                 tags=['主舞', '门面', '演员', '北电', '主持', '街舞队长'],
                 highlights=['2013-11-15 《TF少年GO》第一季亮相', '2018-10-07 台风少年团队长出道；2019 成团第2名',
                             '2020 《演员请就位2》最受观众喜爱演员/微博最受关注演员', '2021 北电表演专业第52名、高考404分；加入快乐家族',
                             '2022 冬奥开幕式短片《倒计时：立春》、闭幕式志愿者；《海的尽头是草原》', '2023 《这！就是街舞6》明星队长',
                             '2025 《刺杀小说家2》饰行者；中国电影大数据年度新人；北电毕业；落户公示', '2026 录制手伤；上海站 anti 举牌；《开始推理吧4》；EP《代号：329》双先行曲《人质宝贝》《99%》；星光大赏年度最具人气节目组合'],
                 tip='视觉锚点：窄长椭圆脸、利落下颌、直眉聚焦眼、挺直鼻梁、舞蹈体态；舞台浓妆与素颜差异大。'),
    '宋亚轩': dict(name='宋亚轩', en='Song Yaxuan', birth='2004-03-04', birthplace='山东滨州博兴', height='183cm',
                 education='中央戏剧学院2022级话剧影视表演本科班（2026年毕业）', role='主唱', fan_name='小海螺',
                 color_name='浅空天胧', rank='3',
                 bio='12岁在《音乐大师课第二季》以《夜空中最亮的星》被记住，2016年加入TF家族；时代少年团主唱，连续多季常驻《王牌对王牌》，2022年考入中戏表演班（2026年毕业），出演话剧《万水朝东》与《声生不息·家年华》《现在就出发》等。',
                 tags=['主唱', '王牌', '中戏', '综艺', '演员'],
                 highlights=['2015 “STAR·中国”才艺大赛星空奖（奖金10万元捐赠）', '2016 《音乐大师课2》；11月1日加入TF家族',
                             '2018 《念念》小林说；随台风少年团出道', '2019 成团第3名', '2021 《王牌对王牌6》“王牌少年”；《萌探探探案》',
                             '2022 中戏表演专业第11名；《三个少年》《王牌7》', '2023 《5:23PM》；《声生不息·家年华》年度潜力新人',
                             '2024 《失恋循环》；《这是我的岛》《现在就出发2》；与刘耀文车辆被追尾', '2025 《spr.》；《王牌9》',
                             '2026 中戏毕业；《无趣生活指南》《伤不起》《一半一半》；星光大赏年度节目瞩目之星；12月29日官宣回归《王牌10》'],
                 tip='视觉锚点：柔和偏窄椭圆脸、眉眼间距舒展、圆润杏眼、鼻梁顺直、唇形略饱满、蓬松层次发；避免儿童化。'),
    '刘耀文': dict(name='刘耀文', en='Liu Yaowen', birth='2005-09-23', birthplace='重庆', height='约183cm',
                 education='北京电影学院（据公开资料为国际班）', role='Rap / 舞蹈 / 门面（团内最小）', fan_name='满月',
                 color_name='银白', rank='4',
                 bio='七人中年龄最小：2017年TF家族公开，2018年随台风少年团出道，2019年成团；2021年起连续发布原创单曲；2024年凭张艺谋《第二十条》进入电影圈，2026年春节档同时出演《镖人：风起大漠》《惊蛰无声》，两获百花奖最佳新人提名。',
                 tags=['Rap', '原创', '电影', '百花提名', '北电', '忙内'],
                 highlights=['2017-08-12 TF家族夏日嘉年华首次公开；《第二人生》达夏', '2018 《念念》小林东阳；台风少年团出道',
                             '2019 成团第4名', '2021 首支原创单曲《Got You》', '2022 《Falling You》《不冬眠》；由你榜最年轻双冠歌手',
                             '2023 《耀眼的你》《FEEL ME》《Blue》', '2024 《第二十条》饰韩雨辰；中国电影大数据年度新人、微博电影之夜年度进取演员',
                             '2025 《Kill Night 耀》；名创优品物料遗漏事件', '2026 《镖人：风起大漠》《惊蛰无声》春节档；累计票房破30亿；第38届百花奖最佳新人提名；亚太U30'],
                 tip='视觉锚点：较长椭圆脸、浓直眉、横向延展眼形、直鼻、清晰唇线；少年照与成年照不可混用。'),
    '张真源': dict(name='张真源', en='Zhang Zhenyuan', birth='2003-04-16', birthplace='重庆', height='约180cm',
                 education='中央戏剧学院2021级音乐剧表演本科（2025年毕业）', role='主唱', fan_name='真知棒',
                 color_name='水玉暖炽', rank='5',
                 bio='“学院派”代表：2014年入选《天空之泪》主演，2015年加入TF家族；2021年考入中戏音乐剧专业，2022年在国家话剧院《铁流东进》饰小柴火，2023年音乐剧《家》饰高觉慧；《奔跑吧》常驻，个人原创《光影》《心桥》《蝴蝶》等。',
                 tags=['主唱', '音乐剧', '话剧', '奔跑吧', '中戏', '原创'],
                 highlights=['2014 入选《天空之泪》；2015 加入TF家族', '2018 首支个人单曲《光影》', '2019 成团第5名',
                             '2020 原创《心桥》（词曲独立）', '2021 中戏音乐剧第26名、高考474分', '2022 话剧《铁流东进》小柴火；华语戏剧盛典最佳新人提名',
                             '2023 音乐剧《家》高觉慧；《时光音乐会2》《全员加速中2023》', '2024 《奔跑吧12》常驻；《出渊》《镜花水月》',
                             '2025 中戏毕业；《奔跑吧9》；密云区落户公示', '2026 《Someone Like You》《无名氏》；《奔跑吧10》《密室大逃脱8》；连续4年腾讯音乐榜30佳青年歌手；11月恋情谣言被否认'],
                 tip='视觉锚点：偏长椭圆脸、清楚眉形、偏长眼形、端正鼻梁、平衡下颌、蓬松短发；不要只给“稳”的表情。'),
    '严浩翔': dict(name='严浩翔', en='Yan Haoxiang', birth='2004-08-16', birthplace='广东广州（籍贯重庆）', height='180cm',
                 education='北京电影学院2022级表演本科实验班（2026年毕业）', role='Rap / 创作', fan_name='盐汽水',
                 color_name='珊瑚红', rank='6',
                 bio='路径最曲折：2015年加入TF家族，2017年以“展逸文”加入易安音乐社，2018年经仲裁解约，2019年回归并以第六名成团；以《For You》《16》《尾号6208》《Y》《Right Track》《H》等自作词曲建立原创Rapper标签，2024—2026推出《Scary Movie》概念EP，2025年任《新说唱2025》最年轻明星制作人。',
                 tags=['Rap', '原创', 'EP', '新说唱2025', '北电', '展逸文'],
                 highlights=['2014 《天空之泪》；2015 《禅寺风云》/加入TF家族', '2017-03-30 以“展逸文”加入易安音乐社',
                             '2018-04-13 与时代峰峻仲裁解约', '2019 回归；成团第6名', '2020 《For You》《16》；配音李泽言争议',
                             '2021 《尾号6208》《Y》；由你榜双周冠', '2023 《H》《No Complaints》；《极限挑战9》',
                             '2024 EP《Scary Movie I:Gaze》；《极限挑战10》', '2025 《新说唱2025》导师；《N.E.W.》；网络侵权案',
                             '2026 EP《Scary Movie II: Same Face》；父亲断绝关系风波；恋爱/商K/退团谣言被否认；北电毕业；《仿生迷踪》饰宋扬'],
                 tip='视觉锚点：窄椭圆脸、收束下颌、突出直眉、长而聚焦的眼、清晰鼻唇线；避免纹身/胡须/刻板嘻哈装饰。'),
    '贺峻霖': dict(name='贺峻霖', en='He Junlin', birth='2004-06-15', birthplace='四川成都', height='约175cm',
                 education='中国传媒大学2022级播音与主持艺术本科（2026年毕业、保研新闻与传播）', role='MC / 主持 / 舞蹈', fan_name='深海',
                 color_name='春海月明', rank='7',
                 bio='“主持人/学者型”路径：2015年加入TF家族成都分部，2019年以第七名成团；2022年考入中传播音主持，2023年任电影频道《中国电影报道》实习主播，主持大学生电影节青春之夜、微博电影之夜等；2025年保研中传，2026年以北京市优秀毕业生毕业；团内MC与气氛担当。',
                 tags=['MC', '主持', '中传', '保研', '歌手', '演员'],
                 highlights=['2015 加入TF家族成都分部', '2016 《和喵星人的21天》贺峻秀', '2018 《凉生》少年姜凉生；《破》',
                             '2019 成团第7名', '2021 首登央视春晚；主持京东618沸腾之夜', '2022 中传播音全国第7、高考483分；主持大学生电影节青春之夜',
                             '2023 《Eyes For You》；电影频道实习主播；《令人心动的offer5》', '2024 《缘故》《Silence》；中传70周年晚会主持',
                             '2025 《一路繁花》；中传推免复试83.58；星光大赏后台庞铮事件', '2026 导播切错镜头事件；北京市优秀毕业生/中传优秀毕业生；毕业保研；《奇迹》；星光大赏年度节目闪耀之星'],
                 tip='视觉锚点：小窄椭圆脸、柔和眉眼、清亮眼神、顺直鼻梁、略饱满唇形；正式主持与综艺造型差异大。'),
}

GROUP_NAMES = [('00', '概览'), ('01', '时间线'), ('02', '团体百科'), ('03', '作品目录'), ('04', '演出档案'), ('05', '综艺影视'),
               ('06', '商业荣誉'), ('07', '事件档案'), ('08', '成员档案'), ('09', '关系文化'), ('10', '访谈表达'), ('11', '数据饭圈'),
               ('12', '来源索引'), ('13', '原始文献'), ('14', '时间线'), ('15', 'FAQ'), ('16', '媒体索引'), ('17', 'English'),
               ('18', '专题研究'), ('19', '作品解读'), ('20', '年表速查'), ('21', '物料目录'), ('22', '前史档案'), ('23', '商务公益'),
               ('24', '家族谱系'), ('25', '应援指南'), ('26', 'FAQ'), ('27', '歌单档案')]


def strip_md(s):
    s = re.sub(r'!\[([^\]]*)\]\([^)]*\)', r'\1', s)
    s = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', s)
    s = re.sub(r'`([^`]*)`', r'\1', s)
    s = re.sub(r'^#{1,6}\s*', '', s, flags=re.M)
    s = re.sub(r'^\s*[-*+]\s+', '', s, flags=re.M)
    s = re.sub(r'^\s*\d+\.\s+', '', s, flags=re.M)
    s = s.replace('**', '').replace('__', '').replace('|', ' ').replace('>', '')
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


def load_csv(name):
    p = LIB / '数据表' / name
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def collect_docs():
    docs = []
    for p in sorted(LIB.glob('*.md'), key=lambda x: x.name):
        num = p.name.split('_')[0]
        txt = p.read_text(encoding='utf-8')
        m = re.search(r'^#\s+(.+)$', txt, flags=re.M)
        title = m.group(1).strip() if m else p.stem
        # first paragraph after H1
        rest = txt[m.end():] if m else txt
        desc = ''
        for line in rest.splitlines():
            ls = line.strip()
            if not ls or ls.startswith(('#', '>', '|', '---', '```', '-')):
                continue
            desc = strip_md(ls)
            break
        group = dict(GROUP_NAMES).get(num, '其他')
        slug = 'doc-' + num
        docs.append(dict(num=num, slug=slug, title=title, desc=desc[:120], group=group, path=p, chars=len(txt),
                         cjk=len(re.findall(r'[\u4e00-\u9fff]', txt))))
    for p in sorted((LIB / '08_成员档案').glob('*.md')):
        name = p.stem
        txt = p.read_text(encoding='utf-8')
        m = re.search(r'^#\s+(.+)$', txt, flags=re.M)
        title = m.group(1).strip() if m else name
        rest = txt[m.end():] if m else txt
        desc = ''
        for line in rest.splitlines():
            ls = line.strip()
            if not ls or ls.startswith(('#', '>', '|', '---', '```', '-')):
                continue
            desc = strip_md(ls)
            break
        docs.append(dict(num='08', slug='member-' + MEMBER_SLUG[name], title=title, desc=desc[:120], group='成员档案',
                         path=p, chars=len(txt), cjk=len(re.findall(r'[\u4e00-\u9fff]', txt))))
    return docs


HEAD_RE = re.compile(r'^(#{2,3})\s+(.+?)\s*$')


def process_doc(doc):
    raw = doc['path'].read_text(encoding='utf-8')
    lines = raw.splitlines()
    # drop first H1
    out_lines, heads, sections = [], [], []
    cur = None
    in_fence = False
    sec_no = 0
    for line in lines:
        if line.strip().startswith('```'):
            in_fence = not in_fence
        if not in_fence:
            hm = HEAD_RE.match(line)
            if hm:
                level = len(hm.group(1))
                title = hm.group(2).strip()
                clean_title = re.sub(r'\{#[^}]+\}', '', title).strip()
                if level == 2 and not heads:
                    # ignore nothing
                    pass
                sec_no += 1
                sid = 's%d' % sec_no
                heads.append(dict(level=level, title=clean_title, id=sid))
                out_lines.append('%s %s {#%s}' % (hm.group(1), clean_title, sid))
                if cur and cur['x']:
                    sections.append(cur)
                cur = dict(d=doc['slug'], n=doc['num'], t=doc['title'], h=clean_title, i=sid, x='')
                continue
        out_lines.append(line)
        if cur is not None:
            cur['x'] += line + '\n'
        else:
            cur = dict(d=doc['slug'], n=doc['num'], t=doc['title'], h=doc['title'], i='top', x=line + '\n')
    if cur and cur['x']:
        sections.append(cur)
    # remove first H1 from body (we render our own header)
    body_md = '\n'.join(out_lines)
    body_md = re.sub(r'^#\s+.+\n?', '', body_md, count=1, flags=re.M)
    md = markdown.Markdown(extensions=['tables', 'fenced_code', 'toc', 'sane_lists', 'attr_list'])
    body_html = md.convert(body_md)
    # mobile hint before wide tables (CSS hides it on desktop)
    body_html = body_html.replace('<table>', '<div class="scroll-hint">← 左右滑动查看完整表格 →</div><table>')
    # search sections cleanup
    search = []
    for s in sections:
        x = strip_md(s['x'])
        if len(x) < 12:
            continue
        search.append(dict(d=s['d'], n=s['n'], t=s['t'], h=strip_md(s['h']), i=s['i'], x=x[:1800]))
    return body_html, heads, search


# ---------- data builders ----------
EXTRA_EVENTS = [
    ('2014', '时代峰峻二代练习生“台风计划”启动；《TF少年GO》第二季播出', 'TF家族', '前史'),
    ('2015', '《星期五练习生》上线；张真源、严浩翔、贺峻霖等陆续加入TF家族', 'TF家族', '前史'),
    ('2016-11-01', '宋亚轩加入TF家族成为练习生', '宋亚轩', '前史'),
    ('2016', '刘耀文加入TF家族；黄锐离职创办原际画，带走黄宇航、黄其淋、严浩翔等', 'TF家族/严浩翔', '前史'),
    ('2017-03-30', '严浩翔以“展逸文”身份加入易安音乐社', '严浩翔', '前史'),
    ('2017-09-29', 'TF家族自制剧《第二人生》播出（丁程鑫、马嘉祺、宋亚轩、张真源、贺峻霖、刘耀文）', 'TF家族', '前史'),
    ('2017-11-03', '马嘉祺参演电影《相爱相亲》上映，饰卢晓光', '马嘉祺', '前史'),
    ('2018-05-11', 'TF家族网剧《念念》上线：丁程鑫、马嘉祺、宋亚轩、张真源、刘耀文、贺峻霖', 'TF家族', '前史'),
    ('2018-10-07', '台风少年团（丁程鑫、马嘉祺、宋亚轩、刘耀文、姚景元）在重庆出道', '台风少年团', '前史'),
    ('2019-02-04', '台风少年团首登央视春晚（深圳分会场）演唱《青春畅想》', '台风少年团', '前史'),
    ('2019-07-19', '《台风少年蜕变之战》首播，台风少年团解散重组', '全员', '前史'),
    ('2019-10-11', '官方公布团名“时代少年团”（Teens in Times，TNT）', '全员', '团体'),
    ('2019-11-21', '粉丝名“爆米花”公布（由成员共同选出）', '全员', '团体'),
    ('2020-01-07', '单曲《梦游记》发行；1月9日团综《少年梦游记》开播', '全员', '作品'),
    ('2020-04-03', '单曲《爆米花》发行（百万粉丝纪念）', '全员', '作品'),
    ('2020-08-14', '《姐姐真漂亮》发行；《舞象之年·象》篇章开启', '全员', '作品'),
    ('2020-10-02', '丁程鑫常驻《演员请就位第二季》开播', '丁程鑫', '演出'),
    ('2020-12-12', '马嘉祺参加《我就是演员第三季》开播', '马嘉祺', '演出'),
    ('2020-12-23', '马嘉祺主演《快乐星球第五部》在优酷上线', '马嘉祺', '作品'),
    ('2021-02-05', '团体常驻综艺《接招吧！前辈》在东方卫视、百视TV首播', '全员', '演出'),
    ('2021-05-05', '首张实体专辑《舞象之年》销售额突破1亿元（媒体报道/统计）', '全员', '作品'),
    ('2021-06-22', '单曲《小小孩》发行（王源创作）', '全员', '作品'),
    ('2021-07-18', '首张录音室专辑《舞象之年》完整发行', '全员', '作品'),
    ('2021-07-26', 'EP《乌托邦 I·朱雀》发行；《我喜欢你》上线', '全员', '作品'),
    ('2021-11-11', 'EP《乌托邦 II·哪吒》发行', '全员', '作品'),
    ('2022-02-14', '单曲《渐暖》发行', '全员', '作品'),
    ('2022-06-17', '丁程鑫常驻《花儿与少年·露营季》开播', '丁程鑫', '演出'),
    ('2022-07-12', '宋亚轩被中央戏剧学院提前批录取', '宋亚轩', '成员'),
    ('2022-09', '马嘉祺、宋亚轩入读中戏，严浩翔入读北电，贺峻霖入读中传：全员大学生', '马嘉祺/宋亚轩/严浩翔/贺峻霖', '成员'),
    ('2022-12-12', '马嘉祺首支个人单曲《偷》发行', '马嘉祺', '作品'),
    ('2022-12-31', '第二张录音室专辑《乌托邦少年》发行', '全员', '作品'),
    ('2023-01-13', '《乌托邦乐园》系列合作曲开始释出（至1月17日五首）', '全员', '作品'),
    ('2023-04-16', '张真源《爱在终局之前》发行；严浩翔《极限挑战第九季》开播', '张真源/严浩翔', '作品'),
    ('2023-07-14', '《321看》（《你好，星期六》主题曲）上线', '丁程鑫等', '作品'),
    ('2023-09-29', '参加《2023湖南卫视中秋之夜》', '全员', '演出'),
    ('2023-10-20', '宋亚轩常驻《王牌对王牌第八季》播出', '宋亚轩', '演出'),
    ('2023-12-02', '宋亚轩常驻《声生不息·家年华》播出（后获年度潜力新人）', '宋亚轩', '演出'),
    ('2024-01-26', '团综《时代有冬西》开播（至3月22日，8期）', '全员', '演出'),
    ('2024-03-25', '宋亚轩单曲《失恋循环》发行', '宋亚轩', '作品'),
    ('2024-04-20', '严浩翔个人EP《Scary Movie I:Gaze》发行', '严浩翔', '作品'),
    ('2024-06-17', '马嘉祺单曲《蜉蝣》发行', '马嘉祺', '作品'),
    ('2024-08-26', '第31届东方风云榜：最佳组合、亚洲杰出组合、十大金曲《楼外楼》', '全员', '奖项'),
    ('2024-10-28', '张真源单曲《镜花水月》发行', '张真源', '作品'),
    ('2024-11-18', '《月夜狂想曲》发行；11月20日《小太阳》；11月22日《还会再相遇》', '全员', '作品'),
    ('2025-01-05', '腾讯音乐榜年度组合；严浩翔《Scary Movie I:Gaze》年度EP·OST专辑', '全员/严浩翔', '奖项'),
    ('2025-01-23', '参加2025湖南卫视春晚《还会再相遇》《男儿歌》', '全员', '演出'),
    ('2025-03-11', '团综《非去不可》开播（至4月25日，7期）', '全员', '演出'),
    ('2025-04-14', '《至少我还算快乐》上线（《加冠》先行曲）', '全员', '作品'),
    ('2025-04-30', '《全世界我最美》上线', '全员', '作品'),
    ('2025-06-02', '《N.E.W.》上线（《新说唱2025》宣传片主题曲）', '严浩翔等', '作品'),
    ('2025-07-14', '《登顶》上线；7月25—26日大连“冠军”演唱会', '全员', '作品'),
    ('2025-08-19', '《I Like U Like》上线；8月22日《冠军》上线', '全员', '作品'),
    ('2025-09-26', '《比个Yeah！》（《王牌9》片尾曲）上线', '宋亚轩等', '作品'),
    ('2025-11-15', '《这一程》上线；11月22—23日贵阳六周年演唱会', '全员', '作品'),
    ('2025-12-22', '《冬日来信（Winter Love Letter）》上线。12月31日湖南卫视跨年', '全员', '作品'),
    ('2026-01-08', '张真源单曲《Someone Like You》上线', '张真源', '作品'),
    ('2026-02-07', '参加2026中国网络视听年度盛典，表演《一眼千年》', '全员', '演出'),
    ('2026-02-11', '参加2026湖南卫视春晚，表演《I Like U Like》《登顶》', '全员', '演出'),
    ('2026-03-09', '宋亚轩单曲《无趣生活指南》发行', '宋亚轩', '作品'),
    ('2026-04-02', '卫龙官宣时代少年团为全球品牌代言人', '全员', '商务'),
    ('2026-04-23', '奥利奥官宣时代少年团为品牌代言人', '全员', '商务'),
    ('2026-04-24', '《奔跑吧第十季》开播（成员参与）', '全员/成员', '演出'),
    ('2026-04-13', '团体单曲《摆脱地心引力》上线', '全员', '作品'),
    ('2026-04-20', '团体单曲《刺》上线', '全员', '作品'),
    ('2026-05-27', '丁程鑫参演《开始推理吧第四季》播出', '丁程鑫', '演出'),
    ('2026-05-28', '华为官宣时代少年团为nova系列代言人；严浩翔北电毕业照被堵', '全员/严浩翔', '商务'),
    ('2026-06-01', '华为nova 16系列发布会（成都）', '全员', '商务'),
    ('2026-06-14', '贺峻霖中传毕业并保研；6月3日获北京市优秀毕业生、中传优秀毕业生', '贺峻霖', '成员'),
    ('2026-06-27', '严浩翔参加《说唱巅峰对决2026》播出', '严浩翔', '演出'),
    ('2026-07-06', '刘耀文单曲《UP IT》发行', '刘耀文', '作品'),
    ('2026-07-09', '百度网盘官宣时代少年团为代言人', '全员', '商务'),
    ('2026-07-22', '张真源参加《密室大逃脱第八季》播出', '张真源', '演出'),
    ('2026-07-27', '马嘉祺单曲《唯我论者的独白》发行；7月28日《不退！》上线', '马嘉祺', '作品'),
    ('2026-08-09', '《我们总是喜欢在夏天讨论永远》上线；8月15日宋亚轩《一半一半》', '全员/宋亚轩', '作品'),
    ('2026-08-25', '第四张专辑《加冠》完整合辑上线（11首）', '全员', '作品'),
    ('2026-08-30', '参加2026青春芒果夜，表演《刺》《摆脱地心引力》《我们总是喜欢在夏天讨论永远》', '全员', '演出'),
    ('2026-09-07', '马嘉祺个人EP《心室》发行', '马嘉祺', '作品'),
    ('2026-10-17', '马嘉祺参加《2026重阳奇妙游》，演唱《节气颂》', '马嘉祺', '演出'),
    ('2026-10-21', '贺峻霖参加《令人心动的offer第八季》播出', '贺峻霖', '演出'),
    ('2026-10-27', '刘耀文参加《声生不息·宝岛季第二季》播出', '刘耀文', '演出'),
    ('2026-11-09', '马嘉祺单曲《致年少的自己》发行', '马嘉祺', '作品'),
    ('2026-11-14', '宋亚轩参加《现在就出发第四季》播出', '宋亚轩', '演出'),
    ('2026-11-20', '刘耀文参加《声生不息·天涯共此时》播出', '刘耀文', '演出'),
    ('2026-11-23', '团体单曲《宿命之外》发行；七周年直播', '全员', '作品'),
    ('2026-12-12', '刘耀文参加《宇宙闪烁请注意第二季》播出', '刘耀文', '演出'),
    ('2026-12-19', '张真源参加《旷野地图加载中》播出', '张真源', '演出'),
]

CAT_RULES = [
    ('前史', ['TF家族', '台风少年团', '练习生', '原际画', '易安', '第二人生', '念念', '相爱相亲', 'TF少年GO', '触摸阳光']),
    ('演出', ['演唱会', '舞台', '综艺', '开播', '播出', '春晚', '晚会', '盛典', '音乐节', '巡演', '跨年', '见面会', '上线']),
    ('奖项', ['获', '奖', '提名', '榜单', 'TMEA', '东方风云榜', '华鼎', '百花', '年度']),
    ('商务', ['代言', '品牌', '大使', '杂志', '官宣', '合作']),
    ('事件', ['争议', '谣言', '造谣', '道歉', '声明', '受伤', '追尾', '冲突', '调查', '取消', '延期', '辟谣', '否认', '被堵', 'anti', 'F1', '侵权', '集资', '禁言', '报警']),
    ('作品', ['单曲', '专辑', 'EP', 'MV', '主题曲', '发行', '上线', '音乐剧', '话剧', '电影']),
]


def categorise(event, given):
    if given:
        return given
    for cat, kws in CAT_RULES:
        if any(k in event for k in kws):
            return cat
    return '团体'


def build_timeline():
    rows = load_csv('timeline.csv')
    events = []
    seen = set()
    for r in rows:
        d, e, a = r['date'].strip(), r['event'].strip(), r['actors'].strip()
        key = (d, e)
        if key in seen:
            continue
        seen.add(key)
        events.append(dict(date=d, event=e, actors=a, cat=categorise(e, None)))
    for d, e, a, c in EXTRA_EVENTS:
        key = (d, e)
        if key in seen:
            continue
        seen.add(key)
        events.append(dict(date=d, event=e, actors=a, cat=c))
    events.sort(key=lambda x: (x['date'], x['event']))
    return events


def build_works():
    albums = [dict(type=r['type'], title=r['title'], date=r['release_date'], notes=r['tracks_or_notes']) for r in load_csv('albums.csv')]
    singles = [dict(date=r['date'], title=r['title'], type=r['type'], notes=r['notes']) for r in load_csv('singles_group.csv')]
    concerts = [dict(start=r['date_start'], end=r['date_end'], name=r['name'], city=r['city'], venue=r['venue'], shows=r['shows'], notes=r['notes']) for r in load_csv('concerts.csv')]
    variety = [dict(start=r['start'], end=r['end'], title=r['title'], episodes=r['episodes'], notes=r['notes']) for r in load_csv('variety_group.csv')]
    awards = [dict(date=r['date'], award=r['award'], item=r['item'], result=r['result'], scope=r['scope']) for r in load_csv('awards.csv')]
    endorsements = [dict(date=r['date'], brand=r['brand'], role=r['role'], notes=r['notes']) for r in load_csv('endorsements.csv')]
    solo = [
        ('马嘉祺', '2022-12-12', '偷', '单曲', '首支个人单曲'), ('马嘉祺', '2023-08-28', '所以开始既定重启的星期一', 'EP', '首张个人EP'),
        ('马嘉祺', '2024-06-17', '蜉蝣', '单曲', '2024WMA年度推荐歌曲TOP10'), ('马嘉祺', '2025-08-26', '写你', '单曲', '抗战胜利80周年致敬英烈主题曲'),
        ('马嘉祺', '2025-12-19', '奇迹航线', 'OST', '电视剧《奇迹》插曲/片尾曲'), ('马嘉祺', '2026-04', '一千一万朵', 'OST', '《月鳞绮纪》花誓曲（日期待核）'),
        ('马嘉祺', '2026-07-27', '唯我论者的独白', '单曲', ''), ('马嘉祺', '2026-07-28', '不退！', 'OST', '动画电影《大唐妖探》主题曲'),
        ('马嘉祺', '2026-09-07', '心室', 'EP', '第二张个人EP'), ('马嘉祺', '2026-11-09', '致年少的自己', '单曲', ''),
        ('马嘉祺', '2026-12', 'One Last Run', 'OST', '电视剧《我们生活在南京》主题曲'),
        ('丁程鑫', '2023-02-24', '一起跳舞吧', '单曲', '首支个人单曲'), ('丁程鑫', '2024-02-29', 'Monster', '单曲', ''),
        ('丁程鑫', '2025-02', '新伤', '单曲', '生日单曲'), ('丁程鑫', '2026-11-30', '人质宝贝', '单曲', '首张个人EP《代号：329》第一首先行曲；12月7日白金单曲认证'),
        ('丁程鑫', '2026-12-28', '99%', '单曲', '首张个人EP《代号：329》第二首先行曲'),
        ('宋亚轩', '2023-03-04', '5:23PM', '单曲', '首支个人原创单曲'), ('宋亚轩', '2024-03-25', '失恋循环', '单曲', ''),
        ('宋亚轩', '2024-12', '体贴', '单曲', '平台标注12-2/12-21（待核）'), ('宋亚轩', '2025-03-03', 'spr.', '单曲', ''),
        ('宋亚轩', '2026-03-09', '无趣生活指南', '单曲', ''), ('宋亚轩', '2026-07-04', '伤不起', '单曲', '翻唱/改编（以平台为准）'),
        ('宋亚轩', '2026-08-15', '一半一半', '单曲', ''),
        ('刘耀文', '2021-09', 'Got You', '单曲', '首支原创个人单曲'), ('刘耀文', '2022', 'Falling You', '单曲', '由你榜双冠/最年轻双冠歌手'),
        ('刘耀文', '2022', '不冬眠', '单曲', ''), ('刘耀文', '2023-04', '耀眼的你', '单曲', ''), ('刘耀文', '2023-08-21', 'FEEL ME', '单曲', ''),
        ('刘耀文', '2023-09-23', 'Blue', '单曲', '生日单曲'), ('刘耀文', '2025-03-24', 'Kill Night 耀', '单曲', ''), ('刘耀文', '2026-07-06', 'UP IT', '单曲', ''),
        ('张真源', '2018-10-22', '光影', '单曲', '首支个人单曲，参与作词'), ('张真源', '2020-05-14', '心桥', '单曲', '词曲独立完成'),
        ('张真源', '2022-09-26', '瑜 (Yú)', '单曲', '与刘耀文、严浩翔等参与词曲'), ('张真源', '2023-04-16', '爱在终局之前', '单曲', ''),
        ('张真源', '2023-10-30', '蝴蝶', '单曲', ''), ('张真源', '2023-12-09', '认输', '合作曲', '与严浩翔'), ('张真源', '2024-02-08', '出渊', '单曲', ''),
        ('张真源', '2024-10-28', '镜花水月', '单曲', ''), ('张真源', '2026-01-08', 'Someone Like You', '单曲', ''),
        ('张真源', '2026-06-30', '相思锁', '单曲', '平台条目（待核）'), ('张真源', '2026-08-04', '无名氏', '单曲', ''),
        ('严浩翔', '2020-05-15', 'For You', '单曲', '写给粉丝'), ('严浩翔', '2020-08-16', '16', '单曲', '自作词曲'), ('严浩翔', '2021-08-16', '尾号6208', '单曲', '由你榜周冠'),
        ('严浩翔', '2021-12-14', 'Y', '单曲', '由你榜周冠'), ('严浩翔', '2022-11-26', 'Right Track', '单曲', '自作词曲'), ('严浩翔', '2023-04-09', 'H', '单曲', ''),
        ('严浩翔', '2023-08-16', 'No Complaints', '单曲', '生日单曲'), ('严浩翔', '2024-04-20', 'Scary Movie I:Gaze', 'EP', '5首；年度20专辑奖/大众选择奖'),
        ('严浩翔', '2026-04-01', 'Scary Movie II: Same Face', 'EP', '6首；含FLY/Shake/Someone to Love'),
        ('贺峻霖', '2018-10-29', '破', '单曲', '首支个人单曲'), ('贺峻霖', '2023-06-15', 'Eyes For You', '单曲', ''),
        ('贺峻霖', '2024-04-09', '缘故', '单曲', '丁世光词曲/郑楠制作'), ('贺峻霖', '2024-11-11', 'Silence', '单曲', ''),
        ('贺峻霖', '2024', '谧境', '单曲', ''), ('贺峻霖', '2025', '残影', '单曲', ''), ('贺峻霖', '2025', '一路繁花', '单曲', '综艺同名主题曲（合唱版）'),
        ('贺峻霖', '2026-10-09', '奇迹', '单曲', '纪念红军长征胜利90周年主题曲'),
    ]
    solo = [dict(member=a, date=b, title=c, type=d, notes=e) for a, b, c, d, e in solo]
    magazines = [
        ('2019-11', '芭莎男士 BAZAAR MEN', '团体/成员', '早期团体封面'), ('2020-06', 'OK! 精彩', '团体/贺峻霖/严浩翔等', '团体封面'),
        ('2020-08', '博客天下', '团体/严浩翔', '团体封面'), ('2021-12', '时尚 COSMOPOLITAN', '七人', '七人专题；摄影 KAI Z FENG 冯志凯'),
        ('2022-05', '环球人物·青年版', '团体', '封面'), ('2022-09', 'T CHINA', '团体', '封面'), ('2023-01', 'marie claire 嘉人', '团体/刘耀文', '开年刊双封面'),
        ('2023-08', 'ELLE 世界时装之苑', '团体', '双封面'), ('2024-05', '智族 GQ', '团体', '封面'), ('2024-11', 'Harper\'s BAZAAR 时尚芭莎', '团体', '封面'),
        ('2026-11', 'marie claire 嘉人', '团体', '双封面'), ('2017-11', '小资 CHIC', '丁程鑫', '早期个人封面'), ('2019-03', '时尚 COSMOPOLITAN', '刘耀文', '早期封面'),
        ('2020-06', 'OK! 精彩', '贺峻霖/严浩翔', '个人封面页'), ('2020-08', '博客天下', '严浩翔', '个人封面页'), ('2023-01', 'marie claire 嘉人', '刘耀文', '开年刊'),
    ]
    magazines = [dict(date=a, title=b, who=c, notes=d) for a, b, c, d in magazines]
    return dict(albums=albums, singles=singles, solo=solo, concerts=concerts, variety=variety, awards=awards,
                endorsements=endorsements, magazines=magazines)


# ---------- HTML templates ----------
ICON_SEARCH = '<svg class="search-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" width="15" height="15"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
ICON_MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>'
ICON_QUICK = {
    'timeline': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="3"/><path d="M16 2v4M8 2v4M3 10h18M8 14h4M8 18h8"/></svg>',
    'members': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    'works': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>',
    'events': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M12 8v4M12 16h.01"/></svg>',
    'library': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>',
    'search': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>',
}
THEME_BOOT = '<script>(function(){try{var t=localStorage.getItem("tnt-theme")||(matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light");document.documentElement.setAttribute("data-theme",t);}catch(e){}})();</script>'


def nav_html(prefix, active):
    items = [('index.html', '首页', 'home'), ('members.html', '成员', 'members'), ('timeline.html', '年表', 'timeline'),
             ('works.html', '作品与演出', 'works'), ('events.html', '事件', 'events'), ('library.html', '资料库', 'library')]
    lis = ''.join('<a class="%s" href="%s%s">%s</a>' % ('active' if k == active else '', prefix, u, t) for u, t, k in items)
    return ('<header class="site-header"><div class="container header-inner">'
            '<a class="logo" href="%sindex.html"><span class="mark">TNT</span><span>时代少年团资料库</span></a>'
            '<nav class="nav">%s</nav>'
            '<div class="header-tools">'
            '<form class="top-search" action="%sindex.html" method="get"><input type="text" name="q" placeholder="搜索资料库…" aria-label="搜索"><button type="submit" aria-label="搜索">%s</button></form>'
            '<button class="theme-toggle" id="theme-toggle" type="button" aria-label="切换主题" title="切换暗夜模式">%s</button>'
            '</div></div></header>') % (prefix, lis, prefix, ICON_SEARCH, ICON_MOON)


def footer_html(prefix):
    return ('<footer class="site-footer"><div class="container">'
            '<div>时代少年团全球资料库 · 资料截点 2026-12-31 · 仅供学习研究</div>'
            '<div>纯静态站点 · 支持浅色/暗夜模式 · 按 <kbd style="background:rgba(255,255,255,.12);padding:1px 6px;border-radius:4px;font-size:11px">/</kbd> 快捷搜索 · <a href="%slibrary.html">资料库</a> · <a href="%sindex.html">首页</a></div>'
            '</div></footer>') % (prefix, prefix)


def page_html(title, desc, prefix, active, body, extra_script='', reading_bar=False):
    bar = '<div class="read-progress" id="read-progress"></div>' if reading_bar else ''
    return ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<title>%s · 时代少年团资料库</title>'
            '<meta name="description" content="%s">'
            '<link rel="icon" href="data:image/svg+xml,%%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 100 100\'%%3E%%3Crect width=\'100\' height=\'100\' rx=\'22\' fill=\'%%23111318\'/%%3E%%3Ctext x=\'50\' y=\'66\' font-size=\'44\' text-anchor=\'middle\' fill=\'%%23ffd21f\' font-family=\'Arial\' font-weight=\'bold\'%%3ETNT%%3C/text%%3E%%3C/svg%%3E">'
            '%s<link rel="stylesheet" href="%sassets/style.css">'
            '</head><body>%s%s<main%s>%s</main>%s<button class="to-top" id="to-top" aria-label="回到顶部">↑</button>'
            '<script src="%sassets/app.js"></script>%s</body></html>') % (
                html.escape(title), html.escape(desc), THEME_BOOT, prefix, bar, nav_html(prefix, active),
                ' class="has-hero"' if active == 'home' else '', body, footer_html(prefix), prefix, extra_script)


def member_card_html(m, prefix=''):
    return ('<a class="card member-card" href="%smembers.html#%s" style="--c:%s;display:block;color:inherit">'
            '<div class="colorbar"></div><div class="m-top"><div class="avatar" style="--c:%s">%s</div>'
            '<div><h3>%s</h3><div class="en"><span class="en-name">%s</span><span class="sep"> · </span><span class="birth">%s</span></div></div></div>'
            '<div class="role">%s</div><p>%s</p>'
            '<div class="facts">%s</div></a>') % (prefix, m['id'], m['color'], m['color'], html.escape(m['name'][0]), html.escape(m['name']),
                                                  html.escape(m['en']), html.escape(m['birth']), html.escape(m['role']),
                                                  html.escape(m['short']), ''.join('<span class="chip">%s</span>' % html.escape(t) for t in m['tags'][:4]))


def main():
    if DOCS.exists():
        shutil.rmtree(DOCS)
    (DOCS / 'pages').mkdir(parents=True)
    (DOCS / 'assets').mkdir(parents=True)
    (DOCS / 'data').mkdir(parents=True)
    for f in ['style.css', 'app.js']:
        shutil.copyfile(ASSETS / f, DOCS / 'assets' / f)

    docs = collect_docs()
    search = []
    for i, d in enumerate(docs):
        body_html, heads, secs = process_doc(d)
        search.extend(secs)
        toc = ''.join('<a class="lv%d" href="#%s">%s</a>' % (h['level'], h['id'], html.escape(h['title'])) for h in heads)
        prev_html = next_html = ''
        if i > 0:
            pd = docs[i - 1]
            prev_html = '<a class="btn ghost" href="%s.html">← %s %s</a>' % (pd['slug'], html.escape(pd['num']), html.escape(pd['title'][:26]))
        if i < len(docs) - 1:
            nd = docs[i + 1]
            next_html = '<a class="btn" href="%s.html">%s %s →</a>' % (nd['slug'], html.escape(nd['num']), html.escape(nd['title'][:26]))
        body = ('<div class="container page-section">'
                '<div class="doc-layout">'
                '<aside class="doc-side"><a class="back" href="../library.html">← 资料库目录</a>'
                '<h4>本页目录</h4>%s</aside>'
                '<article class="doc-main"><span class="doc-badge">%s · %s</span>'
                '<h1>%s</h1><p class="doc-foot">%s 字符 · 约 %s 汉字 · 来源：公开资料整理 · 资料截点 2026-12-31</p>'
                '<details class="toc-mobile"><summary>本页目录 · 点击展开</summary><div class="toc-list">%s</div></details>'
                '%s'
                '<div class="doc-nav">%s<span></span>%s</div>'
                '<p class="doc-foot">发现错误？以官方公告与原始报道为准；传闻/造谣条目已在文中标注。</p>'
                '</article></div></div>') % (toc or '<a href="#top">回到顶部</a>', html.escape(d['num']), html.escape(d['group']),
                                              html.escape(d['title']), f"{d['chars']:,}", f"{d['cjk']:,}", toc or '<a href="#top">回到顶部</a>', body_html, prev_html, next_html)
        page = page_html(d['title'], d['desc'], '../', '', body, reading_bar=True)
        (DOCS / 'pages' / (d['slug'] + '.html')).write_text(page, encoding='utf-8')

    with open(DOCS / 'data' / 'search-index.json', 'w', encoding='utf-8') as f:
        json.dump(search, f, ensure_ascii=False, separators=(',', ':'))

    # site data
    members = []
    for name in MEMBER_ORDER:
        info = MEMBER_INFO[name]
        members.append(dict(info, id=MEMBER_SLUG[name], doc='member-' + MEMBER_SLUG[name], color=MEMBER_COLOR[name],
                            short=info['bio'][:62] + '…'))
    timeline = build_timeline()
    works = build_works()
    controversies = []
    for r in load_csv('controversies.csv'):
        controversies.append(dict(date=r['date'], event=r['event'], type=r['type'], status=r['status'], notes=r['notes']))
    controversies.sort(key=lambda x: x['date'], reverse=True)

    total_chars = sum(d['chars'] for d in docs)
    total_cjk = sum(d['cjk'] for d in docs)
    site = dict(
        stats=dict(docs=len(docs), chars=total_chars, cjk=total_cjk, members=7, albums=4,
                   concerts=len(works['concerts']), controversies=len(controversies), timeline=len(timeline),
                   awards=len(works['awards']), endorsements=len(works['endorsements'])),
        members=members)
    (DOCS / 'data' / 'site.json').write_text(json.dumps(site, ensure_ascii=False), encoding='utf-8')
    (DOCS / 'data' / 'timeline.json').write_text(json.dumps(timeline, ensure_ascii=False), encoding='utf-8')
    (DOCS / 'data' / 'controversies.json').write_text(json.dumps(controversies, ensure_ascii=False), encoding='utf-8')
    (DOCS / 'data' / 'works.json').write_text(json.dumps(works, ensure_ascii=False), encoding='utf-8')
    (DOCS / 'data' / 'docs.json').write_text(json.dumps([{k: d[k] for k in ('num', 'slug', 'title', 'desc', 'group', 'chars', 'cjk')} for d in docs], ensure_ascii=False), encoding='utf-8')

    # ---- index.html ----
    latest = [x for x in timeline if x['date'].startswith('2026')][-14:][::-1]
    latest_html = ''.join('<div class="tl-item%s"><div class="tl-date">%s <span class="chip %s">%s</span></div><div class="tl-body"><div class="ev">%s</div><div class="actors">%s</div></div></div>'
                          % (' cat-event' if x['cat'] == '事件' else (' cat-work' if x['cat'] == '作品' else (' cat-award' if x['cat'] == '奖项' else '')),
                             html.escape(x['date']), 'red' if x['cat'] == '事件' else ('yellow' if x['cat'] == '演出' else ('blue' if x['cat'] == '作品' else ('green' if x['cat'] == '奖项' else ''))),
                             html.escape(x['cat']), html.escape(x['event']), html.escape(x['actors'])) for x in latest)
    feats = [d for d in docs if d['num'] in ('01', '07', '18', '22', '13') or d['slug'].startswith('member-')][:12]
    feat_html = ''.join('<a class="book" href="pages/%s.html"><div class="num">%s</div><div><h3>%s</h3><p>%s</p><div class="meta">%s 字符</div></div></a>' % (d['slug'], html.escape(d['num'] if not d['slug'].startswith('member-') else '08'), html.escape(d['title']), html.escape(d['desc']), f"{d['chars']:,}") for d in feats)
    hero = f'''
<section class="hero"><div class="container">
<span class="kicker"><span class="kicker-dot"></span>资料截点 2026-12-31 · 持续更新</span>
<h1>时代少年团 <span>全球速查资料库</span></h1>
<p class="lead">从 TF 家族练习生、台风少年团到时代少年团 2026 年底：七位成员、四张专辑、全部巡演、综艺影视、代言荣誉与 35+ 起公共事件。搜一个关键词，直达资料库里的那一段。</p>
<div class="stat-row">
  <div class="stat"><b>{len(docs)}</b><small>资料文件</small></div>
  <div class="stat"><b>{total_chars/10000:.1f}万</b><small>字符总量</small></div>
  <div class="stat"><b>{total_cjk/10000:.1f}万</b><small>中文汉字</small></div>
  <div class="stat"><b>7</b><small>成员档案</small></div>
  <div class="stat"><b>{len(timeline)}</b><small>时间线事件</small></div>
  <div class="stat"><b>{len(controversies)}</b><small>争议与事件</small></div>
</div>
<div class="hero-search">{ICON_SEARCH}<input id="hero-search-input" type="text" placeholder="搜索：演唱会、安检、F1、我们生活在南京、马嘉祺、乌托邦、加冠…" autocomplete="off" aria-label="搜索资料库"><span class="kbd-hint">/</span><button id="hero-search-btn" type="button">全站搜索</button></div>
<div class="search-hint"><span>热门速查：</span><a href="index.html?q=上海演唱会">上海演唱会</a><a href="index.html?q=我们生活在南京">我们生活在南京</a><a href="index.html?q=刘耀文">刘耀文</a><a href="index.html?q=MV女主">MV女主</a><a href="index.html?q=重庆冲突">重庆冲突</a><a href="index.html?q=加冠">加冠</a></div>
<div class="search-results" id="search-results"></div>
</div></section>'''
    quick = f'''
<section class="block"><div class="container"><div class="block-head"><div><h2>快速入口</h2><p>按你最想问的问题类型进入</p></div></div>
<div class="grid cols-3">
  <a class="card quick-card" href="timeline.html"><div class="quick-icon">{ICON_QUICK["timeline"]}</div><div><b>时间线 · 哪年哪月发生了什么</b><span>2011—2026 逐月大事记，按年份 / 人物 / 类别筛选</span></div></a>
  <a class="card quick-card" href="members.html"><div class="quick-icon">{ICON_QUICK["members"]}</div><div><b>七位成员速查</b><span>出生、院校、定位、粉丝名、应援色、关键节点</span></div></a>
  <a class="card quick-card" href="works.html"><div class="quick-icon">{ICON_QUICK["works"]}</div><div><b>作品与演出</b><span>四张专辑、团体单曲、个人作品、演唱会、奖项、代言</span></div></a>
  <a class="card quick-card" href="events.html"><div class="quick-icon">{ICON_QUICK["events"]}</div><div><b>争议与公共事件</b><span>35+ 起事件：起因、回应、结果、是否辟谣</span></div></a>
  <a class="card quick-card" href="library.html"><div class="quick-icon">{ICON_QUICK["library"]}</div><div><b>全部资料文件</b><span>00—27 号文件：编年史、专题、FAQ、来源、原始文献</span></div></a>
  <a class="card quick-card" href="index.html?q=演唱会"><div class="quick-icon">{ICON_QUICK["search"]}</div><div><b>关键词直达</b><span>输入任意关键词，秒级检索全库 985 个段落</span></div></a>
</div></div></section>'''
    more_member_card = ('<a class="card member-card-more" href="pages/doc-09.html">'
                        '<div><span class="chip dark">TEAM · 21组关系</span>'
                        '<h3>全员关系与对比</h3>'
                        '<p>查看 21 对成员组合、合作舞台、团魂名场面与七人基础数据总表。</p></div>'
                        '<span class="more-cta">进入成员关系档案 →</span></a>')
    members_sec = '<section class="block"><div class="container"><div class="block-head"><div><h2>七位成员</h2><p>点击卡片看速查档案，或进入完整成员档案</p></div><a class="btn ghost" href="members.html">全部成员 →</a></div><div class="grid cols-4">%s%s</div></div></section>' % (''.join(member_card_html(m) for m in members), more_member_card)
    latest_sec = '<section class="block"><div class="container"><div class="block-head"><div><h2>2026 最新事件</h2><p>最近的演出、作品、事件与回应</p></div><a class="btn ghost" href="timeline.html?year=2026">完整年表 →</a></div><div class="timeline" style="padding-left:22px">%s</div></div></section>' % latest_html
    feat_sec = '<section class="block"><div class="container"><div class="block-head"><div><h2>精选文件</h2><p>第一次来？从这些核心档案开始</p></div><a class="btn ghost" href="library.html">全部 %d 个文件 →</a></div><div class="bookshelf">%s</div></div></section>' % (len(docs), feat_html)
    disclaimer = '<section class="block"><div class="container"><div class="callout"><b>资料口径：</b>事实以官方公告、政府通报、平台目录与主流媒体为准；争议事件区分“事实 / 报道 / 传闻（已辟谣）”，不推测私生活，不把角色当本人。发现错误请以原始来源为准。</div></div></section>'
    index_body = hero + quick + members_sec + latest_sec + feat_sec + disclaimer
    (DOCS / 'index.html').write_text(page_html('首页', '时代少年团全球速查资料库：成员、年表、作品、演唱会、争议事件与资料来源', './', 'home', index_body), encoding='utf-8')

    # ---- members.html ----
    tbl_rows = ''.join('<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                       % (html.escape(m['name']), html.escape(m['birth']), html.escape(m['birthplace']), html.escape(m['height']),
                          html.escape(m['education']), html.escape(m['role']), html.escape(m['fan_name']), html.escape(m['color_name']),
                          html.escape(m['rank'])) for m in members)
    members_body = f'''
<section class="container page-section">
<div class="page-banner"><span class="kicker-pill">MEMBERS · 7 人完整档案</span><h1>七位成员速查</h1><p>点击任意成员卡片查看速查档案（含关键节点、视觉锚点与时间线入口）</p></div>
<div class="grid cols-4" id="members-grid"><div class="notice">正在加载成员数据…（如无法加载，请直接查看下方表格）</div></div>
<div class="block-head" style="margin-top:34px"><div><h2>成员基础数据表</h2><p>出生、院校、定位、粉丝名与成团名次一览</p></div></div>
<div class="scroll-hint">← 左右滑动查看完整表格 →</div>
<div class="table-wrap"><table class="data"><thead><tr><th>成员</th><th>生日</th><th>出生地</th><th>身高</th><th>院校</th><th>队内定位</th><th>粉丝名</th><th>应援色</th><th>成团名次</th></tr></thead><tbody>{tbl_rows}</tbody></table></div>
<div class="callout" style="margin-top:18px"><b>阅读提示：</b>“队内定位”为媒体与粉丝常用说法，不是合同意义上的分工；身高/应援色等公开资料不同来源略有差异。每位成员的完整档案（生平、作品、荣誉、事件、生图提示词）在 <a href="library.html">资料库 → 08 成员档案</a>。</div>
</section>
<div class="modal-backdrop" id="member-modal"><div class="modal"><div class="modal-head"></div><div class="modal-body"></div></div></div>'''
    (DOCS / 'members.html').write_text(page_html('成员速查', '时代少年团七位成员：马嘉祺、丁程鑫、宋亚轩、刘耀文、张真源、严浩翔、贺峻霖', './', 'members', members_body), encoding='utf-8')

    # ---- timeline.html ----
    tl_body = '''
<section class="container page-section">
<div class="page-banner"><span class="kicker-pill">TIMELINE · 2011—2026</span><h1>时间线 · 年表速查</h1><p>从 TF 家族练习生到 2026-12-31 团体与成员大事；可按年份、人物、类别与关键词筛选</p></div>
<div class="filters"><input type="text" id="timeline-q" placeholder="搜索事件，如：演唱会 / 专辑 / 高考 / 代言 / 我们生活在南京"><select id="cat-filters" aria-label="类别"></select><select id="actor-select" aria-label="人物"></select><span class="count" id="timeline-count"></span></div>
<div class="year-jump" id="year-jump"></div>
<div id="timeline-root"><div class="notice">正在加载时间线…</div></div>
<div class="callout" style="margin-top:18px"><b>说明：</b>本页为速查版（共 %d 条）；逐月完整版见 <a href="pages/doc-14.html">14_逐月大事记</a>，带考据的编年史见 <a href="pages/doc-01.html">01_编年史</a>。传闻/造谣类事件在事件档案中标注状态。</div>
</section>''' % len(timeline)
    (DOCS / 'timeline.html').write_text(page_html('时间线', '时代少年团 2011—2026 年表速查', './', 'timeline', tl_body), encoding='utf-8')

    # ---- works.html ----
    tabs = [('albums', '专辑'), ('singles', '团体单曲'), ('solo', '成员作品'), ('concerts', '演唱会'), ('variety', '团综'), ('awards', '奖项'), ('endorsements', '代言'), ('magazines', '杂志')]
    tabs_html = ''.join('<button class="tab%s" data-tab="%s" type="button">%s</button>' % (' active' if i == 0 else '', k, t) for i, (k, t) in enumerate(tabs))
    panels = ''.join('<div class="panel" id="panel-%s" style="display:none"></div>' % k for k, _ in tabs)
    works_body = '''
<section class="container page-section">
<div class="page-banner"><span class="kicker-pill">WORKS · 八大分类</span><h1>作品与演出速查</h1><p>专辑曲目、团体单曲、个人作品、历次演唱会、团综、奖项、代言与杂志</p></div>
<div class="filters"><input type="text" id="works-q" placeholder="在当前分类中筛选，如：乌托邦 / 2026 / 上海 / 单曲 / 星光大赏"><span class="count" id="works-count"></span></div>
<div class="tabs" id="works-tabs">%s</div>
<div class="notice" id="works-loading">正在加载作品数据…</div><div id="works-root">%s</div>
<div class="callout" style="margin-top:18px"><b>完整版：</b>含曲目解读与嘉宾/花絮见 <a href="pages/doc-03.html">03_音乐作品全目录</a>、<a href="pages/doc-04.html">04_演唱会与舞台全记录</a>、<a href="pages/doc-05.html">05_综艺影视与纪录片全记录</a>、<a href="pages/doc-27.html">27_演唱会歌单</a>。</div>
</section>''' % (tabs_html, panels)
    (DOCS / 'works.html').write_text(page_html('作品与演出', '时代少年团专辑、单曲、演唱会、综艺、奖项与代言速查', './', 'works', works_body), encoding='utf-8')

    # ---- events.html ----
    ev_body = '''
<section class="container page-section">
<div class="page-banner"><span class="kicker-pill">EVENTS · 争议与公共事件</span><h1>争议与公共事件</h1><p>35+ 起公开事件：版权、私生、高考、集资、MV女主、安检、名创优品、重庆冲突、F1 等</p></div>
<div class="filters"><input type="text" id="events-q" placeholder="搜索事件，如：安检 / 造谣 / F1 / 追尾"><select id="events-year" aria-label="年份"></select><select id="events-type" aria-label="类型"></select><span class="count" id="events-count"></span></div>
<div class="grid cols-3" id="events-root"><div class="notice">正在加载事件数据…</div></div>
<div class="callout" style="margin-top:18px"><b>重要：</b>“已否认/已辟谣/已道歉”等状态来自公开报道与官方声明；本页只是索引，详细经过、各方回应与来源见 <a href="pages/doc-07.html">07_争议与公共事件全档案</a>。请勿把谣言当事实传播。</div>
</section>'''
    (DOCS / 'events.html').write_text(page_html('争议与事件', '时代少年团争议与公共事件速查', './', 'events', ev_body), encoding='utf-8')

    # ---- library.html ----
    lib_body = '''
<section class="container page-section">
<div class="page-banner"><span class="kicker-pill">LIBRARY · 全部 34 份档案</span><h1>资料库 · 全部文件</h1><p>从 00 总览到 27 歌单，以及七份成员档案；点击进入全文阅读</p></div>
<div class="filters"><input type="text" id="library-q" placeholder="筛选文件标题/简介，如：成员 / 争议 / FAQ / 英文"><span class="count" id="library-count"></span></div>
<div id="library-root"><div class="notice">正在加载资料目录…</div></div>
<div class="callout" style="margin-top:18px"><b>提示：</b>文件全文较长，建议使用浏览器 Ctrl+F 或首页搜索（按 <kbd>/</kbd> 快捷聚焦）。原始文献汇编（13）体量最大，用于核对原文。</div>
</section>'''
    (DOCS / 'library.html').write_text(page_html('资料库', '时代少年团全球资料库全部文件目录', './', 'library', lib_body), encoding='utf-8')

    # ---- 404 ----
    body404 = '''<section class="container" style="padding:80px 20px;text-align:center"><h1 style="font-size:68px;margin:0;font-weight:900">404</h1><p style="color:var(--muted);margin:10px 0 22px">这个页面不存在或已移动。</p><p style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap"><a class="btn" href="index.html">回到首页</a> <a class="btn ghost" href="timeline.html">看时间线</a> <a class="btn ghost" href="library.html">资料库目录</a></p></section>'''
    p404 = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>404 · 时代少年团资料库</title>'
            + THEME_BOOT + '<link rel="stylesheet" href="/assets/style.css"><link rel="stylesheet" href="assets/style.css"></head><body>'
            + nav_html('./', '') + body404 + footer_html('./') + '<script src="assets/app.js"></script></body></html>')
    (DOCS / '404.html').write_text(p404, encoding='utf-8')

    # ---- pages cleanup: remove notice via JS? keep simple: app.js hides #works-loading after render ----
    (DOCS / '.nojekyll').write_text('', encoding='utf-8')
    (DOCS / 'robots.txt').write_text('User-agent: *\nAllow: /\n', encoding='utf-8')
    print('docs:', len(docs), 'pages; search sections:', len(search), 'timeline:', len(timeline), 'chars:', total_chars)


if __name__ == '__main__':
    main()

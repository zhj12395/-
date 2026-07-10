from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import pandas as pd
from datetime import datetime

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    title_slide(prs)
    project_objectives(prs)
    completed_tasks(prs)
    team分工(prs)
    problems_solutions(prs)
    next_steps(prs)
    summary_slide(prs)

    prs.save('中期工作汇报.pptx')
    print("PPT已保存到: 中期工作汇报.pptx")

def add_title_slide(prs, title, subtitle=""):
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)

    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0, 102, 204)
    shape.line.fill.background()

    left = Inches(0.5)
    top = Inches(2.5)
    width = prs.slide_width - Inches(1)
    height = Inches(2)

    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)
    p.alignment = PP_ALIGN.CENTER

    if subtitle:
        top2 = Inches(4.5)
        txBox2 = slide.shapes.add_textbox(left, top2, width, height)
        tf2 = txBox2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = subtitle
        p2.font.size = Pt(24)
        p2.font.color.rgb = RGBColor(200, 200, 200)
        p2.alignment = PP_ALIGN.CENTER

    return slide

def add_content_slide(prs, title, bullet_points):
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)

    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.2)
    )
    header.fill.solid()
    header.fill.fore_color.rgb = RGBColor(0, 102, 204)
    header.line.fill.background()

    left = Inches(0.5)
    top = Inches(0.3)
    width = prs.slide_width - Inches(1)
    height = Inches(0.8)

    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = RGBColor(255, 255, 255)

    content_top = Inches(1.5)
    content_left = Inches(0.7)
    content_width = prs.slide_width - Inches(1.4)
    content_height = Inches(5.5)

    txBox2 = slide.shapes.add_textbox(content_left, content_top, content_width, content_height)
    tf2 = txBox2.text_frame
    tf2.word_wrap = True

    for i, point in enumerate(bullet_points):
        if i == 0:
            p = tf2.paragraphs[0]
        else:
            p = tf2.add_paragraph()
        p.text = "* " + point
        p.font.size = Pt(22)
        p.font.color.rgb = RGBColor(50, 50, 50)
        p.space_after = Pt(14)

    return slide

def title_slide(prs):
    add_title_slide(prs,
        "房源信息爬取与可视化分析系统",
        "中期工作汇报 | 2026年05月06日")

def project_objectives(prs):
    points = [
        "项目名称：房源信息爬取与可视化分析系统",
        "项目目标：实现房源网站数据的自动爬取、存储与可视化展示",
        "爬取目标网站：https://beijing.anjuke.com/sale/",
        "核心功能模块：",
        "    - 数据爬取模块（spider.py）：实现网页数据抓取",
        "    - 可视化模块（visualization.py）：生成交互式地图",
        "    - 报告生成模块（report.py）：输出数据分析报告",
        "技术栈：Python + Requests + BeautifulSoup + Folium + Pandas"
    ]
    add_content_slide(prs, "一、项目目标及内容", points)

def completed_tasks(prs):
    points = [
        "[已完成] 数据爬取功能",
        "    - 成功实现对安居客网站的数据爬取",
        "    - 抓取房源信息：标题、价格、面积、户型、区域等",
        "    - 完成71条真实房源数据的采集",
        "[已完成] 数据存储功能",
        "    - 使用CSV格式存储爬取的数据",
        "    - 自动保存原始数据和处理后的数据",
        "[已完成] 地图可视化功能",
        "    - 使用Folium生成交互式地图",
        "    - 标注房源位置、工作地点及5公里范围圈",
        "[已完成] 分析报告功能",
        "    - 自动生成数据统计分析报告",
        "    - 包含区域分布、户型分析、价格区间等"
    ]
    add_content_slide(prs, "二、已完成的任务及阶段性成果", points)

def team分工(prs):
    points = [
        "[项目成员] 张三（项目负责人）",
        "    - 负责项目整体架构设计与任务分配",
        "    - 完成核心爬虫代码开发与调试",
        "    - 完成可视化模块的集成与优化",
        "[完成情况]",
        "    - 爬虫功能：100% - 成功实现数据爬取",
        "    - 可视化功能：100% - 地图展示正常",
        "    - 报告功能：100% - 分析报告生成正常",
        "    - 文档撰写：80% - 正在完善中",
        "[代码管理] 使用Git进行版本控制"
    ]
    add_content_slide(prs, "三、成员分工及完成情况", points)

def problems_solutions(prs):
    points = [
        "[问题1] 安居客网站结构变化导致解析失败",
        "    原因：网站更新后HTML标签结构发生变化",
        "    解决：通过分析网页源码，定位正确的标签class属性",
        "[问题2] 房源标题显示为unknown",
        "    原因：标题标签选择器不匹配",
        "    解决：修改为class=property-content-title-name",
        "[问题3] Unicode编码错误",
        "    原因：Windows控制台无法显示特殊符号",
        "    解决：将特殊符号替换为OK、XX等普通字符",
        "[问题4] 地图缺少距离数据列",
        "    原因：未提前计算房源到工作地点的距离",
        "    解决：在可视化函数中添加距离计算逻辑"
    ]
    add_content_slide(prs, "四、遇到的问题及解决办法", points)

def next_steps(prs):
    points = [
        "[下一步计划]",
        "    - 增加多城市数据爬取功能（北京、上海、广州、深圳等）",
        "    - 添加房源详情页爬取，获取更多字段信息",
        "    - 实现定时自动爬取功能",
        "[预期成果]",
        "    - 形成覆盖更多城市的房源数据库",
        "    - 提供更丰富的数据分析和预测功能",
        "    - 输出完整的项目技术文档和用户手册",
        "[时间安排]",
        "    - 第2-3周：扩展爬取范围，完善数据采集",
        "    - 第4周：数据分析功能开发",
        "    - 第5周：系统集成测试与文档编写"
    ]
    add_content_slide(prs, "五、下一步的计划及预期成果", points)

def summary_slide(prs):
    add_title_slide(prs,
        "汇报完毕，感谢聆听！",
        "欢迎各位老师批评指正")

if __name__ == "__main__":
    create_presentation()

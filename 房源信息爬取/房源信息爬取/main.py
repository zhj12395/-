import os
import subprocess
import sys
import webbrowser

def install_dependencies():
    """安装依赖库"""
    print("="*50)
    print("      安装必要依赖")
    print("="*50)
    
    dependencies = [
        'requests',
        'beautifulsoup4',
        'pandas',
        'folium',
        'openpyxl'
    ]
    
    for dep in dependencies:
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', dep])
            print(f"✓ 成功安装 {dep}")
        except subprocess.CalledProcessError:
            print(f"✗ 安装 {dep} 失败，请手动安装")

def run_spider():
    """运行爬虫脚本"""
    print("\n" + "="*50)
    print("      运行房源爬取程序")
    print("="*50)
    subprocess.run([sys.executable, 'spider.py'])

def run_visualization():
    """运行可视化脚本"""
    print("\n" + "="*50)
    print("      打开可视化网页")
    print("="*50)
    html_file = os.path.join(os.path.dirname(__file__), '可视化.html')
    if os.path.exists(html_file):
        webbrowser.open(f'file:///{html_file}')
        print(f"已打开: 可视化.html")
    else:
        print("错误：未找到可视化.html文件")

def run_report():
    """运行报告生成脚本"""
    print("\n" + "="*50)
    print("      运行分析报告程序")
    print("="*50)
    subprocess.run([sys.executable, 'report.py'])

def main():
    """主函数"""
    print("="*60)
    print("           房源信息爬取与可视化分析系统")
    print("="*60)
    print("  功能：爬取房源信息 → 地图可视化 → 生成分析报告")
    print("="*60)
    
    # 选择是否安装依赖
    while True:
        choice = input("\n是否需要安装依赖库？(y/n): ").strip().lower()
        if choice in ['y', 'n']:
            break
        print("请输入 y 或 n")
    
    if choice == 'y':
        install_dependencies()
    
    # 执行完整流程
    print("\n开始执行完整流程...")
    
    # 1. 爬取数据
    run_spider()
    
    # 2. 地图可视化
    run_visualization()
    
    # 3. 生成报告
    run_report()
    
    print("\n" + "="*60)
    print("           所有任务已完成！")
    print("="*60)
    print("生成的文件：")
    print("  • 房源数据.csv - 原始房源数据")
    print("  • 房源数据_带距离.csv - 包含距离信息的数据")
    print("  • 可视化.html - 交互式可视化网页")
    print("  • 房源分析报告.txt - 分析报告")
    print("="*60)

if __name__ == "__main__":
    main()
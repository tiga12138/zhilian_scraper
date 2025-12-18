"""
使用示例 - 智联招聘爬虫
"""
from zhilian_scraper import ZhilianScraper


def example_basic():
    """基本使用示例"""
    scraper = ZhilianScraper()
    
    # 搜索单个城市的职位
    jobs = scraper.search_jobs('python', '济南', max_pages=5)
    
    print(f"获取到 {len(jobs)} 条职位信息")
    print(jobs)
    for job in jobs[:5]:  # 只显示前5条
        print(f"\n职位: {job.get('职位名称')}")
        print(f"公司: {job.get('公司名称')}")
        print(f"薪资: {job.get('薪资')}")
        print(f"地点: {job.get('工作地点')}")


def example_multiple_cities():
    """多城市搜索示例"""
    scraper = ZhilianScraper()
    
    keyword = 'python'
    cities = ['济南', '青岛']
    
    all_jobs = []
    for city in cities:
        print(f"\n正在搜索 {city} 的 {keyword} 职位...")
        jobs = scraper.search_jobs(keyword, city, max_pages=10)
        all_jobs.extend(jobs)
        print(f"{city} 找到 {len(jobs)} 条职位")
    
    # 去重
    seen = set()
    unique_jobs = []
    for job in all_jobs:
        key = (job.get('职位名称', ''), job.get('公司名称', ''))
        if key not in seen and key[0]:
            seen.add(key)
            unique_jobs.append(job)
    
    # 保存
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    scraper.save_to_excel(unique_jobs, f'jobs_{timestamp}.xlsx')
    scraper.save_to_json(unique_jobs, f'jobs_{timestamp}.json')
    
    print(f"\n总共获取 {len(unique_jobs)} 条不重复职位")


def example_custom_search():
    """自定义搜索示例"""
    scraper = ZhilianScraper()
    
    # 可以搜索其他关键词
    keywords = ['python开发', 'python工程师', 'python后端']
    city = '济南'
    
    all_jobs = []
    for keyword in keywords:
        jobs = scraper.search_jobs(keyword, city, max_pages=3)
        all_jobs.extend(jobs)
        print(f"关键词 '{keyword}': {len(jobs)} 条职位")
    
    print(f"\n总共: {len(all_jobs)} 条职位")


if __name__ == '__main__':
    # 运行示例
    print("=== 基本使用示例 ===")
    example_basic()
    
    print("\n\n=== 多城市搜索示例 ===")
    example_multiple_cities()


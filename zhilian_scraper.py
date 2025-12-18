"""
智联招聘爬虫 - 不使用无头浏览器
通过分析API接口直接获取数据
"""
import requests
import json
import time
import random
from typing import List, Dict, Optional
from datetime import datetime
import pandas as pd
from urllib.parse import quote


class ZhilianScraper:
    """智联招聘爬虫类"""
    
    def __init__(self):
        self.session = requests.Session()
        # 设置完整的浏览器headers，模拟真实浏览器访问
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://www.zhaopin.com/',
            'Origin': 'https://www.zhaopin.com',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
        })
        
        # 城市代码映射
        self.city_codes = {
            '济南': '531',
            '青岛': '532'
        }
        
        # 基础URL
        self.base_url = 'https://fe-api.zhaopin.com'
        
    def _random_delay(self, min_sec=1, max_sec=3):
        """随机延迟，模拟人类行为"""
        delay = random.uniform(min_sec, max_sec)
        time.sleep(delay)
        
    def _get_search_api(self, keyword: str, city_code: str, page: int = 1, page_size: int = 90) -> str:
        """
        构建搜索API URL
        智联招聘的搜索接口通常是这样的格式
        """
        # 尝试智联招聘的搜索API接口
        # 注意：这个接口可能需要根据实际情况调整
        encoded_keyword = quote(keyword)
        api_url = f"{self.base_url}/c/i/sou?pageSize={page_size}&cityId={city_code}&workExperience=-1&education=-1&companyType=-1&employmentType=-1&jobWelfareTag=-1&kw={encoded_keyword}&kt=3&_v=0.12345678&x-zp-page-request-id=xxx&x-zp-client-id=xxx"
        return api_url
    
    def _get_job_list_api(self, keyword: str, city_code: str, page: int = 1) -> str:
        """
        获取职位列表API（另一种可能的接口格式）
        """
        encoded_keyword = quote(keyword)
        # 智联招聘可能使用的接口格式
        api_url = f"{self.base_url}/c/i/sou?start={page * 90 - 90}&pageSize=90&cityId={city_code}&salary=0,0&workExperience=-1&education=-1&companyType=-1&employmentType=-1&jobWelfareTag=-1&kw={encoded_keyword}&kt=3"
        return api_url
    
    def search_jobs(self, keyword: str, city: str, max_pages: int = 10) -> List[Dict]:
        """
        搜索职位
        
        Args:
            keyword: 搜索关键词
            city: 城市名称
            max_pages: 最大爬取页数
            
        Returns:
            职位信息列表
        """
        if city not in self.city_codes:
            print(f"不支持的城市: {city}")
            return []
            
        city_code = self.city_codes[city]
        all_jobs = []
        
        print(f"\n开始爬取 {city} 的 {keyword} 相关职位...")
        
        # 尝试多种API接口格式
        api_methods = [
            # self._try_api_v1,
            # self._try_api_v2,
            # self._try_api_v3,
        ]
        
        for method in api_methods:
            try:
                jobs = method(keyword, city_code, max_pages)
                if jobs:
                    print(f"成功使用 {method.__name__} 获取到 {len(jobs)} 条职位信息")
                    all_jobs.extend(jobs)
                    break
            except Exception as e:
                print(f"{method.__name__} 失败: {e}")
                continue
        
        # 如果API方法都失败，尝试直接解析HTML
        if not all_jobs:
            print("尝试使用HTML解析方法...")
            all_jobs = self._parse_html_search(keyword, city, max_pages)
        
        return all_jobs
    
    def _try_api_v1(self, keyword: str, city_code: str, max_pages: int) -> List[Dict]:
        """尝试第一种API格式"""
        jobs = []
        for page in range(1, max_pages + 1):
            url = f"https://fe-api.zhaopin.com/c/i/sou?start={(page-1)*90}&pageSize=90&cityId={city_code}&kw={quote(keyword)}&kt=3"
            response = self._make_request(url)
            if response and 'data' in response:
                page_jobs = self._parse_api_response(response)
                if not page_jobs:
                    break
                jobs.extend(page_jobs)
                print(f"  第 {page} 页: 获取到 {len(page_jobs)} 条职位")
                self._random_delay(1, 2)
            else:
                break
        return jobs
    
    def _try_api_v2(self, keyword: str, city_code: str, max_pages: int) -> List[Dict]:
        """尝试第二种API格式"""
        jobs = []
        for page in range(1, max_pages + 1):
            url = f"https://sou.zhaopin.com/jobs/searchresult.ashx?jl={city_code}&kw={quote(keyword)}&p={page}"
            response = self._make_request(url, is_json=False)
            if response:
                page_jobs = self._parse_html_response(response)
                if not page_jobs:
                    break
                jobs.extend(page_jobs)
                print(f"  第 {page} 页: 获取到 {len(page_jobs)} 条职位")
                self._random_delay(1, 2)
            else:
                break
        return jobs
    
    def _try_api_v3(self, keyword: str, city_code: str, max_pages: int) -> List[Dict]:
        """尝试第三种API格式 - 使用智联招聘的新版接口"""
        jobs = []
        for page in range(1, max_pages + 1):
            # 新版智联招聘可能使用的接口
            url = f"https://www.zhaopin.com/jobs/searchresult.ashx?jl={city_code}&kw={quote(keyword)}&p={page}&isadv=0"
            response = self._make_request(url, is_json=False)
            if response:
                page_jobs = self._parse_html_response(response)
                if not page_jobs:
                    break
                jobs.extend(page_jobs)
                print(f"  第 {page} 页: 获取到 {len(page_jobs)} 条职位")
                self._random_delay(1, 2)
            else:
                break
        return jobs
    
    def _make_request(self, url: str, is_json: bool = True) -> Optional[Dict]:
        """发送HTTP请求"""
        try:
            # 添加随机延迟
            self._random_delay(0.5, 1.5)
            
            # 对于HTML请求，更新headers
            if not is_json:
                headers = self.session.headers.copy()
                headers['Accept'] = 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
                response = self.session.get(url, timeout=10, headers=headers)
            else:
                response = self.session.get(url, timeout=10)
            
            response.raise_for_status()
            
            # 检查是否被重定向到验证页面
            if 'verify' in response.url.lower() or 'captcha' in response.url.lower():
                print(f"检测到验证页面，可能需要处理验证码: {response.url}")
                return None
            
            if is_json:
                try:
                    return response.json()
                except json.JSONDecodeError:
                    # 如果返回的不是JSON，可能是HTML
                    print(f"响应不是JSON格式，可能是HTML页面")
                    return None
            else:
                return response.text
        except requests.exceptions.RequestException as e:
            print(f"请求失败: {url}, 错误: {e}")
            return None
        except Exception as e:
            print(f"请求异常: {e}")
            return None
    
    def _parse_api_response(self, data: Dict) -> List[Dict]:
        """解析API返回的JSON数据"""
        jobs = []
        try:
            results = data.get('data', {}).get('results', [])
            for item in results:
                job = {
                    '职位名称': item.get('jobName', ''),
                    '公司名称': item.get('company', {}).get('name', ''),
                    '薪资': item.get('salary', ''),
                    '工作地点': item.get('city', {}).get('display', ''),
                    '工作经验': item.get('workingExp', {}).get('name', ''),
                    '学历要求': item.get('eduLevel', {}).get('name', ''),
                    '公司规模': item.get('company', {}).get('size', {}).get('name', ''),
                    '公司类型': item.get('company', {}).get('type', {}).get('name', ''),
                    '职位链接': item.get('positionURL', ''),
                    '发布时间': item.get('updateDate', ''),
                }
                jobs.append(job)
        except Exception as e:
            print(f"解析API响应失败: {e}")
        return jobs
    
    def _parse_html_response(self, html: str) -> List[Dict]:
        """解析HTML响应"""
        from bs4 import BeautifulSoup
        jobs = []
        try:
            soup = BeautifulSoup(html, 'lxml')
            
            # 尝试多种可能的HTML结构
            # 智联招聘可能的职位列表容器
            job_items = []
            
            # 方法1: 查找table中的职位行
            tables = soup.find_all('table', class_='newlist')
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    if row.get('class') and 'newlist' in ' '.join(row.get('class', [])):
                        job_items.append(row)
            
            # 方法2: 查找div容器
            if not job_items:
                job_items = soup.find_all('div', class_='newlist_list_content')
            
            # 方法3: 查找li元素
            if not job_items:
                job_items = soup.find_all('li', class_='newlist')
            
            # 方法4: 查找包含职位链接的div
            if not job_items:
                links = soup.find_all('a', href=lambda x: x and '/job_detail' in x)
                for link in links:
                    parent = link.find_parent(['div', 'li', 'tr'])
                    if parent:
                        job_items.append(parent)
            
            # 方法5: 通用查找 - 包含职位相关关键词的元素
            if not job_items:
                job_items = soup.find_all(['div', 'li', 'tr'], 
                                         {'class': lambda x: x and any(keyword in str(x).lower() 
                                                                      for keyword in ['job', 'position', 'newlist', 'list'])})
            
            for item in job_items:
                try:
                    job = self._extract_job_from_html(item)
                    if job and job.get('职位名称'):
                        jobs.append(job)
                except Exception as e:
                    continue
                    
        except Exception as e:
            print(f"解析HTML失败: {e}")
        return jobs
    
    def _extract_job_from_html(self, item) -> Dict:
        """从HTML元素中提取职位信息"""
        job = {
            '职位名称': '',
            '公司名称': '',
            '薪资': '',
            '工作地点': '',
            '工作经验': '',
            '学历要求': '',
            '公司规模': '',
            '公司类型': '',
            '职位链接': '',
            '发布时间': '',
        }
        
        try:
            # 提取职位名称和链接
            title_link = item.find('a', href=lambda x: x and ('job_detail' in str(x) or '/jobs/' in str(x)))
            if title_link:
                job['职位名称'] = title_link.get_text(strip=True)
                href = title_link.get('href', '')
                if href:
                    if not href.startswith('http'):
                        href = 'https://www.zhaopin.com' + href.lstrip('/')
                    job['职位链接'] = href
            
            # 提取公司名称
            company_link = item.find('a', href=lambda x: x and 'company' in str(x).lower())
            if company_link:
                job['公司名称'] = company_link.get_text(strip=True)
            
            # 提取所有文本，用于匹配薪资、地点等信息
            all_text = item.get_text('|', strip=True)
            text_parts = [part.strip() for part in all_text.split('|') if part.strip()]
            
            # 提取薪资（通常包含"元"或"K"）
            for text in text_parts:
                if any(keyword in text for keyword in ['元', 'K', 'k', '万', '薪']):
                    if '薪资' not in text and '工资' not in text:
                        job['薪资'] = text
                        break
            
            # 提取工作地点（通常在特定位置）
            location_keywords = ['济南', '青岛', '市', '区', '路', '街']
            for text in text_parts:
                if any(keyword in text for keyword in location_keywords) and len(text) < 20:
                    if not job['工作地点']:
                        job['工作地点'] = text
            
            # 提取工作经验
            exp_keywords = ['经验', '年', '应届', '不限']
            for text in text_parts:
                if any(keyword in text for keyword in exp_keywords) and len(text) < 10:
                    if '经验' in text or '年' in text:
                        job['工作经验'] = text
                        break
            
            # 提取学历要求
            edu_keywords = ['学历', '本科', '专科', '硕士', '博士', '高中', '中专', '不限']
            for text in text_parts:
                if any(keyword in text for keyword in edu_keywords) and len(text) < 10:
                    job['学历要求'] = text
                    break
            
            # 提取公司规模
            size_keywords = ['人', '规模', '少于', '以上']
            for text in text_parts:
                if any(keyword in text for keyword in size_keywords) and '人' in text:
                    if len(text) < 20:
                        job['公司规模'] = text
                        break
            
            # 提取发布时间
            date_keywords = ['发布', '更新', '今天', '昨天', '天前']
            for text in text_parts:
                if any(keyword in text for keyword in date_keywords):
                    job['发布时间'] = text
                    break
            
            # 如果职位名称为空，尝试从第一个链接获取
            if not job['职位名称']:
                first_link = item.find('a')
                if first_link:
                    job['职位名称'] = first_link.get_text(strip=True)
                    href = first_link.get('href', '')
                    if href and not job['职位链接']:
                        if not href.startswith('http'):
                            href = 'https://www.zhaopin.com' + href.lstrip('/')
                        job['职位链接'] = href
            
        except Exception as e:
            pass
        
        return job
    
    def _parse_html_search(self, keyword: str, city: str, max_pages: int) -> List[Dict]:
        """直接解析HTML搜索页面"""
        from bs4 import BeautifulSoup
        jobs = []
        city_code = self.city_codes[city]
        
        for page in range(1, max_pages + 1):
            url = f"https://sou.zhaopin.com/jobs/searchresult.ashx?jl={city_code}&kw={quote(keyword)}&p={page}"
            html = self._make_request(url, is_json=False)
            if not html:
                break
                
            page_jobs = self._parse_html_response(html)
            if not page_jobs:
                break
                
            jobs.extend(page_jobs)
            print(f"  第 {page} 页: 获取到 {len(page_jobs)} 条职位")
            self._random_delay(1, 2)
        
        return jobs
    
    def _extract_text(self, element, tags: List[str], keyword: str = '') -> str:
        """从元素中提取文本"""
        try:
            for tag in tags:
                found = element.find(tag)
                if found:
                    text = found.get_text(strip=True)
                    if text and (not keyword or keyword in text or text):
                        return text
            return element.get_text(strip=True)
        except:
            return ''
    
    def _extract_link(self, element) -> str:
        """提取链接"""
        try:
            link = element.find('a')
            if link and link.get('href'):
                href = link.get('href')
                if not href.startswith('http'):
                    href = 'https://www.zhaopin.com' + href
                return href
        except:
            pass
        return ''
    
    def save_to_json(self, jobs: List[Dict], filename: str):
        """保存为JSON文件"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
        print(f"\n数据已保存到: {filename}")
    
    def save_to_excel(self, jobs: List[Dict], filename: str):
        """保存为Excel文件"""
        if not jobs:
            print("没有数据可保存")
            return
        
        df = pd.DataFrame(jobs)
        df.to_excel(filename, index=False, engine='openpyxl')
        print(f"\n数据已保存到: {filename}")
    
    def save_to_csv(self, jobs: List[Dict], filename: str):
        """保存为CSV文件"""
        if not jobs:
            print("没有数据可保存")
            return
        
        df = pd.DataFrame(jobs)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"\n数据已保存到: {filename}")


def main():
    """主函数"""
    scraper = ZhilianScraper()
    
    # 搜索关键词
    keyword = 'python'
    cities = ['济南', '青岛']
    
    all_jobs = []
    
    for city in cities:
        jobs = scraper.search_jobs(keyword, city, max_pages=10)
        all_jobs.extend(jobs)
        print(f"{city} 共获取 {len(jobs)} 条职位信息\n")
    
    # 去重（根据职位名称和公司名称）
    seen = set()
    unique_jobs = []
    for job in all_jobs:
        key = (job.get('职位名称', ''), job.get('公司名称', ''))
        if key not in seen and key[0]:
            seen.add(key)
            unique_jobs.append(job)
    
    print(f"\n总共获取 {len(unique_jobs)} 条不重复的职位信息")
    
    # 保存数据
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    scraper.save_to_json(unique_jobs, f'zhilian_jobs_{timestamp}.json')
    scraper.save_to_excel(unique_jobs, f'zhilian_jobs_{timestamp}.xlsx')
    scraper.save_to_csv(unique_jobs, f'zhilian_jobs_{timestamp}.csv')
    
    # 打印统计信息
    print("\n=== 统计信息 ===")
    print(f"总职位数: {len(unique_jobs)}")
    if unique_jobs:
        df = pd.DataFrame(unique_jobs)
        print("\n薪资分布:")
        print(df['薪资'].value_counts().head(10))
        print("\n公司规模分布:")
        print(df['公司规模'].value_counts().head(10))


if __name__ == '__main__':
    main()


"""
API接口分析工具
用于分析智联招聘的实际API接口，帮助调试爬虫
"""
import requests
import json
from urllib.parse import quote, urlparse, parse_qs


class APIAnalyzer:
    """API接口分析器"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Referer': 'https://www.zhaopin.com/',
        })
    
    def analyze_search_request(self, keyword: str, city_code: str):
        """分析搜索请求"""
        print("=" * 60)
        print("智联招聘API接口分析")
        print("=" * 60)
        
        # 尝试不同的API接口
        test_urls = [
            f"https://fe-api.zhaopin.com/c/i/sou?start=0&pageSize=90&cityId={city_code}&kw={quote(keyword)}&kt=3",
            f"https://sou.zhaopin.com/jobs/searchresult.ashx?jl={city_code}&kw={quote(keyword)}&p=1",
            f"https://www.zhaopin.com/jobs/searchresult.ashx?jl={city_code}&kw={quote(keyword)}&p=1",
        ]
        
        for i, url in enumerate(test_urls, 1):
            print(f"\n[测试 {i}] {url}")
            print("-" * 60)
            
            try:
                response = self.session.get(url, timeout=10)
                print(f"状态码: {response.status_code}")
                print(f"Content-Type: {response.headers.get('Content-Type', 'N/A')}")
                print(f"响应大小: {len(response.content)} bytes")
                
                # 尝试解析JSON
                try:
                    data = response.json()
                    print(f"✓ JSON格式响应")
                    print(f"响应结构: {list(data.keys())}")
                    
                    # 检查是否有职位数据
                    if 'data' in data:
                        if 'results' in data['data']:
                            print(f"✓ 找到职位数据: {len(data['data']['results'])} 条")
                        else:
                            print(f"数据结构: {list(data['data'].keys())}")
                    
                    # 保存响应示例
                    with open(f'api_response_{i}.json', 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                    print(f"✓ 响应已保存到: api_response_{i}.json")
                    
                except json.JSONDecodeError:
                    print(f"✗ 不是JSON格式，可能是HTML")
                    # 检查是否是HTML
                    if response.text.strip().startswith('<'):
                        print(f"✓ 确认是HTML响应")
                        # 保存HTML示例
                        with open(f'api_response_{i}.html', 'w', encoding='utf-8') as f:
                            f.write(response.text)
                        print(f"✓ HTML已保存到: api_response_{i}.html")
                
                # 检查响应头
                print(f"\n响应头信息:")
                for key, value in response.headers.items():
                    if key.lower() in ['content-type', 'set-cookie', 'x-request-id']:
                        print(f"  {key}: {value}")
                
            except Exception as e:
                print(f"✗ 请求失败: {e}")
    
    def analyze_network_traffic(self):
        """分析网络流量（需要手动在浏览器中捕获）"""
        print("\n" + "=" * 60)
        print("网络流量分析指南")
        print("=" * 60)
        print("""
要分析智联招聘的实际API接口，请按以下步骤操作：

1. 打开浏览器开发者工具（F12）
2. 切换到 Network（网络）标签
3. 访问智联招聘搜索页面: https://www.zhaopin.com/
4. 搜索 "python" 职位
5. 在Network标签中查找：
   - XHR/Fetch 请求（通常是API接口）
   - 查看请求URL、Headers、Response
   - 特别关注包含 "sou"、"search"、"job" 等关键词的请求

6. 复制以下信息：
   - Request URL
   - Request Headers（特别是Cookie、Referer等）
   - Request Method（GET/POST）
   - Request Payload（如果是POST请求）

7. 将这些信息更新到 zhilian_scraper.py 中的相应方法
        """)


def main():
    """主函数"""
    analyzer = APIAnalyzer()
    
    # 分析搜索接口
    keyword = 'python'
    city_code = '531'  # 济南
    
    analyzer.analyze_search_request(keyword, city_code)
    
    # 显示分析指南
    analyzer.analyze_network_traffic()
    
    print("\n" + "=" * 60)
    print("分析完成！")
    print("=" * 60)
    print("\n提示：")
    print("1. 查看生成的 api_response_*.json 或 api_response_*.html 文件")
    print("2. 根据实际响应结构调整 zhilian_scraper.py 中的解析逻辑")
    print("3. 如果遇到验证码或反爬，可能需要添加更多headers或cookies")


if __name__ == '__main__':
    main()


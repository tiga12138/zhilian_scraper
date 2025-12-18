# 智联招聘爬虫

一个不使用无头浏览器的智联招聘爬虫，通过分析API接口和HTML解析来获取职位信息。

## 功能特点

- ✅ 不使用Selenium/无头浏览器，纯requests实现
- ✅ 支持多城市搜索（济南、青岛）
- ✅ 自动处理反爬机制（headers、延迟等）
- ✅ 支持多种数据格式导出（JSON、Excel、CSV）
- ✅ 自动去重
- ✅ 友好的进度提示

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本使用

```bash
python zhilian_scraper.py
```

### 自定义搜索

修改 `zhilian_scraper.py` 中的 `main()` 函数：

```python
keyword = 'python'  # 搜索关键词
cities = ['济南', '青岛']  # 城市列表
max_pages = 10  # 每个城市最大爬取页数
```

## 反爬处理策略

本爬虫采用了以下反爬处理策略：

1. **完整的浏览器Headers**: 模拟真实浏览器请求
2. **随机延迟**: 每次请求之间随机延迟1-3秒
3. **Session保持**: 使用requests.Session保持cookies
4. **多种API尝试**: 自动尝试多种可能的API接口格式
5. **HTML解析备用**: 如果API失败，自动切换到HTML解析

## 输出文件

- `zhilian_jobs_YYYYMMDD_HHMMSS.json` - JSON格式
- `zhilian_jobs_YYYYMMDD_HHMMSS.xlsx` - Excel格式
- `zhilian_jobs_YYYYMMDD_HHMMSS.csv` - CSV格式

## 注意事项

1. **遵守法律法规**: 本工具仅用于学习研究，请遵守相关法律法规和网站robots.txt
2. **请求频率**: 已内置延迟机制，请勿修改为过于频繁的请求
3. **接口变化**: 如果网站接口发生变化，可能需要调整代码中的API地址
4. **数据准确性**: 爬取的数据仅供参考，请以官方网站为准

## 故障排除

### 如果爬取不到数据

1. **运行API分析工具**：
   ```bash
   python api_analyzer.py
   ```
   这会测试不同的API接口，并保存响应示例，帮助你了解实际的接口格式。

2. **检查网络连接**：
   确保可以正常访问智联招聘网站。

3. **更新API接口**：
   - 打开浏览器开发者工具（F12）
   - 访问智联招聘搜索页面并搜索
   - 在Network标签中找到实际的API请求
   - 将URL和headers更新到代码中

4. **添加Cookies**：
   如果网站需要登录或验证，可能需要添加cookies：
   ```python
   self.session.cookies.set('your_cookie_name', 'your_cookie_value')
   ```

### 常见问题

#### Q: 爬取不到数据怎么办？

A: 可能的原因：
1. 网站接口已更新，需要更新API地址
2. 反爬机制加强，需要添加更多headers或cookies
3. 网络问题，检查网络连接
4. 被IP封禁，尝试降低请求频率或使用代理

**解决方法**：
- 运行 `api_analyzer.py` 分析实际接口
- 检查返回的响应内容
- 根据实际情况调整解析逻辑

#### Q: 如何添加更多城市？

A: 在 `ZhilianScraper` 类的 `city_codes` 字典中添加城市代码：
```python
self.city_codes = {
    '济南': '531',
    '青岛': '532',
    '北京': '530',  # 添加新城市
    '上海': '538',
}
```

城市代码可以通过访问智联招聘网站，在URL中查看。

#### Q: 如何获取更详细的职位信息？

A: 可以访问职位详情页，解析更多信息。需要修改 `_parse_api_response` 或 `_parse_html_response` 方法，或者添加新的方法来获取详情页信息。

#### Q: 遇到验证码怎么办？

A: 如果遇到验证码：
1. 降低请求频率（增加延迟时间）
2. 使用代理IP
3. 手动获取cookies并添加到session中
4. 考虑使用更高级的反爬方案（但本工具不包含）

#### Q: 返回的数据不完整？

A: 可能的原因：
1. HTML结构已变化，需要更新解析逻辑
2. 某些字段在API响应中的位置不同
3. 网站使用了动态加载

**解决方法**：
- 运行 `api_analyzer.py` 查看实际响应结构
- 根据响应结构调整 `_parse_api_response` 或 `_extract_job_from_html` 方法

## 技术说明

### API接口分析

智联招聘可能使用的API接口格式：
1. `https://fe-api.zhaopin.com/c/i/sou` - 新版API
2. `https://sou.zhaopin.com/jobs/searchresult.ashx` - 旧版搜索接口
3. `https://www.zhaopin.com/jobs/searchresult.ashx` - 官网搜索接口

### 反爬机制

智联招聘常见的反爬机制：
- User-Agent检测
- Referer检查
- Cookie验证
- 请求频率限制
- IP封禁

本爬虫通过模拟真实浏览器行为来绕过这些检测。

## 许可证

仅供学习研究使用。


# YFinance Stock Data API

一个基于 FastAPI 和 yfinance 的专业股票数据 API 服务，提供实时股价、财务数据、分析师评级等全面的金融数据接口。

## 🚀 功能特性

- **实时股价数据**: 支持全球股票、ETF、加密货币等
- **财务分析**: 财报日期、盈利预估、收入预估等
- **分析师数据**: 目标价、升级降级、EPS趋势等
- **公司治理**: 内部交易、SEC文件、可持续性数据
- **历史数据**: 多时间周期的历史价格数据
- **跨市场支持**: 美股、日股、港股、A股等全球市场

## 📦 安装部署

### 环境要求

- Python 3.8+
- pip 或 conda

### 快速安装

```bash
# 1. 克隆项目
git clone <repository-url>
cd yfinance-api

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 启动服务
uvicorn app:app --host 0.0.0.0 --port 8002 --reload
```

### Docker 部署

```bash
# 构建镜像
docker build -t yfinance-api .

# 运行容器
docker run -p 8002:8002 yfinance-api
```

## 🌐 API 接口文档

服务启动后，访问以下地址查看完整的 API 文档：

- **Swagger UI**: http://localhost:8002/docs
- **ReDoc**: http://localhost:8002/redoc
- **OpenAPI JSON**: http://localhost:8002/openapi.json

## 📋 接口列表

### 基础数据接口

#### 1. 获取股票价格
```http
GET /stock/{symbol}/price
```

**示例**:
```bash
curl "http://localhost:8002/stock/AAPL/price"
```

**响应**:
```json
{
  "symbol": "AAPL",
  "price": 193.86,
  "currency": "USD",
  "market_state": "REGULAR"
}
```

#### 2. 获取股票基本信息
```http
GET /stock/{symbol}/info
```

**示例**:
```bash
curl "http://localhost:8002/stock/AAPL/info"
```

#### 3. 获取历史数据
```http
GET /stock/{symbol}/history?period={period}&interval={interval}
```

**参数**:
- `period`: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
- `interval`: 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo

**示例**:
```bash
curl "http://localhost:8002/stock/AAPL/history?period=1mo&interval=1d"
```

### 财务分析接口

#### 4. 财报日期
```http
GET /stock/{symbol}/earnings_dates?limit={limit}
```

**示例**:
```bash
curl "http://localhost:8002/stock/AAPL/earnings_dates?limit=5"
```

**响应**:
```json
{
  "earnings_dates": [
    {
      "date": "2025-01-30",
      "eps_estimate": 2.35,
      "reported_eps": null,
      "surprise_percent": null
    }
  ]
}
```

#### 5. 盈利预估
```http
GET /stock/{symbol}/earnings_estimate
```

#### 6. 收入预估
```http
GET /stock/{symbol}/revenue_estimate
```

#### 7. 增长预估
```http
GET /stock/{symbol}/growth_estimates
```

#### 8. EPS 趋势
```http
GET /stock/{symbol}/eps_trend
```

#### 9. EPS 修正
```http
GET /stock/{symbol}/eps_revisions
```

### 分析师数据接口

#### 10. 分析师目标价
```http
GET /stock/{symbol}/analyst_price_targets
```

**示例**:
```bash
curl "http://localhost:8002/stock/AAPL/analyst_price_targets"
```

#### 11. 升级降级记录
```http
GET /stock/{symbol}/upgrades_downgrades
```

### 公司治理接口

#### 12. 内部交易
```http
GET /stock/{symbol}/insider_transactions
```

#### 13. SEC 文件
```http
GET /stock/{symbol}/sec_filings
```

#### 14. 可持续性数据
```http
GET /stock/{symbol}/sustainability
```

### 其他接口

#### 15. 日历事件
```http
GET /stock/{symbol}/calendar
```

#### 16. ISIN 代码
```http
GET /stock/{symbol}/isin
```

**示例**:
```bash
curl "http://localhost:8002/stock/AAPL/isin"
```

**响应**:
```json
{
  "symbol": "AAPL",
  "isin": "US0378331005"
}
```

## 🌍 支持的市场和股票代码

### 美股
```bash
# 苹果公司
curl "http://localhost:8002/stock/AAPL/price"

# 特斯拉
curl "http://localhost:8002/stock/TSLA/price"
```

### 日股
```bash
# 丰田汽车
curl "http://localhost:8002/stock/7203.T/price"

# 索尼 (美股ADR)
curl "http://localhost:8002/stock/SONY/price"
```

### 加密货币
```bash
# 比特币
curl "http://localhost:8002/stock/BTC-USD/price"

# 以太坊
curl "http://localhost:8002/stock/ETH-USD/price"

# Coinbase
curl "http://localhost:8002/stock/COIN/price"
```

### 港股
```bash
# 腾讯控股
curl "http://localhost:8002/stock/0700.HK/price"

# 阿里巴巴
curl "http://localhost:8002/stock/9988.HK/price"
```

## 🔧 高级用法

### 批量查询示例

```python
import requests
import json

# 批量获取多只股票价格
symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA']
base_url = 'http://localhost:8002'

for symbol in symbols:
    response = requests.get(f'{base_url}/stock/{symbol}/price')
    if response.status_code == 200:
        data = response.json()
        print(f"{symbol}: ${data['price']:.2f}")
```

### 获取完整财务分析

```python
import requests

symbol = 'AAPL'
base_url = 'http://localhost:8002'

# 获取多个财务指标
endpoints = [
    'earnings_dates',
    'analyst_price_targets', 
    'earnings_estimate',
    'revenue_estimate'
]

for endpoint in endpoints:
    response = requests.get(f'{base_url}/stock/{symbol}/{endpoint}')
    if response.status_code == 200:
        data = response.json()
        print(f"{endpoint}: {len(data.get(list(data.keys())[0], []))} 条记录")
```

## ⚠️ 注意事项

1. **数据来源**: 数据来自 Yahoo Finance，仅供参考，不构成投资建议
2. **请求限制**: 建议控制请求频率，避免过于频繁的调用
3. **数据延迟**: 部分数据可能有15-20分钟延迟
4. **错误处理**: API 会返回相应的 HTTP 状态码和错误信息

## 🐛 错误处理

### 常见错误码

- `200`: 成功
- `404`: 股票代码不存在或数据不可用
- `500`: 服务器内部错误

### 错误响应示例

```json
{
  "detail": "获取价格失败: 404: 无法获取 INVALID 的价格数据"
}
```

## 📈 性能优化

- 使用连接池进行并发请求
- 实现本地缓存减少重复请求
- 合理设置请求超时时间
- 监控 API 响应时间和成功率

## 🤝 贡献指南

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 📞 支持

如有问题或建议，请提交 Issue 或联系维护者。

---

**免责声明**: 本 API 提供的数据仅供参考，不构成任何投资建议。投资有风险，决策需谨慎。
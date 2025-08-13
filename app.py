from fastapi import FastAPI, HTTPException
import yfinance as yf
from typing import Optional
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

app = FastAPI(title="YFinance Stock API", description="简单的股票数据API")

# 通用的NaN值清理函数
def clean_nan_values(obj):
    """递归清理数据中的NaN和无穷大值"""
    if isinstance(obj, dict):
        return {k: clean_nan_values(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_nan_values(item) for item in obj]
    elif pd.isna(obj) or (isinstance(obj, float) and (np.isinf(obj) or np.isnan(obj))):
        return None
    else:
        return obj

@app.get("/")
def read_root():
    return {"message": "YFinance Stock API", "status": "running"}

@app.get("/stock/{symbol}/price")
def get_stock_price(symbol: str):
    """获取股票当前价格"""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        current_price = info.get('currentPrice') or info.get('regularMarketPrice')
        
        if current_price is None:
            raise HTTPException(status_code=404, detail=f"无法获取 {symbol} 的价格数据")
        
        return {
            "symbol": symbol,
            "price": current_price,
            "currency": info.get('currency', 'USD'),
            "market_state": info.get('marketState', 'unknown')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取价格失败: {str(e)}")

@app.get("/stock/{symbol}/info")
def get_stock_info(symbol: str):
    """获取股票基本信息"""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        return {
            "symbol": symbol,
            "name": info.get('longName', 'N/A'),
            "sector": info.get('sector', 'N/A'),
            "industry": info.get('industry', 'N/A'),
            "market_cap": info.get('marketCap'),
            "current_price": info.get('currentPrice') or info.get('regularMarketPrice'),
            "previous_close": info.get('previousClose'),
            "day_high": info.get('dayHigh'),
            "day_low": info.get('dayLow'),
            "volume": info.get('volume'),
            "currency": info.get('currency', 'USD')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取信息失败: {str(e)}")

@app.get("/stock/{symbol}/history")
def get_stock_history(symbol: str, period: str = "1mo", interval: str = "1d"):
    """获取股票历史数据"""
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period, interval=interval)
        
        if hist.empty:
            raise HTTPException(status_code=404, detail=f"无法获取 {symbol} 的历史数据")
        
        # 转换为JSON格式
        hist_data = []
        for date, row in hist.iterrows():
            hist_data.append({
                "date": date.strftime("%Y-%m-%d"),
                "open": round(row['Open'], 2),
                "high": round(row['High'], 2),
                "low": round(row['Low'], 2),
                "close": round(row['Close'], 2),
                "volume": int(row['Volume'])
            })
        
        return {
            "symbol": symbol,
            "period": period,
            "interval": interval,
            "data": hist_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取历史数据失败: {str(e)}")

@app.get("/stock/{symbol}/news")
def get_stock_news(symbol: str, count: int = 5):
    """获取股票新闻"""
    try:
        ticker = yf.Ticker(symbol)
        news = ticker.news
        
        if not news:
            return {"symbol": symbol, "news": []}
        
        # 限制新闻数量
        news_data = []
        for item in news[:count]:
            news_data.append({
                "title": item.get('title', ''),
                "link": item.get('link', ''),
                "publisher": item.get('publisher', ''),
                "publish_time": item.get('providerPublishTime')
            })
        
        return {
            "symbol": symbol,
            "count": len(news_data),
            "news": news_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取新闻失败: {str(e)}")

@app.get("/stock/{symbol}/financials")
def get_stock_financials(symbol: str, statement: str = "income"):
    """获取财务报表 (income/balance/cashflow)"""
    try:
        ticker = yf.Ticker(symbol)
        
        if statement == "income":
            data = ticker.financials
        elif statement == "balance":
            data = ticker.balance_sheet
        elif statement == "cashflow":
            data = ticker.cashflow
        else:
            raise HTTPException(status_code=400, detail="statement参数必须是: income, balance, cashflow")
        
        if data.empty:
            return {"symbol": symbol, "statement": statement, "data": []}
        
        # 转换为JSON格式
        result = []
        for col in data.columns:
            year_data = {"year": col.strftime("%Y-%m-%d"), "items": {}}
            for idx in data.index:
                if pd.notna(data.loc[idx, col]):
                    value = data.loc[idx, col]
                    if not pd.isna(value) and not np.isinf(value):
                        year_data["items"][str(idx)] = float(value)
            result.append(year_data)
        
        return {
            "symbol": symbol,
            "statement": statement,
            "data": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取财务数据失败: {str(e)}")

@app.get("/stock/{symbol}/dividends")
def get_stock_dividends(symbol: str, period: str = "1y"):
    """获取分红信息"""
    try:
        ticker = yf.Ticker(symbol)
        dividends = ticker.dividends
        
        if dividends.empty:
            return {"symbol": symbol, "dividends": []}
        
        # 根据期间过滤
        if period == "1y":
            start_date = pd.Timestamp.now(tz=dividends.index.tz) - pd.Timedelta(days=365)
        elif period == "2y":
            start_date = pd.Timestamp.now(tz=dividends.index.tz) - pd.Timedelta(days=730)
        elif period == "5y":
            start_date = pd.Timestamp.now(tz=dividends.index.tz) - pd.Timedelta(days=1825)
        else:
            start_date = None
        
        if start_date:
            dividends = dividends[dividends.index >= start_date]
        
        dividend_data = []
        for date, amount in dividends.items():
            dividend_data.append({
                "date": date.strftime("%Y-%m-%d"),
                "amount": round(float(amount), 4)
            })
        
        return {
            "symbol": symbol,
            "period": period,
            "total_dividends": len(dividend_data),
            "dividends": dividend_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取分红数据失败: {str(e)}")

@app.get("/stock/{symbol}/splits")
def get_stock_splits(symbol: str):
    """获取股票拆分信息"""
    try:
        ticker = yf.Ticker(symbol)
        splits = ticker.splits
        
        if splits.empty:
            return {"symbol": symbol, "splits": []}
        
        split_data = []
        for date, ratio in splits.items():
            split_data.append({
                "date": date.strftime("%Y-%m-%d"),
                "ratio": f"1:{int(ratio)}",
                "factor": float(ratio)
            })
        
        return {
            "symbol": symbol,
            "total_splits": len(split_data),
            "splits": split_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取拆分数据失败: {str(e)}")

@app.get("/stock/{symbol}/recommendations")
def get_stock_recommendations(symbol: str):
    """获取分析师推荐"""
    try:
        ticker = yf.Ticker(symbol)
        recommendations = ticker.recommendations
        
        if recommendations is None or recommendations.empty:
            return {"symbol": symbol, "recommendations": []}
        
        rec_data = []
        for _, row in recommendations.iterrows():
            rec_data.append({
                "period": str(row.name),
                "strong_buy": int(row.get('strongBuy', 0)),
                "buy": int(row.get('buy', 0)),
                "hold": int(row.get('hold', 0)),
                "sell": int(row.get('sell', 0)),
                "strong_sell": int(row.get('strongSell', 0))
            })
        
        return {
            "symbol": symbol,
            "recommendations": rec_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取推荐数据失败: {str(e)}")

@app.get("/stock/{symbol}/options")
def get_stock_options(symbol: str):
    """获取期权到期日期"""
    try:
        ticker = yf.Ticker(symbol)
        options_dates = ticker.options
        
        if not options_dates:
            return {"symbol": symbol, "options_dates": []}
        
        return {
            "symbol": symbol,
            "options_dates": list(options_dates)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取期权数据失败: {str(e)}")

@app.get("/stock/{symbol}/options/{date}")
def get_stock_option_chain(symbol: str, date: str):
    """获取特定日期的期权链"""
    try:
        ticker = yf.Ticker(symbol)
        option_chain = ticker.option_chain(date)
        
        calls_data = []
        puts_data = []
        
        # 处理看涨期权
        if not option_chain.calls.empty:
            for _, row in option_chain.calls.iterrows():
                calls_data.append({
                    "strike": float(row['strike']),
                    "last_price": float(row.get('lastPrice', 0)),
                    "bid": float(row.get('bid', 0)),
                    "ask": float(row.get('ask', 0)),
                    "volume": int(row.get('volume', 0)),
                    "open_interest": int(row.get('openInterest', 0)),
                    "implied_volatility": float(row.get('impliedVolatility', 0))
                })
        
        # 处理看跌期权
        if not option_chain.puts.empty:
            for _, row in option_chain.puts.iterrows():
                puts_data.append({
                    "strike": float(row['strike']),
                    "last_price": float(row.get('lastPrice', 0)),
                    "bid": float(row.get('bid', 0)),
                    "ask": float(row.get('ask', 0)),
                    "volume": int(row.get('volume', 0)),
                    "open_interest": int(row.get('openInterest', 0)),
                    "implied_volatility": float(row.get('impliedVolatility', 0))
                })
        
        return {
            "symbol": symbol,
            "expiration_date": date,
            "calls": calls_data,
            "puts": puts_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取期权链失败: {str(e)}")

@app.get("/stock/{symbol}/holders")
def get_stock_holders(symbol: str):
    """获取股东信息"""
    try:
        ticker = yf.Ticker(symbol)
        
        result = {"symbol": symbol}
        
        # 主要股东
        try:
            major_holders = ticker.major_holders
            if not major_holders.empty:
                holders_data = []
                for _, row in major_holders.iterrows():
                    holders_data.append({
                        "percentage": str(row[0]),
                        "description": str(row[1])
                    })
                result["major_holders"] = holders_data
        except:
            result["major_holders"] = []
        
        # 机构股东
        try:
            institutional_holders = ticker.institutional_holders
            if not institutional_holders.empty:
                inst_data = []
                for _, row in institutional_holders.iterrows():
                    inst_data.append({
                        "holder": str(row.get('Holder', '')),
                        "shares": int(row.get('Shares', 0)),
                        "date_reported": str(row.get('Date Reported', '')),
                        "percent_out": float(row.get('% Out', 0)),
                        "value": int(row.get('Value', 0))
                    })
                result["institutional_holders"] = inst_data[:10]  # 限制前10个
        except:
            result["institutional_holders"] = []
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取股东信息失败: {str(e)}")

@app.get("/stock/{symbol}/earnings_dates")
def get_earnings_dates(symbol: str, limit: int = 12):
    """获取财报发布日期"""
    try:
        ticker = yf.Ticker(symbol)
        earnings_dates = ticker.get_earnings_dates(limit=limit)
        
        if earnings_dates is None or earnings_dates.empty:
            return {"symbol": symbol, "earnings_dates": []}
        
        # 转换为JSON格式
        earnings_list = []
        for date, row in earnings_dates.iterrows():
            earnings_data = {
                "date": date.strftime('%Y-%m-%d'),
                "eps_estimate": row.get('EPS Estimate'),
                "reported_eps": row.get('Reported EPS'),
                "surprise_percent": row.get('Surprise(%)')
            }
            # 清理NaN值
            earnings_data = clean_nan_values(earnings_data)
            earnings_list.append(earnings_data)
        
        return {
            "symbol": symbol,
            "earnings_dates": earnings_list
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取财报日期失败: {str(e)}")

@app.get("/stock/{symbol}/insider_transactions")
def get_insider_transactions(symbol: str):
    """获取内部人交易信息"""
    try:
        ticker = yf.Ticker(symbol)
        insider_transactions = ticker.get_insider_transactions()
        
        if insider_transactions is None or insider_transactions.empty:
            return {"symbol": symbol, "insider_transactions": []}
        
        # 转换为JSON格式
        transactions_list = []
        for _, row in insider_transactions.iterrows():
            transaction_data = {
                "insider": row.get('Insider'),
                "relation": row.get('Relation'),
                "last_date": row.get('Last Date'),
                "transaction": row.get('Transaction'),
                "owner_type": row.get('Owner Type'),
                "shares_traded": row.get('Shares Traded'),
                "last_price": row.get('Last Price'),
                "shares_held": row.get('Shares Held')
            }
            # 清理NaN值
            transaction_data = clean_nan_values(transaction_data)
            transactions_list.append(transaction_data)
        
        return {
            "symbol": symbol,
            "insider_transactions": transactions_list
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取内部人交易失败: {str(e)}")

@app.get("/stock/{symbol}/sustainability")
def get_sustainability(symbol: str):
    """获取ESG可持续发展评分"""
    try:
        ticker = yf.Ticker(symbol)
        sustainability = ticker.sustainability
        
        if sustainability is None or sustainability.empty:
            return {"symbol": symbol, "sustainability": None}
        
        # 转换为JSON格式，处理NaN值
        sustainability_dict = sustainability.to_dict()
        sustainability_dict = clean_nan_values(sustainability_dict)
        
        return {
            "symbol": symbol,
            "sustainability": sustainability_dict
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取ESG数据失败: {str(e)}")

@app.get("/stock/{symbol}/sec_filings")
def get_sec_filings(symbol: str):
    """获取SEC文件提交记录"""
    try:
        ticker = yf.Ticker(symbol)
        sec_filings = ticker.sec_filings
        
        if sec_filings is None or (hasattr(sec_filings, 'empty') and sec_filings.empty) or (isinstance(sec_filings, list) and len(sec_filings) == 0):
            return {"symbol": symbol, "sec_filings": []}
        
        # 转换为JSON格式
        filings_list = []
        
        # 检查是否是DataFrame
        if hasattr(sec_filings, 'iterrows'):
            for _, row in sec_filings.iterrows():
                filing_data = {
                    "date": row.get('Date'),
                    "epoch_date": row.get('EpochDate'),
                    "type": row.get('Type'),
                    "title": row.get('Title'),
                    "edgar_url": row.get('EdgarUrl')
                }
                filing_data = clean_nan_values(filing_data)
                filings_list.append(filing_data)
        # 如果是list格式
        elif isinstance(sec_filings, list):
            for filing in sec_filings:
                if isinstance(filing, dict):
                    filing_data = clean_nan_values(filing)
                    filings_list.append(filing_data)
                else:
                    filings_list.append(filing)
        
        return {
            "symbol": symbol,
            "sec_filings": filings_list
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取SEC文件失败: {str(e)}")

@app.get("/stock/{symbol}/calendar")
def get_calendar(symbol: str):
    """获取公司日历事件"""
    try:
        ticker = yf.Ticker(symbol)
        calendar = ticker.get_calendar()
        
        if calendar is None:
            return {"symbol": symbol, "calendar": None}
        
        return {
            "symbol": symbol,
            "calendar": calendar
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取日历事件失败: {str(e)}")

@app.get("/stock/{symbol}/analyst_price_targets")
def get_analyst_price_targets(symbol: str):
    """获取分析师价格目标"""
    try:
        ticker = yf.Ticker(symbol)
        price_targets = ticker.get_analyst_price_targets()
        
        if price_targets is None:
            return {"symbol": symbol, "analyst_price_targets": None}
        
        return {
            "symbol": symbol,
            "analyst_price_targets": price_targets
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取分析师目标价失败: {str(e)}")

@app.get("/stock/{symbol}/earnings_estimate")
def get_earnings_estimate(symbol: str):
    """获取盈利预估"""
    try:
        ticker = yf.Ticker(symbol)
        earnings_estimate = ticker.get_earnings_estimate()
        
        if earnings_estimate is None or earnings_estimate.empty:
            return {"symbol": symbol, "earnings_estimate": None}
        
        # 转换为JSON格式，处理NaN值
        estimate_dict = earnings_estimate.to_dict()
        estimate_dict = clean_nan_values(estimate_dict)
        
        return {
            "symbol": symbol,
            "earnings_estimate": estimate_dict
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取盈利预估失败: {str(e)}")

@app.get("/stock/{symbol}/growth_estimates")
def get_growth_estimates(symbol: str):
    """获取增长预估"""
    try:
        ticker = yf.Ticker(symbol)
        growth_estimates = ticker.get_growth_estimates()
        
        if growth_estimates is None or growth_estimates.empty:
            return {"symbol": symbol, "growth_estimates": None}
        
        # 转换为JSON格式，处理NaN值
        growth_dict = growth_estimates.to_dict()
        growth_dict = clean_nan_values(growth_dict)
        
        return {
            "symbol": symbol,
            "growth_estimates": growth_dict
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取增长预估失败: {str(e)}")

@app.get("/stock/{symbol}/revenue_estimate")
def get_revenue_estimate(symbol: str):
    """获取营收预估"""
    try:
        ticker = yf.Ticker(symbol)
        revenue_estimate = ticker.revenue_estimate
        
        if revenue_estimate is None or revenue_estimate.empty:
            return {"symbol": symbol, "revenue_estimate": None}
        
        # 转换为JSON格式，处理NaN值
        revenue_dict = revenue_estimate.to_dict()
        revenue_dict = clean_nan_values(revenue_dict)
        
        return {
            "symbol": symbol,
            "revenue_estimate": revenue_dict
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取营收预估失败: {str(e)}")

@app.get("/stock/{symbol}/eps_trend")
def get_eps_trend(symbol: str):
    """获取EPS趋势"""
    try:
        ticker = yf.Ticker(symbol)
        eps_trend = ticker.get_eps_trend()
        
        if eps_trend is None or eps_trend.empty:
            return {"symbol": symbol, "eps_trend": None}
        
        # 转换为JSON格式，处理NaN值
        eps_dict = eps_trend.to_dict()
        eps_dict = clean_nan_values(eps_dict)
        
        return {
            "symbol": symbol,
            "eps_trend": eps_dict
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取EPS趋势失败: {str(e)}")

@app.get("/stock/{symbol}/eps_revisions")
def get_eps_revisions(symbol: str):
    """获取EPS修正"""
    try:
        ticker = yf.Ticker(symbol)
        eps_revisions = ticker.get_eps_revisions()
        
        if eps_revisions is None or eps_revisions.empty:
            return {"symbol": symbol, "eps_revisions": None}
        
        # 转换为JSON格式，处理NaN值
        revisions_dict = eps_revisions.to_dict()
        revisions_dict = clean_nan_values(revisions_dict)
        
        return {
            "symbol": symbol,
            "eps_revisions": revisions_dict
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取EPS修正失败: {str(e)}")

@app.get("/stock/{symbol}/upgrades_downgrades")
def get_upgrades_downgrades(symbol: str):
    """获取评级上调下调"""
    try:
        ticker = yf.Ticker(symbol)
        upgrades_downgrades = ticker.upgrades_downgrades
        
        if upgrades_downgrades is None or upgrades_downgrades.empty:
            return {"symbol": symbol, "upgrades_downgrades": []}
        
        # 转换为JSON格式
        upgrades_list = []
        for date, row in upgrades_downgrades.iterrows():
            upgrades_list.append({
                "date": date.strftime('%Y-%m-%d'),
                "firm": row.get('Firm'),
                "to_grade": row.get('ToGrade'),
                "from_grade": row.get('FromGrade'),
                "action": row.get('Action')
            })
        
        return {
            "symbol": symbol,
            "upgrades_downgrades": upgrades_list
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取评级变化失败: {str(e)}")

@app.get("/stock/{symbol}/isin")
def get_isin(symbol: str):
    """获取ISIN代码"""
    try:
        ticker = yf.Ticker(symbol)
        isin = ticker.get_isin()
        
        return {
            "symbol": symbol,
            "isin": isin
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取ISIN代码失败: {str(e)}")

@app.get("/market/trending")
def get_trending_stocks():
    """获取热门股票 (示例数据)"""
    try:
        # 一些热门股票示例
        trending_symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX']
        trending_data = []
        
        for symbol in trending_symbols:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                price = info.get('currentPrice') or info.get('regularMarketPrice')
                change = info.get('regularMarketChangePercent', 0)
                
                if price:
                    trending_data.append({
                        "symbol": symbol,
                        "name": info.get('shortName', symbol),
                        "price": round(price, 2),
                        "change_percent": round(change * 100, 2) if change else 0
                    })
            except:
                continue
        
        return {
            "trending_stocks": trending_data,
            "count": len(trending_data)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取热门股票失败: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
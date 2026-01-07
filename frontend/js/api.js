/**
 * API Client for Algo Trading Bot
 * Handles all communication with FastAPI backend
 */

const API_BASE_URL = 'http://localhost:8000';

const api = {
    // Stock Data
    async getStockData(symbol, period = '1mo', interval = '1d') {
        const response = await fetch(
            `${API_BASE_URL}/api/stocks/${symbol}?period=${period}&interval=${interval}`
        );
        if (!response.ok) throw new Error(`Failed to fetch ${symbol}`);
        return response.json();
    },

    async getStockQuote(symbol) {
        const response = await fetch(`${API_BASE_URL}/api/stocks/${symbol}/quote`);
        if (!response.ok) throw new Error(`Failed to fetch quote for ${symbol}`);
        return response.json();
    },

    async getStockInfo(symbol) {
        const response = await fetch(`${API_BASE_URL}/api/stocks/${symbol}/info`);
        if (!response.ok) throw new Error(`Failed to fetch info for ${symbol}`);
        return response.json();
    },

    // News & Sentiment
    async getNews(symbol = null, limit = 10) {
        const url = symbol 
            ? `${API_BASE_URL}/api/news/${symbol}?limit=${limit}`
            : `${API_BASE_URL}/api/news?limit=${limit}`;
        const response = await fetch(url);
        if (!response.ok) throw new Error('Failed to fetch news');
        return response.json();
    },

    async getSentiment(symbol, limit = 5) {
        const response = await fetch(
            `${API_BASE_URL}/api/sentiment/${symbol}?limit=${limit}`
        );
        if (!response.ok) throw new Error(`Failed to fetch sentiment for ${symbol}`);
        return response.json();
    },

    // Trading Signals
    async getSignals(symbol, period = '3mo') {
        const response = await fetch(
            `${API_BASE_URL}/api/signals/${symbol}?period=${period}`
        );
        if (!response.ok) throw new Error(`Failed to fetch signals for ${symbol}`);
        return response.json();
    },

    // Backtest
    async runBacktest(symbol, strategy, period, initialCapital) {
        const response = await fetch(`${API_BASE_URL}/api/backtest`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                symbol,
                strategy,
                period,
                initial_capital: initialCapital
            })
        });
        if (!response.ok) throw new Error('Backtest failed');
        return response.json();
    },

    // Watchlist
    async getWatchlist(name = 'default') {
        const response = await fetch(`${API_BASE_URL}/api/watchlist?name=${name}`);
        if (!response.ok) throw new Error('Failed to fetch watchlist');
        return response.json();
    },

    async addToWatchlist(symbol, name = 'default') {
        const response = await fetch(`${API_BASE_URL}/api/watchlist/add?name=${name}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ symbol })
        });
        if (!response.ok) throw new Error('Failed to add to watchlist');
        return response.json();
    },

    async removeFromWatchlist(symbol, name = 'default') {
        const response = await fetch(
            `${API_BASE_URL}/api/watchlist/${symbol}?name=${name}`,
            { method: 'DELETE' }
        );
        if (!response.ok) throw new Error('Failed to remove from watchlist');
        return response.json();
    },

    // Technical Indicators
    async getIndicators(symbol, period = '3mo') {
        const response = await fetch(
            `${API_BASE_URL}/api/indicators/${symbol}?period=${period}`
        );
        if (!response.ok) throw new Error(`Failed to fetch indicators for ${symbol}`);
        return response.json();
    },

    // AI Chat
    async chat(message, context = null) {
        const response = await fetch(`${API_BASE_URL}/api/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message, context })
        });
        if (!response.ok) throw new Error('Chat request failed');
        return response.json();
    },

    // Health Check
    async healthCheck() {
        try {
            const response = await fetch(`${API_BASE_URL}/health`);
            return response.ok;
        } catch {
            return false;
        }
    }
};

// Demo mode - fallback data when API is not available
const demoData = {
    stockData: {
        symbol: 'AAPL',
        data: Array.from({ length: 30 }, (_, i) => {
            const date = new Date();
            date.setDate(date.getDate() - (30 - i));
            const base = 175 + Math.random() * 10;
            return {
                date: date.toISOString().split('T')[0],
                open: base,
                high: base + Math.random() * 3,
                low: base - Math.random() * 3,
                close: base + (Math.random() - 0.5) * 4,
                volume: Math.floor(50000000 + Math.random() * 30000000)
            };
        })
    },

    stockQuote: {
        symbol: 'AAPL',
        price: 178.52,
        change: 2.34,
        change_percent: 1.33,
        volume: 54230000,
        open: 176.18,
        high: 179.23,
        low: 175.89,
        previous_close: 176.18
    },

    signals: {
        symbol: 'AAPL',
        combined_signal: 'BUY',
        strategies: {
            momentum: { strategy: 'Momentum', signal: 'BUY', confidence: 0.75 },
            mean_reversion: { strategy: 'Mean Reversion', signal: 'HOLD', confidence: 0.6 },
            sentiment: { strategy: 'Sentiment', signal: 'BUY', sentiment_score: 0.45 }
        }
    },

    watchlist: {
        name: 'default',
        stocks: [
            { symbol: 'AAPL', price: 178.52, change_percent: 1.33 },
            { symbol: 'MSFT', price: 378.91, change_percent: 0.87 },
            { symbol: 'GOOGL', price: 141.23, change_percent: -0.45 },
            { symbol: 'AMZN', price: 178.25, change_percent: 2.12 },
            { symbol: 'TSLA', price: 248.50, change_percent: -1.23 }
        ]
    },

    indicators: {
        symbol: 'AAPL',
        signals: {
            price: 178.52,
            rsi: 58.3,
            trend: 'bullish',
            macd_signal: 'bullish'
        },
        indicators: {
            sma_20: 175.40,
            sma_50: 172.15,
            rsi: 58.3,
            macd: 1.23,
            macd_signal: 0.89
        }
    },

    news: {
        articles: [
            {
                title: 'Apple Reports Record Q4 Revenue, Beats Expectations',
                source: 'CNBC',
                published: '2 hours ago',
                sentiment: 'positive'
            },
            {
                title: 'Tech Stocks Rally on Fed Rate Decision',
                source: 'MarketWatch',
                published: '4 hours ago',
                sentiment: 'positive'
            },
            {
                title: 'Market Analysis: What Investors Should Watch This Week',
                source: 'Reuters',
                published: '6 hours ago',
                sentiment: 'neutral'
            }
        ]
    }
};

// Export
window.api = api;
window.demoData = demoData;

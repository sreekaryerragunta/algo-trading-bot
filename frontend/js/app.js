/**
 * Main Application for Algo Trading Bot
 * Handles UI interactions and data updates
 */

// State
let currentSymbol = 'AAPL';
let currentPeriod = '1mo';
let chartManager = null;
let isApiAvailable = false;

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', async () => {
    // Check API availability
    isApiAvailable = await api.healthCheck();
    console.log('API available:', isApiAvailable);

    // Initialize chart
    chartManager = new ChartManager('stockChart');
    chartManager.init();

    // Setup event listeners
    setupEventListeners();

    // Load initial data
    await loadDashboard();
    await loadWatchlist();
    await loadNews();
});

// ============ Event Listeners ============

function setupEventListeners() {
    // Tab navigation
    document.querySelectorAll('.nav-btn, .mobile-nav-btn').forEach(btn => {
        btn.addEventListener('click', (e) => switchTab(e.target.dataset.tab));
    });

    // Theme toggle
    document.getElementById('themeToggle').addEventListener('click', toggleTheme);

    // Stock loading
    document.getElementById('loadStock').addEventListener('click', loadCurrentStock);
    document.getElementById('symbolInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') loadCurrentStock();
    });

    // Period buttons
    document.querySelectorAll('.period-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.period-btn').forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            currentPeriod = e.target.dataset.period;
            loadCurrentStock();
        });
    });

    // Add to watchlist
    document.getElementById('addToWatchlist').addEventListener('click', addCurrentToWatchlist);

    // Signals
    document.getElementById('getSignals').addEventListener('click', loadSignalsAnalysis);

    // Backtest
    document.getElementById('runBacktest').addEventListener('click', runBacktestAnalysis);

    // News filter
    document.getElementById('filterNews').addEventListener('click', filterNewsBySymbol);

    // Chat
    document.getElementById('sendChat').addEventListener('click', sendChatMessage);
    document.getElementById('chatInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendChatMessage();
    });
}

// ============ Tab Navigation ============

function switchTab(tabId) {
    // Update nav buttons
    document.querySelectorAll('.nav-btn, .mobile-nav-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabId);
    });

    // Show correct tab content
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.toggle('active', tab.id === tabId);
    });

    // Resize chart if switching to dashboard
    if (tabId === 'dashboard' && chartManager && chartManager.chart) {
        setTimeout(() => {
            const container = document.getElementById('stockChart');
            chartManager.chart.applyOptions({
                width: container.clientWidth,
                height: container.clientHeight || 400
            });
        }, 100);
    }
}

// ============ Theme ============

function toggleTheme() {
    const html = document.documentElement;
    const isDark = html.getAttribute('data-theme') === 'dark';
    html.setAttribute('data-theme', isDark ? 'light' : 'dark');
    document.getElementById('themeToggle').textContent = isDark ? '🌙' : '☀️';

    if (chartManager) {
        chartManager.updateTheme(!isDark);
    }
}

// ============ Dashboard ============

async function loadDashboard() {
    await loadCurrentStock();
    await loadSignals();
    await loadIndicators();
}

async function loadCurrentStock() {
    const symbolInput = document.getElementById('symbolInput');
    currentSymbol = symbolInput.value.toUpperCase() || 'AAPL';
    symbolInput.value = currentSymbol;

    try {
        // Load stock data
        let stockData;
        if (isApiAvailable) {
            stockData = await api.getStockData(currentSymbol, currentPeriod);
        } else {
            stockData = demoData.stockData;
        }

        // Update chart
        if (chartManager && stockData.data) {
            chartManager.setData(stockData.data);
        }

        // Load quote
        await loadStockInfo();

    } catch (error) {
        console.error('Error loading stock:', error);
        // Use demo data
        if (chartManager) {
            chartManager.setData(demoData.stockData.data);
        }
    }
}

async function loadStockInfo() {
    const container = document.getElementById('stockInfo');

    try {
        let quote;
        if (isApiAvailable) {
            quote = await api.getStockQuote(currentSymbol);
        } else {
            quote = demoData.stockQuote;
        }

        const changeClass = quote.change >= 0 ? 'positive' : 'negative';
        const changeSign = quote.change >= 0 ? '+' : '';

        container.innerHTML = `
            <div class="stock-symbol">${quote.symbol || currentSymbol}</div>
            <div class="stock-price">$${quote.price?.toFixed(2) || '---'}</div>
            <div class="stock-change ${changeClass}">
                ${changeSign}${quote.change?.toFixed(2) || '0.00'} 
                (${changeSign}${quote.change_percent?.toFixed(2) || '0.00'}%)
            </div>
            <div class="stock-meta">
                <div class="meta-item">
                    <span class="meta-label">Open</span>
                    <span>$${quote.open?.toFixed(2) || '---'}</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">High</span>
                    <span>$${quote.high?.toFixed(2) || '---'}</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">Low</span>
                    <span>$${quote.low?.toFixed(2) || '---'}</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">Volume</span>
                    <span>${formatNumber(quote.volume)}</span>
                </div>
            </div>
        `;
    } catch (error) {
        container.innerHTML = '<div class="text-muted">Unable to load stock info</div>';
    }
}

async function loadSignals() {
    const container = document.getElementById('quickSignals');

    try {
        let signals;
        if (isApiAvailable) {
            signals = await api.getSignals(currentSymbol);
        } else {
            signals = demoData.signals;
        }

        container.innerHTML = `
            <div class="signal-item">
                <span class="signal-label">Combined</span>
                <span class="signal-badge ${signals.combined_signal.toLowerCase()}">${signals.combined_signal}</span>
            </div>
            <div class="signal-item">
                <span class="signal-label">Momentum</span>
                <span class="signal-badge ${signals.strategies.momentum.signal.toLowerCase()}">${signals.strategies.momentum.signal}</span>
            </div>
            <div class="signal-item">
                <span class="signal-label">Mean Reversion</span>
                <span class="signal-badge ${signals.strategies.mean_reversion.signal.toLowerCase()}">${signals.strategies.mean_reversion.signal}</span>
            </div>
            <div class="signal-item">
                <span class="signal-label">Sentiment</span>
                <span class="signal-badge ${signals.strategies.sentiment.signal.toLowerCase()}">${signals.strategies.sentiment.signal}</span>
            </div>
        `;
    } catch (error) {
        container.innerHTML = '<div class="text-muted">Unable to load signals</div>';
    }
}

async function loadIndicators() {
    const container = document.getElementById('indicators');

    try {
        let indicators;
        if (isApiAvailable) {
            indicators = await api.getIndicators(currentSymbol);
        } else {
            indicators = demoData.indicators;
        }

        const ind = indicators.indicators;
        container.innerHTML = `
            <div class="indicator-item">
                <div class="indicator-label">RSI</div>
                <div class="indicator-value">${ind.rsi?.toFixed(1) || '---'}</div>
            </div>
            <div class="indicator-item">
                <div class="indicator-label">MACD</div>
                <div class="indicator-value">${ind.macd?.toFixed(2) || '---'}</div>
            </div>
            <div class="indicator-item">
                <div class="indicator-label">SMA 20</div>
                <div class="indicator-value">$${ind.sma_20?.toFixed(2) || '---'}</div>
            </div>
            <div class="indicator-item">
                <div class="indicator-label">SMA 50</div>
                <div class="indicator-value">$${ind.sma_50?.toFixed(2) || '---'}</div>
            </div>
        `;
    } catch (error) {
        container.innerHTML = '<div class="text-muted">Unable to load indicators</div>';
    }
}

// ============ Watchlist ============

async function loadWatchlist() {
    const container = document.getElementById('watchlist');

    try {
        let watchlist;
        if (isApiAvailable) {
            watchlist = await api.getWatchlist();
        } else {
            watchlist = demoData.watchlist;
        }

        if (!watchlist.stocks || watchlist.stocks.length === 0) {
            container.innerHTML = '<div class="text-muted">Watchlist empty</div>';
            return;
        }

        container.innerHTML = watchlist.stocks.map(stock => {
            const changeClass = (stock.change_percent || 0) >= 0 ? 'positive' : 'negative';
            const changeSign = (stock.change_percent || 0) >= 0 ? '+' : '';
            return `
                <div class="watchlist-item" onclick="loadSymbol('${stock.symbol}')">
                    <span class="watchlist-symbol">${stock.symbol}</span>
                    <span class="watchlist-price ${changeClass}">
                        $${stock.price?.toFixed(2) || '---'} 
                        <small>${changeSign}${stock.change_percent?.toFixed(2) || '0.00'}%</small>
                    </span>
                </div>
            `;
        }).join('');
    } catch (error) {
        container.innerHTML = '<div class="text-muted">Unable to load watchlist</div>';
    }
}

function loadSymbol(symbol) {
    document.getElementById('symbolInput').value = symbol;
    loadCurrentStock();
}

async function addCurrentToWatchlist() {
    try {
        if (isApiAvailable) {
            await api.addToWatchlist(currentSymbol);
        }
        await loadWatchlist();
    } catch (error) {
        console.error('Error adding to watchlist:', error);
    }
}

// ============ Signals Page ============

async function loadSignalsAnalysis() {
    const symbol = document.getElementById('signalSymbol').value.toUpperCase();
    const container = document.getElementById('signalsResult');

    container.innerHTML = '<div class="loading">Analyzing...</div>';

    try {
        let signals;
        if (isApiAvailable) {
            signals = await api.getSignals(symbol);
        } else {
            signals = demoData.signals;
            signals.symbol = symbol;
        }

        container.innerHTML = `
            <h3>${signals.symbol} Analysis</h3>
            <div class="result-grid">
                <div class="result-item">
                    <div class="result-label">Combined Signal</div>
                    <div class="result-value">
                        <span class="signal-badge ${signals.combined_signal.toLowerCase()}">${signals.combined_signal}</span>
                    </div>
                </div>
            </div>
            <h4 style="margin-top: 1.5rem;">Strategy Breakdown</h4>
            <div class="result-grid">
                ${Object.entries(signals.strategies).map(([key, strat]) => `
                    <div class="result-item">
                        <div class="result-label">${strat.strategy || key}</div>
                        <div class="result-value">
                            <span class="signal-badge ${strat.signal.toLowerCase()}">${strat.signal}</span>
                        </div>
                        <div class="result-label" style="margin-top: 0.5rem;">
                            Confidence: ${((strat.confidence || 0.5) * 100).toFixed(0)}%
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
    } catch (error) {
        container.innerHTML = `<div class="text-muted">Error: ${error.message}</div>`;
    }
}

// ============ Backtest ============

async function runBacktestAnalysis() {
    const symbol = document.getElementById('backtestSymbol').value.toUpperCase();
    const strategy = document.getElementById('backtestStrategy').value;
    const period = document.getElementById('backtestPeriod').value;
    const capital = parseFloat(document.getElementById('backtestCapital').value);

    const container = document.getElementById('backtestResult');
    container.innerHTML = '<div class="loading">Running backtest...</div>';

    try {
        let result;
        if (isApiAvailable) {
            result = await api.runBacktest(symbol, strategy, period, capital);
        } else {
            // Demo result
            result = {
                symbol,
                strategy,
                initial_capital: capital,
                final_equity: capital * 1.15,
                total_return: 15.2,
                num_trades: 12,
                sharpe_ratio: 1.45,
                max_drawdown: 8.3,
                win_rate: 58.3
            };
        }

        const returnClass = result.total_return >= 0 ? 'positive' : 'negative';

        container.innerHTML = `
            <h3>Backtest Results: ${result.symbol} - ${result.strategy}</h3>
            <div class="result-grid">
                <div class="result-item">
                    <div class="result-label">Total Return</div>
                    <div class="result-value ${returnClass}">${result.total_return >= 0 ? '+' : ''}${result.total_return}%</div>
                </div>
                <div class="result-item">
                    <div class="result-label">Final Equity</div>
                    <div class="result-value">$${result.final_equity.toLocaleString()}</div>
                </div>
                <div class="result-item">
                    <div class="result-label">Sharpe Ratio</div>
                    <div class="result-value">${result.sharpe_ratio}</div>
                </div>
                <div class="result-item">
                    <div class="result-label">Max Drawdown</div>
                    <div class="result-value negative">-${result.max_drawdown}%</div>
                </div>
                <div class="result-item">
                    <div class="result-label">Win Rate</div>
                    <div class="result-value">${result.win_rate || 0}%</div>
                </div>
                <div class="result-item">
                    <div class="result-label">Total Trades</div>
                    <div class="result-value">${result.num_trades}</div>
                </div>
            </div>
        `;
    } catch (error) {
        container.innerHTML = `<div class="text-muted">Error: ${error.message}</div>`;
    }
}

// ============ News ============

async function loadNews() {
    const container = document.getElementById('newsFeed');

    try {
        let news;
        if (isApiAvailable) {
            news = await api.getNews(null, 20);
        } else {
            news = demoData.news;
        }

        if (!news.articles || news.articles.length === 0) {
            container.innerHTML = '<div class="text-muted">No news available</div>';
            return;
        }

        container.innerHTML = news.articles.map(article => `
            <div class="news-item">
                <div class="news-title">${article.title}</div>
                <div class="news-meta">
                    <span>${article.source}</span>
                    <span>${article.published}</span>
                    ${article.sentiment ? `<span class="news-sentiment ${article.sentiment}">${article.sentiment}</span>` : ''}
                </div>
            </div>
        `).join('');
    } catch (error) {
        container.innerHTML = '<div class="text-muted">Unable to load news</div>';
    }
}

async function filterNewsBySymbol() {
    const symbol = document.getElementById('newsSymbol').value.toUpperCase();
    const container = document.getElementById('newsFeed');

    if (!symbol) {
        await loadNews();
        return;
    }

    container.innerHTML = '<div class="loading">Loading...</div>';

    try {
        let sentiment;
        if (isApiAvailable) {
            sentiment = await api.getSentiment(symbol);
        } else {
            sentiment = {
                symbol,
                aggregate: { sentiment: 'positive', composite_score: 0.35 },
                articles: demoData.news.articles
            };
        }

        const articles = sentiment.articles || [];

        container.innerHTML = `
            <div class="news-item" style="background: var(--accent-primary); color: white;">
                <div class="news-title">Sentiment Analysis for ${symbol}</div>
                <div class="news-meta" style="color: rgba(255,255,255,0.8);">
                    Overall: ${sentiment.aggregate?.sentiment || 'neutral'} 
                    (Score: ${(sentiment.aggregate?.composite_score || 0).toFixed(2)})
                </div>
            </div>
            ${articles.map(article => `
                <div class="news-item">
                    <div class="news-title">${article.title}</div>
                    <div class="news-meta">
                        <span>${article.source}</span>
                        ${article.sentiment ? `<span class="news-sentiment ${article.sentiment}">${article.sentiment}</span>` : ''}
                    </div>
                </div>
            `).join('')}
        `;
    } catch (error) {
        container.innerHTML = `<div class="text-muted">Error: ${error.message}</div>`;
    }
}

// ============ Chat ============

async function sendChatMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();

    if (!message) return;

    const container = document.getElementById('chatMessages');

    // Add user message
    container.innerHTML += `
        <div class="chat-message user">
            <div class="message-content">${escapeHtml(message)}</div>
        </div>
    `;

    input.value = '';
    container.scrollTop = container.scrollHeight;

    // Add loading
    container.innerHTML += `
        <div class="chat-message bot" id="chatLoading">
            <div class="message-content">Thinking...</div>
        </div>
    `;
    container.scrollTop = container.scrollHeight;

    try {
        let response;
        if (isApiAvailable) {
            response = await api.chat(message, `Current stock: ${currentSymbol}`);
        } else {
            // Demo response
            await new Promise(r => setTimeout(r, 1000));
            response = {
                response: `I understand you're asking about "${message}". As a financial AI assistant, I can help you with stock analysis, trading strategies, and market insights. Currently viewing ${currentSymbol}. What specific aspect would you like to explore?`
            };
        }

        // Remove loading, add response
        document.getElementById('chatLoading').remove();
        container.innerHTML += `
            <div class="chat-message bot">
                <div class="message-content">${formatChatResponse(response.response)}</div>
            </div>
        `;
        container.scrollTop = container.scrollHeight;

    } catch (error) {
        document.getElementById('chatLoading').remove();
        container.innerHTML += `
            <div class="chat-message bot">
                <div class="message-content">Sorry, I encountered an error. Please try again.</div>
            </div>
        `;
    }
}

// ============ Utilities ============

function formatNumber(num) {
    if (!num) return '---';
    if (num >= 1e9) return (num / 1e9).toFixed(2) + 'B';
    if (num >= 1e6) return (num / 1e6).toFixed(2) + 'M';
    if (num >= 1e3) return (num / 1e3).toFixed(2) + 'K';
    return num.toString();
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatChatResponse(text) {
    // Basic markdown-like formatting
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br>');
}

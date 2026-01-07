/**
 * Chart Manager for Algo Trading Bot
 * Uses Lightweight Charts for TradingView-style charts
 */

class ChartManager {
    constructor(containerId) {
        this.containerId = containerId;
        this.chart = null;
        this.candleSeries = null;
        this.volumeSeries = null;
    }

    init() {
        const container = document.getElementById(this.containerId);
        if (!container) return;

        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';

        this.chart = LightweightCharts.createChart(container, {
            width: container.clientWidth,
            height: container.clientHeight || 400,
            layout: {
                background: { type: 'solid', color: isDark ? '#1e293b' : '#ffffff' },
                textColor: isDark ? '#cbd5e1' : '#475569',
            },
            grid: {
                vertLines: { color: isDark ? '#334155' : '#e2e8f0' },
                horzLines: { color: isDark ? '#334155' : '#e2e8f0' },
            },
            crosshair: {
                mode: LightweightCharts.CrosshairMode.Normal,
            },
            rightPriceScale: {
                borderColor: isDark ? '#334155' : '#e2e8f0',
            },
            timeScale: {
                borderColor: isDark ? '#334155' : '#e2e8f0',
                timeVisible: true,
            },
        });

        // Candlestick series
        this.candleSeries = this.chart.addCandlestickSeries({
            upColor: '#10b981',
            downColor: '#ef4444',
            borderDownColor: '#ef4444',
            borderUpColor: '#10b981',
            wickDownColor: '#ef4444',
            wickUpColor: '#10b981',
        });

        // Volume series
        this.volumeSeries = this.chart.addHistogramSeries({
            color: '#3b82f6',
            priceFormat: { type: 'volume' },
            priceScaleId: '',
            scaleMargins: { top: 0.8, bottom: 0 },
        });

        // Resize handler
        window.addEventListener('resize', () => {
            if (this.chart && container) {
                this.chart.applyOptions({
                    width: container.clientWidth,
                    height: container.clientHeight || 400,
                });
            }
        });
    }

    updateTheme(isDark) {
        if (!this.chart) return;

        this.chart.applyOptions({
            layout: {
                background: { type: 'solid', color: isDark ? '#1e293b' : '#ffffff' },
                textColor: isDark ? '#cbd5e1' : '#475569',
            },
            grid: {
                vertLines: { color: isDark ? '#334155' : '#e2e8f0' },
                horzLines: { color: isDark ? '#334155' : '#e2e8f0' },
            },
            rightPriceScale: {
                borderColor: isDark ? '#334155' : '#e2e8f0',
            },
            timeScale: {
                borderColor: isDark ? '#334155' : '#e2e8f0',
            },
        });
    }

    setData(data) {
        if (!this.candleSeries || !this.volumeSeries) return;

        // Transform data for Lightweight Charts
        const candleData = data.map(d => ({
            time: d.date,
            open: d.open,
            high: d.high,
            low: d.low,
            close: d.close,
        }));

        const volumeData = data.map(d => ({
            time: d.date,
            value: d.volume,
            color: d.close >= d.open ? 'rgba(16, 185, 129, 0.5)' : 'rgba(239, 68, 68, 0.5)',
        }));

        this.candleSeries.setData(candleData);
        this.volumeSeries.setData(volumeData);

        this.chart.timeScale().fitContent();
    }

    addMarker(time, text, position = 'aboveBar', color = '#3b82f6') {
        if (!this.candleSeries) return;

        const markers = [{
            time,
            position,
            color,
            shape: position === 'aboveBar' ? 'arrowDown' : 'arrowUp',
            text,
        }];

        this.candleSeries.setMarkers(markers);
    }

    destroy() {
        if (this.chart) {
            this.chart.remove();
            this.chart = null;
        }
    }
}

// Export
window.ChartManager = ChartManager;

from flask import Flask, render_template_string, request
import urllib.request
import json

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Crypto AI Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: Tahoma, sans-serif; background-color: #121212; color: white; text-align: center; padding: 20px; transition: 0.3s; }
        .card { background-color: #1e1e1e; padding: 20px; border-radius: 15px; box-shadow: 0 4px 8px rgba(0,0,0,0.5); max-width: 500px; margin: auto; margin-bottom: 20px; }
        h1 { color: #f39c12; font-size: 22px; margin-bottom: 10px;}
        .header-bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
        select.lang-select { background-color: #333; color: white; border: 1px solid #555; padding: 5px; border-radius: 5px; font-size: 12px;}
        select.coin-select { width: 100%; padding: 10px; margin: 10px 0; border-radius: 8px; background-color: #333; color: white; border: none; font-size: 16px; }
        button.analyze { width: 100%; background-color: #3498db; color: white; border: none; padding: 15px; font-size: 18px; border-radius: 8px; cursor: pointer; transition: 0.3s; }
        button.analyze:hover { background-color: #2980b9; }
        .result { margin-top: 20px; font-size: 18px; padding: 15px; border-radius: 8px; display: none; }
        .bull { color: #2ecc71; background-color: rgba(46, 204, 113, 0.2); border: 1px solid #2ecc71; }
        .bear { color: #e74c3c; background-color: rgba(231, 76, 60, 0.2); border: 1px solid #e74c3c; }
        .price { color: #f1c40f; font-size: 22px; margin: 10px 0; font-weight: bold; }
        .chart-container { width: 100%; height: 200px; margin-top: 15px; display: none; background: #2a2a2a; border-radius: 8px; padding: 10px;}
        .ltr { direction: ltr; text-align: left; }
        
        .developer-card { background-color: #1e1e1e; padding: 15px; border-radius: 10px; max-width: 500px; margin: auto; border-top: 3px solid #f39c12; }
        .developer-card h3 { margin: 0 0 10px 0; color: #f39c12; font-size: 18px; }
        .developer-card p { margin: 5px 0; font-size: 14px; color: #ccc; }
        .developer-card a { color: #3498db; text-decoration: none; }
        .developer-card a:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <div class="card" id="main-card">
        <div class="header-bar">
            <span style="color:#fff; font-size:12px;">Crypto AI</span>
            <select class="lang-select" id="lang-select" onchange="changeLanguage()">
                <option value="fa">فارسی</option>
                <option value="en">English</option>
                <option value="ar">العربية</option>
                <option value="es">Español</option>
            </select>
        </div>
        
        <h1 id="title">🚀 داشبورد هوشمند ارز</h1>
        
        <select class="coin-select" id="coin-select">
            <option value="bitcoin">بیت‌کوین (Bitcoin)</option>
            <option value="ethereum">اتریوم (Ethereum)</option>
            <option value="solana">سولانا (Solana)</option>
            <option value="dogecoin">دوج‌کوین (Dogecoin)</option>
            <option value="ripple">ریپل (XRP)</option>
            <option value="cardano">کاردانو (Cardano)</option>
        </select>

        <button class="analyze" onclick="analyze()" id="btn-analyze">تحلیل هوشمند</button>
        
        <div id="result-box" class="result">
            <div id="price-display" class="price"></div>
            <div id="trend-display"></div>
        </div>

        <div class="chart-container" id="chart-box">
            <canvas id="priceChart"></canvas>
        </div>
    </div>

    <div class="developer-card">
        <h3>👨‍💻 درباره سازنده</h3>
        <p><strong>نام:</strong> Abdulbashir Sadiqi (جمیل)</p>
        <p><strong>شماره واتساپ:</strong> <a href="https://wa.me/93730304000" target="_blank">+93 730 304 000</a></p>
        <p><strong>ایمیل:</strong> <a href="mailto:Abdulbashir92@gmail.com">Abdulbashir92@gmail.com</a></p>
    </div>

    <script>
        let currentLang = 'fa'; 
        let myChart = null;

        const translations = {
            fa: { title: "🚀 داشبورد هوشمند ارز", btn: "تحلیل هوشمند", price: "قیمت: ", bull: "✅ روند صعودی", bear: "🔻 روند نزولی", above: "% بالاتر از میانگین است.", below: "% پایین‌تر از میانگین است.", dir: "rtl" },
            en: { title: "🚀 Crypto AI Dashboard", btn: "Smart Analyze", price: "Price: ", bull: "✅ Bullish Trend", bear: "🔻 Bearish Trend", above: "% above average.", below: "% below average.", dir: "ltr" },
            ar: { title: "🚀 لوحة الذكاء الاصطناعي", btn: "تحليل ذكي", price: "السعر: ", bull: "✅ اتجاه صاعد", bear: "🔻 اتجاه هابط", above: "% أعلى من المتوسط.", below: "% أقل من المتوسط.", dir: "rtl" },
            es: { title: "🚀 Panel de IA Crypto", btn: "Análisis Inteligente", price: "Precio: ", bull: "✅ Tendencia Alcista", bear: "🔻 Tendencia Bajista", above: "% por encima del promedio.", below: "% por debajo del promedio.", dir: "ltr" }
        };

        function changeLanguage() {
            currentLang = document.getElementById('lang-select').value;
            const t = translations[currentLang];
            document.documentElement.dir = t.dir;
            if(t.dir === 'ltr') document.getElementById('main-card').classList.add('ltr');
            else document.getElementById('main-card').classList.remove('ltr');
            document.getElementById('title').innerText = t.title;
            document.getElementById('btn-analyze').innerText = t.btn;
            document.getElementById('result-box').style.display = 'none';
            document.getElementById('chart-box').style.display = 'none';
        }

        function analyze() {
            const coin = document.getElementById('coin-select').value;
            const box = document.getElementById('result-box');
            const priceDisplay = document.getElementById('price-display');
            const trendDisplay = document.getElementById('trend-display');
            const chartBox = document.getElementById('chart-box');
            const t = translations[currentLang];
            
            box.style.display = 'block';
            box.className = 'result';
            priceDisplay.innerHTML = '...';
            trendDisplay.innerHTML = '';
            chartBox.style.display = 'none';
            
            fetch('/api/analyze?coin=' + coin)
                .then(response => response.json())
                .then(data => {
                    if(data.error) { priceDisplay.innerHTML = 'Error!'; return; }
                    
                    priceDisplay.innerHTML = t.price + '$' + data.price;
                    
                    if (data.trend === 'Bullish') {
                        box.className = 'result bull';
                        trendDisplay.innerHTML = t.bull + '<br>' + t.price + data.diff + t.above;
                    } else {
                        box.className = 'result bear';
                        trendDisplay.innerHTML = t.bear + '<br>' + t.price + data.diff + t.below;
                    }
                    renderChart(data.history);
                })
                .catch(error => { priceDisplay.innerHTML = 'Network Error!'; });
        }

        function renderChart(prices) {
            const chartBox = document.getElementById('chart-box');
            chartBox.style.display = 'block';
            if (myChart) { myChart.destroy(); }

            const ctx = document.getElementById('priceChart').getContext('2d');
            myChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: prices.map((_, i) => i),
                    datasets: [{
                        label: 'Price (USD)',
                        data: prices,
                        borderColor: '#2ecc71',
                        backgroundColor: 'rgba(46, 204, 113, 0.1)',
                        borderWidth: 2,
                        tension: 0.4,
                        fill: true,
                        pointRadius: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { display: false },
                        y: { grid: { color: '#444' }, ticks: { color: '#aaa', font: { family: 'Arial' } } }
                    }
                }
            });
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/analyze')
def analyze():
    coin = request.args.get('coin', 'bitcoin')
    try:
        url_price = f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies=usd"
        response_price = urllib.request.urlopen(url_price)
        data_price = json.loads(response_price.read().decode())
        current_price = data_price[coin]['usd']
        
        url_chart = f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart?vs_currency=usd&days=7"
        response_chart = urllib.request.urlopen(url_chart)
        data_chart = json.loads(response_chart.read().decode())
        
        history_prices = [p[1] for p in data_chart['prices']]
        avg_price = sum(history_prices) / len(history_prices)
        
        if current_price > avg_price:
            trend = 'Bullish'
            diff = round(((current_price - avg_price) / avg_price) * 100, 1)
        else:
            trend = 'Bearish'
            diff = round(((avg_price - current_price) / avg_price) * 100, 1)
            
        return {
            "price": f"{current_price:,}", 
            "trend": trend, 
            "diff": diff,
            "history": history_prices[::6] 
        }
    except Exception as e:
        return {"error": str(e)}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

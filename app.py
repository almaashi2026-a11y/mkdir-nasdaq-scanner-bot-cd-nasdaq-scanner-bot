from flask import Flask, request, jsonify
from scanner import NasdaqScanner
import json
import os

app = Flask(__name__)
scanner = NasdaqScanner()

# قائمة لتخزين إشارات التداول
signals = []

@app.route('/scan', methods=['GET'])
def scan():
    """نقطة نهاية لبدء المسح اليدوي"""
    results = scanner.scan_stocks()
    whales = scanner.find_whale_activity(results)
    
    # تخزين الإشارات
    for whale in whales:
        signal = {
            'symbol': whale['symbol'],
            'price': whale['price'],
            'volume': whale['volume'],
            'action': 'buy',
            'timestamp': str(scanner.get_current_time())
        }
        signals.append(signal)
    
    return jsonify({
        'status': 'success',
        'total_stocks': len(results),
        'whales_found': len(whales),
        'signals': signals[-10:]  # آخر 10 إشارات
    })

@app.route('/webhook', methods=['POST'])
def webhook():
    """نقطة نهاية لاستقبال إشارات TradingView"""
    data = request.json
    print(f"📩 استلمت إشارة: {data}")
    
    # هنا تضيف منطق التنفيذ (الاتصال بـ Alpaca أو IBKR)
    # مثلاً:
    # if data['action'] == 'buy':
    #     execute_buy_order(data['symbol'], data['price'])
    
    return jsonify({'status': 'received'}), 200

@app.route('/signals', methods=['GET'])
def get_signals():
    """استعراض الإشارات المخزنة"""
    return jsonify({'signals': signals})

@app.route('/')
def home():
    return "🚀 Nasdaq Scanner Bot is running!"

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)

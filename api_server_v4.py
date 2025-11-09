"""
競艇予想AI v4.0 - 統合APIサーバー
ワンクリック予想（自動データ取得 + AI予測）
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime
import logging

# 自作モジュール
from kyotei_data_collector import KyoteiDataCollector
from multi_target_predictor import MultiTargetKyoteiPredictor

app = Flask(__name__)
CORS(app)

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# グローバル変数
data_collector = KyoteiDataCollector()
predictor = MultiTargetKyoteiPredictor()
prediction_history = []

# ============================================================
# エンドポイント
# ============================================================

@app.route('/')
def index():
    """ヘルスチェック"""
    return jsonify({
        'status': 'ok',
        'service': '競艇予想AI v4.0 - ワンクリック予想',
        'version': '4.0.0',
        'features': [
            '自動データ収集',
            '本命・中穴・大穴予想',
            '期待値計算',
            '最小入力（2項目のみ）'
        ],
        'endpoints': {
            'one_click_predict': '/api/v4/predict',
            'manual_predict': '/api/v4/predict/manual',
            'stats': '/api/v4/stats',
            'expected_value': '/api/v4/expected-value'
        }
    })

@app.route('/api/v4/predict', methods=['POST'])
def one_click_predict():
    """
    ワンクリック予想（メイン機能）
    
    Request:
    {
        "venue": "大村",
        "race_number": 12,
        "date": "20251101"  // オプション、省略時は今日
    }
    
    Response:
    {
        "prediction_id": "pred_...",
        "race_info": {...},
        "predictions": {
            "honmei": [...],
            "chuuane": [...],
            "ooane": [...]
        },
        "expected_values": [...],
        "auto_collected": true
    }
    """
    
    try:
        data = request.json
        
        # バリデーション
        if not data or 'venue' not in data or 'race_number' not in data:
            return jsonify({'error': '競艇場とレース番号が必要です'}), 400
        
        venue = data['venue']
        race_number = data['race_number']
        date = data.get('date', None)
        
        logger.info(f"📡 ワンクリック予想リクエスト: {venue} {race_number}R")
        
        # ========================================
        # ステップ1: データ自動収集
        # ========================================
        
        logger.info("ステップ1: データ自動収集中...")
        
        try:
            race_data = data_collector.collect_race_data(
                venue_name=venue,
                race_number=race_number,
                date=date
            )
            auto_collected = True
            
        except Exception as e:
            logger.error(f"データ収集失敗: {e}")
            return jsonify({
                'error': 'データ収集に失敗しました',
                'detail': str(e),
                'solution': '手動入力モード(/api/v4/predict/manual)をお試しください'
            }), 503
        
        # ========================================
        # ステップ2: AI予測実行
        # ========================================
        
        logger.info("ステップ2: AI予測実行中...")
        
        try:
            predictions = predictor.predict_multi_target(race_data)
            
        except Exception as e:
            logger.error(f"予測失敗: {e}")
            return jsonify({
                'error': '予測に失敗しました',
                'detail': str(e)
            }), 500
        
        # ========================================
        # ステップ3: 期待値計算
        # ========================================
        
        logger.info("ステップ3: 期待値計算中...")
        
        try:
            expected_values = predictor.calculate_expected_value(
                predictions,
                race_data.get('odds', {})
            )
            
        except Exception as e:
            logger.warning(f"期待値計算失敗: {e}")
            expected_values = []
        
        # ========================================
        # レスポンス生成
        # ========================================
        
        prediction_id = f"pred_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        response = {
            'prediction_id': prediction_id,
            'venue': venue,
            'race_number': race_number,
            'date': race_data.get('date'),
            
            # レース情報
            'race_info': {
                'name': race_data.get('race_info', {}).get('race_name', ''),
                'distance': race_data.get('race_info', {}).get('distance', ''),
                'deadline': race_data.get('race_info', {}).get('deadline', ''),
                'weather': race_data.get('weather', {}).get('weather', ''),
                'wind_speed': race_data.get('weather', {}).get('wind_speed', 0),
                'wave_height': race_data.get('weather', {}).get('wave_height', 0)
            },
            
            # 予想結果
            'predictions': {
                'honmei': {
                    'description': '本命予想（的中率重視）',
                    'target_odds': '2-10倍',
                    'top_picks': predictions['honmei']
                },
                'chuuane': {
                    'description': '中穴予想（配当10-50倍狙い）',
                    'target_odds': '10-50倍',
                    'top_picks': predictions['chuuane']
                },
                'ooane': {
                    'description': '大穴予想（配当50倍以上狙い）',
                    'target_odds': '50倍以上',
                    'top_picks': predictions['ooane']
                }
            },
            
            # 期待値ランキング
            'expected_values': expected_values[:10],
            
            # メタ情報
            'auto_collected': auto_collected,
            'collected_data_summary': {
                'boats_count': len(race_data.get('boats', [])),
                'has_odds': bool(race_data.get('odds')),
                'has_tenji': bool(race_data.get('tenji'))
            },
            
            'timestamp': datetime.now().isoformat(),
            'version': '4.0.0'
        }
        
        # 履歴に保存
        prediction_history.append({
            'prediction_id': prediction_id,
            'request': data,
            'response': response,
            'race_data': race_data,
            'timestamp': datetime.now().isoformat()
        })
        
        # 最新100件のみ保持
        if len(prediction_history) > 100:
            prediction_history.pop(0)
        
        logger.info(f"✅ 予想完了: {prediction_id}")
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"❌ エラー: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v4/predict/manual', methods=['POST'])
def manual_predict():
    """
    手動入力モード（データ収集失敗時のフォールバック）
    
    Request:
    {
        "venue": "大村",
        "race_number": 12,
        "boats": [...],  // 手動入力データ
        "odds": {...},   // オプション
        "tenji": {...},  // オプション
        "weather": {...} // オプション
    }
    """
    
    try:
        data = request.json
        
        logger.info(f"📝 手動入力予想リクエスト: {data['venue']} {data['race_number']}R")
        
        # 予測実行
        predictions = predictor.predict_multi_target(data)
        
        # 期待値計算
        expected_values = []
        if 'odds' in data:
            expected_values = predictor.calculate_expected_value(
                predictions,
                data['odds']
            )
        
        prediction_id = f"pred_manual_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        response = {
            'prediction_id': prediction_id,
            'predictions': predictions,
            'expected_values': expected_values,
            'auto_collected': False,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"❌ 手動予想エラー: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v4/stats', methods=['GET'])
def get_stats():
    """統計情報取得"""
    
    total_predictions = len(prediction_history)
    
    # 的中率計算（結果登録済みのもの）
    with_results = [p for p in prediction_history if 'actual_result' in p]
    
    hit_rates = {
        'honmei': 0,
        'chuuane': 0,
        'ooane': 0
    }
    
    if with_results:
        for pred in with_results:
            actual = pred['actual_result']
            
            # 各カテゴリで的中判定
            for category in ['honmei', 'chuuane', 'ooane']:
                top_pred = pred['response']['predictions'][category]['top_picks'][0]['boats']
                if top_pred == actual:
                    hit_rates[category] += 1
        
        for category in hit_rates:
            hit_rates[category] = round(hit_rates[category] / len(with_results), 3)
    
    return jsonify({
        'total_predictions': total_predictions,
        'results_registered': len(with_results),
        'hit_rates': hit_rates,
        'average_expected_value': 0.0,  # TODO: 計算
        'most_profitable_category': 'chuuane',  # TODO: 計算
        'version': '4.0.0'
    })

@app.route('/api/v4/result', methods=['POST'])
def register_result():
    """
    レース結果登録
    
    Request:
    {
        "prediction_id": "pred_...",
        "actual_result": [1, 4, 3],
        "actual_odds": 25.5
    }
    """
    
    try:
        data = request.json
        
        prediction_id = data['prediction_id']
        actual_result = data['actual_result']
        actual_odds = data.get('actual_odds', 0)
        
        # 予測を探す
        pred_record = None
        for record in prediction_history:
            if record['prediction_id'] == prediction_id:
                pred_record = record
                break
        
        if not pred_record:
            return jsonify({'error': '予測IDが見つかりません'}), 404
        
        # 的中判定
        predictions = pred_record['response']['predictions']
        
        hit_honmei = predictions['honmei']['top_picks'][0]['boats'] == actual_result
        hit_chuuane = any(p['boats'] == actual_result for p in predictions['chuuane']['top_picks'][:5])
        hit_ooane = any(p['boats'] == actual_result for p in predictions['ooane']['top_picks'][:10])
        
        # 結果を記録
        pred_record['actual_result'] = actual_result
        pred_record['actual_odds'] = actual_odds
        pred_record['hit_honmei'] = hit_honmei
        pred_record['hit_chuuane'] = hit_chuuane
        pred_record['hit_ooane'] = hit_ooane
        
        # 配当カテゴリ判定
        if actual_odds < 10:
            category = 'honmei'
        elif actual_odds < 50:
            category = 'chuuane'
        else:
            category = 'ooane'
        
        pred_record['result_category'] = category
        
        logger.info(f"結果登録: {prediction_id} - {category} - {'🎯的中' if hit_honmei else '❌'}")
        
        return jsonify({
            'success': True,
            'actual_result': '-'.join(map(str, actual_result)),
            'actual_odds': actual_odds,
            'category': category,
            'hit_honmei': hit_honmei,
            'hit_chuuane': hit_chuuane,
            'hit_ooane': hit_ooane
        })
        
    except Exception as e:
        logger.error(f"❌ 結果登録エラー: {e}")
        return jsonify({'error': str(e)}), 500

# ============================================================
# エラーハンドラー
# ============================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'エンドポイントが見つかりません'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'サーバーエラーが発生しました'}), 500

# ============================================================
# メイン実行
# ============================================================

if __name__ == '__main__':
    print("=" * 60)
    print("🚤 競艇予想AI v4.0 APIサーバー起動")
    print("=" * 60)
    print("新機能:")
    print("  ✓ ワンクリック予想（自動データ取得）")
    print("  ✓ 本命・中穴・大穴の3段階予想")
    print("  ✓ 期待値計算")
    print("  ✓ 最小入力（競艇場 + レース番号のみ）")
    print("=" * 60)
    print("URL: http://localhost:5000")
    print("=" * 60)
    
    # モデル読み込み（事前訓練が必要）
    try:
        predictor.honmei_model = joblib.load('models/honmei_model_v4.pkl')
        predictor.chuuane_model = joblib.load('models/chuuane_model_v4.pkl')
        predictor.ooane_model = joblib.load('models/ooane_model_v4.pkl')
        predictor.scaler = joblib.load('models/scaler_v4.pkl')
        print("✅ モデル読み込み完了")
    except:
        print("⚠️ モデルが見つかりません。訓練が必要です。")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )

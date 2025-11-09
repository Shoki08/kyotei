"""
競艇予想AI v4.0 - 中穴・大穴特化モデル
本命・中穴・大穴を別々に予測する3段階予想システム
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
import lightgbm as lgb
from tensorflow import keras
from tensorflow.keras import layers
import joblib

class MultiTargetKyoteiPredictor:
    """
    本命・中穴・大穴の3段階予想システム
    """
    
    def __init__(self):
        # 3つの異なるモデル
        self.honmei_model = None    # 本命モデル（的中率最大化）
        self.chuuane_model = None   # 中穴モデル（配当10-50倍）
        self.ooane_model = None     # 大穴モデル（配当50倍以上）
        
        self.scaler = StandardScaler()
        
    def engineer_features_with_odds(self, race_data):
        """
        オッズ情報を含む特徴量エンジニアリング
        
        Parameters:
        -----------
        race_data : dict
            自動収集したレースデータ
        
        Returns:
        --------
        np.array : 特徴量ベクトル
        """
        
        boats = race_data['boats']
        odds = race_data.get('odds', {})
        tenji = race_data.get('tenji', {})
        weather = race_data.get('weather', {})
        
        features = []
        
        for i, boat in enumerate(boats):
            boat_features = []
            
            # === 基本特徴量 ===
            boat_features.append(boat.get('national_rate', 5.0))
            boat_features.append(boat.get('local_rate', 5.0))
            boat_features.append(boat.get('motor_rate', 30.0))
            boat_features.append(boat.get('boat_rate', 30.0))
            boat_features.append(boat.get('st_average', 0.15))
            
            # 級別のエンコード
            class_map = {'A1': 4, 'A2': 3, 'B1': 2, 'B2': 1}
            boat_features.append(class_map.get(boat.get('class', 'B1'), 2))
            
            # === オッズ特徴量（重要！）===
            boat_num = i + 1
            
            # この艇が絡む3連単の平均オッズ
            avg_odds_with_this_boat = self._calculate_avg_odds(boat_num, odds)
            boat_features.append(avg_odds_with_this_boat)
            
            # 単勝オッズ（人気度の指標）
            tansho_odds = self._get_tansho_odds(boat_num, odds)
            boat_features.append(tansho_odds)
            
            # オッズから計算した信頼度
            confidence = 1.0 / (tansho_odds + 1.0) if tansho_odds > 0 else 0.5
            boat_features.append(confidence)
            
            # === 展示特徴量 ===
            tenji_time = tenji.get('tenji_time', {}).get(boat_num, {}).get('time', 0.0)
            tenji_rank = tenji.get('tenji_time', {}).get(boat_num, {}).get('rank', 3)
            
            boat_features.append(tenji_time)
            boat_features.append(tenji_rank)
            
            # === 天候特徴量 ===
            boat_features.append(weather.get('wind_speed', 0.0))
            boat_features.append(weather.get('wave_height', 0))
            
            # === コース特徴量 ===
            course_advantage = [2.0, 1.1, 0.8, 0.6, 0.5, 0.4]
            boat_features.append(course_advantage[i])
            
            features.extend(boat_features)
        
        # === 相対特徴量 ===
        all_rates = [b.get('national_rate', 5.0) for b in boats]
        all_motors = [b.get('motor_rate', 30.0) for b in boats]
        
        for i, boat in enumerate(boats):
            # 実力差
            rate_diff = boat.get('national_rate', 5.0) - np.mean(all_rates)
            motor_diff = boat.get('motor_rate', 30.0) - np.mean(all_motors)
            
            features.append(rate_diff)
            features.append(motor_diff)
        
        # === オッズの分散（荒れ度の指標）===
        odds_variance = self._calculate_odds_variance(odds)
        features.append(odds_variance)
        
        return np.array(features).reshape(1, -1)
    
    def _calculate_avg_odds(self, boat_num, odds_data):
        """この艇が絡む組み合わせの平均オッズ"""
        if not odds_data or 'sanrentan' not in odds_data:
            return 50.0  # デフォルト
        
        sanrentan = odds_data['sanrentan']
        relevant_odds = []
        
        for combo, odd in sanrentan.items():
            if str(boat_num) in combo:
                relevant_odds.append(odd)
        
        return np.mean(relevant_odds) if relevant_odds else 50.0
    
    def _get_tansho_odds(self, boat_num, odds_data):
        """単勝オッズ取得（推定）"""
        # 実際は単勝オッズを取得
        # ここでは3連単オッズから推定
        avg_odds = self._calculate_avg_odds(boat_num, odds_data)
        return max(1.0, avg_odds / 20.0)
    
    def _calculate_odds_variance(self, odds_data):
        """オッズの分散（荒れ度）"""
        if not odds_data or 'sanrentan' not in odds_data:
            return 0.0
        
        all_odds = list(odds_data['sanrentan'].values())
        return np.var(all_odds) if all_odds else 0.0
    
    def build_honmei_model(self):
        """本命モデル構築（的中率最大化）"""
        
        # LightGBM - 精度重視
        self.honmei_model = lgb.LGBMClassifier(
            objective='multiclass',
            num_class=6,
            n_estimators=1000,
            learning_rate=0.03,
            max_depth=10,
            num_leaves=31,
            min_child_samples=30,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_alpha=0.3,  # 正則化強め
            reg_lambda=0.3,
            random_state=42
        )
        
        return self.honmei_model
    
    def build_chuuane_model(self):
        """中穴モデル構築（配当10-50倍狙い）"""
        
        # Gradient Boosting - バランス型
        self.chuuane_model = GradientBoostingClassifier(
            n_estimators=500,
            learning_rate=0.05,
            max_depth=8,
            min_samples_split=20,
            min_samples_leaf=10,
            subsample=0.8,
            random_state=42
        )
        
        return self.chuuane_model
    
    def build_ooane_model(self):
        """大穴モデル構築（配当50倍以上狙い）"""
        
        # Random Forest - 多様性重視
        self.ooane_model = RandomForestClassifier(
            n_estimators=500,
            max_depth=12,
            min_samples_split=10,
            min_samples_leaf=5,
            max_features='sqrt',
            bootstrap=True,
            random_state=42
        )
        
        return self.ooane_model
    
    def train_models(self, training_data):
        """
        3つのモデルを訓練
        
        Parameters:
        -----------
        training_data : list of dict
            訓練データ（オッズ情報を含む）
        """
        
        print("="*60)
        print("マルチターゲット予想モデル訓練")
        print("="*60)
        
        X = []
        y_honmei = []     # 本命（1着）
        y_chuuane = []    # 中穴（2着）
        y_ooane = []      # 大穴（3着）
        
        # 特徴量作成
        for race in training_data:
            features = self.engineer_features_with_odds(race)
            X.append(features[0])
            
            result = race['result']
            actual_odds = race.get('actual_odds', 20.0)  # 実際の配当
            
            # 本命: 配当10倍未満の1着
            if actual_odds < 10.0:
                y_honmei.append(result[0] - 1)
            else:
                y_honmei.append(-1)  # 除外
            
            # 中穴: 配当10-50倍の1着
            if 10.0 <= actual_odds < 50.0:
                y_chuuane.append(result[0] - 1)
            else:
                y_chuuane.append(-1)
            
            # 大穴: 配当50倍以上の1着
            if actual_odds >= 50.0:
                y_ooane.append(result[0] - 1)
            else:
                y_ooane.append(-1)
        
        X = np.array(X)
        y_honmei = np.array(y_honmei)
        y_chuuane = np.array(y_chuuane)
        y_ooane = np.array(y_ooane)
        
        # スケーリング
        X_scaled = self.scaler.fit_transform(X)
        
        # 本命モデル訓練
        print("\n[1] 本命モデル訓練中...")
        honmei_X = X_scaled[y_honmei >= 0]
        honmei_y = y_honmei[y_honmei >= 0]
        
        self.build_honmei_model()
        self.honmei_model.fit(honmei_X, honmei_y)
        print(f"  ✓ 訓練完了（{len(honmei_X)}レース）")
        
        # 中穴モデル訓練
        print("\n[2] 中穴モデル訓練中...")
        chuuane_X = X_scaled[y_chuuane >= 0]
        chuuane_y = y_chuuane[y_chuuane >= 0]
        
        self.build_chuuane_model()
        self.chuuane_model.fit(chuuane_X, chuuane_y)
        print(f"  ✓ 訓練完了（{len(chuuane_X)}レース）")
        
        # 大穴モデル訓練
        print("\n[3] 大穴モデル訓練中...")
        ooane_X = X_scaled[y_ooane >= 0]
        ooane_y = y_ooane[y_ooane >= 0]
        
        self.build_ooane_model()
        self.ooane_model.fit(ooane_X, ooane_y)
        print(f"  ✓ 訓練完了（{len(ooane_X)}レース）")
        
        print("\n" + "="*60)
        print("訓練完了！")
        print("="*60)
    
    def predict_multi_target(self, race_data):
        """
        3段階予想実行
        
        Returns:
        --------
        dict : 本命・中穴・大穴の予想
        """
        
        features = self.engineer_features_with_odds(race_data)
        features_scaled = self.scaler.transform(features)
        
        # 各モデルで予測
        honmei_probs = self.honmei_model.predict_proba(features_scaled)[0]
        chuuane_probs = self.chuuane_model.predict_proba(features_scaled)[0]
        ooane_probs = self.ooane_model.predict_proba(features_scaled)[0]
        
        # 3連単の全組み合わせを評価
        honmei_combos = self._generate_combinations(honmei_probs, target='honmei')
        chuuane_combos = self._generate_combinations(chuuane_probs, target='chuuane')
        ooane_combos = self._generate_combinations(ooane_probs, target='ooane')
        
        return {
            'honmei': honmei_combos[:5],      # TOP5
            'chuuane': chuuane_combos[:10],   # TOP10
            'ooane': ooane_combos[:15],       # TOP15
            'probabilities': {
                'honmei': honmei_probs.tolist(),
                'chuuane': chuuane_probs.tolist(),
                'ooane': ooane_probs.tolist()
            }
        }
    
    def _generate_combinations(self, probs, target='honmei'):
        """組み合わせ生成"""
        
        combinations = []
        
        for first in range(6):
            for second in range(6):
                if second == first:
                    continue
                for third in range(6):
                    if third == first or third == second:
                        continue
                    
                    # スコア計算（ターゲットにより重み調整）
                    if target == 'honmei':
                        # 本命: 1着重視
                        score = probs[first] * 1.5 + probs[second] * 0.5 + probs[third] * 0.3
                    elif target == 'chuuane':
                        # 中穴: バランス型
                        score = probs[first] * 1.0 + probs[second] * 0.8 + probs[third] * 0.6
                    else:  # ooane
                        # 大穴: 2着・3着も重視
                        score = probs[first] * 0.8 + probs[second] * 1.0 + probs[third] * 0.9
                    
                    combinations.append({
                        'boats': [first + 1, second + 1, third + 1],
                        'score': float(score),
                        'confidence': min(95, max(30, int(score * 100)))
                    })
        
        # スコア順にソート
        combinations.sort(key=lambda x: x['score'], reverse=True)
        
        return combinations
    
    def calculate_expected_value(self, predictions, odds_data):
        """
        期待値計算
        
        期待値 = 的中確率 × 配当 - 投資額
        """
        
        results = []
        
        for pred_type in ['honmei', 'chuuane', 'ooane']:
            for pred in predictions[pred_type]:
                boats = pred['boats']
                combo_key = f"{boats[0]}-{boats[1]}-{boats[2]}"
                
                # オッズ取得
                odds = odds_data.get('sanrentan', {}).get(combo_key, 0)
                
                if odds > 0:
                    # 的中確率（予測スコアから推定）
                    hit_prob = pred['score'] / 3.0
                    
                    # 期待値計算（100円賭けた場合）
                    expected_value = (hit_prob * odds * 100) - 100
                    
                    results.append({
                        'combination': combo_key,
                        'type': pred_type,
                        'odds': odds,
                        'hit_probability': hit_prob,
                        'expected_value': expected_value,
                        'roi': expected_value  # 投資収益率
                    })
        
        # 期待値順にソート
        results.sort(key=lambda x: x['expected_value'], reverse=True)
        
        return results


# ============================================================
# 使用例
# ============================================================

if __name__ == '__main__':
    
    predictor = MultiTargetKyoteiPredictor()
    
    # サンプル訓練データ（実際はもっと大量に必要）
    training_data = [
        {
            'boats': [...],  # 6艇分
            'odds': {'sanrentan': {'1-4-3': 12.5, ...}},
            'tenji': {...},
            'weather': {...},
            'result': [1, 4, 3],
            'actual_odds': 12.5  # 実際の配当
        },
        # ... 1000レース以上
    ]
    
    # モデル訓練
    # predictor.train_models(training_data)
    
    # 予想実行
    race_data = {
        'venue': '大村',
        'boats': [...],
        'odds': {...},
        'tenji': {...},
        'weather': {...}
    }
    
    # prediction = predictor.predict_multi_target(race_data)
    
    # print("\n本命予想:")
    # for pred in prediction['honmei'][:3]:
    #     print(f"  {'-'.join(map(str, pred['boats']))} (信頼度: {pred['confidence']}%)")
    
    # print("\n中穴予想:")
    # for pred in prediction['chuuane'][:5]:
    #     print(f"  {'-'.join(map(str, pred['boats']))} (信頼度: {pred['confidence']}%)")
    
    # print("\n大穴予想:")
    # for pred in prediction['ooane'][:5]:
    #     print(f"  {'-'.join(map(str, pred['boats']))} (信頼度: {pred['confidence']}%)")

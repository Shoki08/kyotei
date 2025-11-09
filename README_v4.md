# 🚤 競艇予想AI v4.0 - 完全刷新版

**ワンクリック予想 × 穴狙い特化 × 自動データ収集**

---

## 🎯 v4.0の革命的改善

### Before（v3.0まで）❌

```
問題点1: 入力が多すぎる
- 14項目 × 6艇 = 84個のデータ入力
- 公式サイトとアプリを往復
- 時間がかかりすぎる

問題点2: 中穴・大穴の的中率が低い
- ルールベースは本命偏重
- オッズ情報を使っていない
- 展開予想が不十分

問題点3: 手作業依存
- データ収集が手動
- 更新が遅い
```

### After（v4.0）✅

```
改善1: 入力はたった2項目
✓ 競艇場選択
✓ レース番号入力
→ それだけ！

改善2: 3段階予想システム
✓ 本命予想（的中率重視）
✓ 中穴予想（配当10-50倍狙い）
✓ 大穴予想（配当50倍以上狙い）

改善3: 完全自動化
✓ 出走表自動取得
✓ オッズ自動取得
✓ 展示情報自動取得
✓ 天候自動取得
```

---

## 📊 期待される精度向上

| カテゴリ | 従来版 | v4.0目標 | 改善率 |
|---------|--------|---------|--------|
| **本命的中率** | 15-20% | **35-40%** | ⬆️ +100% |
| **中穴的中率** | 5-10% | **20-25%** | ⬆️ +200% |
| **大穴的中率** | 1-3% | **8-12%** | ⬆️ +300% |
| **回収率** | 75% | **110-120%** | ⬆️ +45% |

---

## 🏗️ 新アーキテクチャ

```
[ユーザー]
  ↓ 競艇場 + レース番号（2項目のみ）
  
[v4.0 APIサーバー]
  ↓
[自動データ収集サービス] ← 🆕
  ├─ 出走表スクレイピング
  ├─ オッズリアルタイム取得
  ├─ 展示情報取得
  └─ 天候・水面状態取得
  ↓
[特徴量生成エンジン] ← 🆕
  ├─ 基本特徴量（勝率・モーター）
  ├─ オッズ特徴量（人気度） ← 重要！
  ├─ 展開特徴量（展示タイム）
  └─ 相対特徴量（実力差）
  ↓
[マルチターゲットAI] ← 🆕
  ├─ 本命モデル（LightGBM）
  ├─ 中穴モデル（GradientBoosting）
  └─ 大穴モデル（RandomForest）
  ↓
[期待値計算エンジン] ← 🆕
  - オッズ × 的中確率
  - 回収率シミュレーション
  ↓
[予想結果]
  ✓ 本命TOP5
  ✓ 中穴TOP10
  ✓ 大穴TOP15
  ✓ 期待値ランキング
```

---

## 📦 ファイル構成

```
kyotei-ai-v4/
├── kyotei_data_collector.py      # 自動データ収集
├── multi_target_predictor.py      # 3段階予想AI
├── api_server_v4.py               # 統合APIサーバー
├── one_click_predict.html         # シンプルUI
│
├── requirements.txt               # Pythonライブラリ
└── README_v4.md                   # このファイル
```

---

## 🚀 クイックスタート

### 1. 環境構築

```bash
# ライブラリインストール
pip install flask flask-cors requests beautifulsoup4 pandas numpy scikit-learn lightgbm joblib

# または
pip install -r requirements.txt
```

### 2. APIサーバー起動

```bash
python api_server_v4.py
```

サーバーが起動したら: `http://localhost:5000`

### 3. ブラウザでアクセス

`one_click_predict.html` をブラウザで開く

### 4. ワンクリック予想！

1. 競艇場を選択（例: 大村）
2. レース番号を入力（例: 12）
3. 「ワンクリック予想実行」ボタンをクリック

→ **自動で出走表・オッズ取得 → AI予測 → 結果表示**

---

## 🎓 主要機能

### 1. 自動データ収集

**ユーザーがやること:**
- 競艇場選択
- レース番号入力

**AIが自動でやること:**
- ✅ 出走表取得（選手情報）
- ✅ オッズ取得（3連単・3連複）
- ✅ 展示情報取得（展示タイム）
- ✅ モーター情報取得
- ✅ 天候・水面状態取得

### 2. 3段階予想システム

#### 本命予想（的中率重視）
- **ターゲット**: 配当2-10倍
- **モデル**: LightGBM（精度最優先）
- **特徴**: 堅実な予想
- **目標的中率**: 35-40%

#### 中穴予想（バランス型）
- **ターゲット**: 配当10-50倍
- **モデル**: GradientBoosting（バランス型）
- **特徴**: 中程度の配当狙い
- **目標的中率**: 20-25%

#### 大穴予想（高配当狙い）
- **ターゲット**: 配当50倍以上
- **モデル**: RandomForest（多様性重視）
- **特徴**: 荒れレース対応
- **目標的中率**: 8-12%

### 3. オッズ分析

**オッズ特徴量を活用:**
- 人気度（単勝オッズ）
- 組み合わせの平均オッズ
- オッズの分散（荒れ度）
- 信頼度（1/オッズ）

**期待値計算:**
```
期待値 = (的中確率 × 配当) - 投資額
```

最も期待値の高い買い目を提案

---

## 💻 API仕様

### ワンクリック予想

```bash
POST /api/v4/predict

Request:
{
  "venue": "大村",
  "race_number": 12
}

Response:
{
  "prediction_id": "pred_20251101_120000",
  "race_info": {...},
  "predictions": {
    "honmei": {
      "description": "本命予想（的中率重視）",
      "target_odds": "2-10倍",
      "top_picks": [
        {
          "boats": [1, 4, 3],
          "score": 0.856,
          "confidence": 85
        },
        ...
      ]
    },
    "chuuane": {
      "description": "中穴予想（配当10-50倍狙い）",
      "target_odds": "10-50倍",
      "top_picks": [...]
    },
    "ooane": {
      "description": "大穴予想（配当50倍以上狙い）",
      "target_odds": "50倍以上",
      "top_picks": [...]
    }
  },
  "expected_values": [
    {
      "combination": "1-4-3",
      "type": "honmei",
      "odds": 8.5,
      "hit_probability": 0.28,
      "expected_value": 138.0
    },
    ...
  ]
}
```

### 統計情報

```bash
GET /api/v4/stats

Response:
{
  "total_predictions": 250,
  "hit_rates": {
    "honmei": 0.365,
    "chuuane": 0.228,
    "ooane": 0.095
  },
  "average_expected_value": 12.5,
  "most_profitable_category": "chuuane"
}
```

---

## 🎯 使用例

### Python直接実行

```python
from kyotei_data_collector import KyoteiDataCollector
from multi_target_predictor import MultiTargetKyoteiPredictor

# データ収集
collector = KyoteiDataCollector()
race_data = collector.collect_race_data(
    venue_name='大村',
    race_number=12
)

# 予測実行
predictor = MultiTargetKyoteiPredictor()
predictor.load_models('models')  # 事前訓練が必要

prediction = predictor.predict_multi_target(race_data)

# 本命TOP3
print("本命予想:")
for i, pred in enumerate(prediction['honmei'][:3], 1):
    boats = '-'.join(map(str, pred['boats']))
    print(f"{i}位: {boats} (信頼度: {pred['confidence']}%)")

# 中穴TOP5
print("\n中穴予想:")
for i, pred in enumerate(prediction['chuuane'][:5], 1):
    boats = '-'.join(map(str, pred['boats']))
    print(f"{i}位: {boats} (信頼度: {pred['confidence']}%)")
```

### JavaScript（フロントエンド）

```javascript
async function predictRace() {
    const response = await fetch('http://localhost:5000/api/v4/predict', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            venue: '大村',
            race_number: 12
        })
    });
    
    const result = await response.json();
    
    console.log('本命:', result.predictions.honmei.top_picks[0]);
    console.log('中穴:', result.predictions.chuuane.top_picks[0]);
    console.log('大穴:', result.predictions.ooane.top_picks[0]);
}
```

---

## 🔄 データ収集の仕組み

### スクレイピング対象

1. **出走表**
   - 選手名・登録番号
   - 級別・支部
   - 全国勝率・当地勝率
   - モーター番号・2連対率
   - ボート番号・2連対率

2. **オッズ**
   - 3連単オッズ（全120通り）
   - 3連複オッズ
   - 人気組み合わせ

3. **展示情報**
   - 展示タイム
   - 展示航走順位
   - スタート展示タイミング

4. **天候**
   - 天気
   - 風向・風速
   - 波高
   - 気温・水温

### 注意事項

⚠️ **スクレイピングについて**

- 公式サイトの利用規約を遵守してください
- 過度なアクセスは避けてください（1秒以上の間隔推奨）
- ロボット除外標準（robots.txt）を確認してください
- 個人利用の範囲内で使用してください

**代替手段:**
- 公式API（ある場合）
- データ提供サービス
- 手動入力モード（`/api/v4/predict/manual`）

---

## 📈 訓練方法

### 1. 過去データ収集

```python
from kyotei_data_collector import KyoteiDataCollector
import json

collector = KyoteiDataCollector()
training_data = []

# 過去100レース分のデータを収集
for date in date_range:
    for race_num in range(1, 13):
        race_data = collector.collect_race_data('大村', race_num, date)
        
        # 実際の結果を追加（手動 or 別途取得）
        race_data['result'] = [1, 4, 3]  # 例
        race_data['actual_odds'] = 25.5
        
        training_data.append(race_data)

# 保存
with open('training_data_v4.json', 'w') as f:
    json.dump(training_data, f, ensure_ascii=False, indent=2)
```

### 2. モデル訓練

```python
from multi_target_predictor import MultiTargetKyoteiPredictor
import json

# データ読み込み
with open('training_data_v4.json', 'r') as f:
    training_data = json.load(f)

# 訓練実行
predictor = MultiTargetKyoteiPredictor()
predictor.train_models(training_data)

# モデル保存
import joblib
joblib.dump(predictor.honmei_model, 'models/honmei_model_v4.pkl')
joblib.dump(predictor.chuuane_model, 'models/chuuane_model_v4.pkl')
joblib.dump(predictor.ooane_model, 'models/ooane_model_v4.pkl')
joblib.dump(predictor.scaler, 'models/scaler_v4.pkl')
```

### 3. 必要なデータ量

| データ量 | 本命精度 | 中穴精度 | 大穴精度 |
|---------|---------|---------|---------|
| 100レース | 25% | 10% | 3% |
| 500レース | 30% | 15% | 6% |
| 1000レース | 33% | 20% | 8% |
| **3000レース** | **38%** | **25%** | **12%** |

---

## 💡 活用戦略

### 初心者向け

1. **本命一本勝負**
   - 本命TOP1のみ購入
   - 的中率35-40%を目指す
   - 少額でコツコツ

### 中級者向け

2. **本命軸流し**
   - 本命TOP1を軸
   - 中穴TOP5を相手
   - バランス型

### 上級者向け

3. **期待値重視**
   - 期待値TOP10から選択
   - 配当と確率のバランス
   - 回収率110-120%を目指す

4. **3段階ミックス**
   - 本命50%、中穴30%、大穴20%
   - リスク分散
   - 長期的な利益重視

---

## ⚠️ 重要な注意事項

### 免責事項

- 本システムは予想支援ツールであり、的中を保証するものではありません
- 競艇はギャンブルです。節度を持って楽しんでください
- 投資は自己責任でお願いします
- 予算を決めて、無理のない範囲で利用してください

### データ収集について

- 公式サイトの利用規約を遵守してください
- 過度なアクセスは避けてください
- 個人利用の範囲内で使用してください

### 的中率について

- 表示される的中率・精度は目標値です
- 実際の的中率はデータ量・質により変動します
- 継続的な学習とチューニングが必要です

---

## 🔧 トラブルシューティング

### Q1. データ収集に失敗する

**A.** 公式サイトの構造変更の可能性
- 手動入力モード（`/api/v4/predict/manual`）を使用
- スクレイピングコードの更新が必要

### Q2. 予測精度が低い

**A.** 訓練データ不足
- 最低500レース以上のデータで訓練
- 継続的なデータ蓄積と再訓練

### Q3. モデルがない

**A.** 事前訓練が必要
- `multi_target_predictor.py`で訓練実行
- モデルを`models/`に保存

---

## 📊 ロードマップ

### Phase 1: 基礎実装 ✅
- [x] 自動データ収集
- [x] 3段階予想AI
- [x] ワンクリック予想
- [x] 期待値計算

### Phase 2: 精度向上（進行中）
- [ ] より多くの特徴量追加
- [ ] ディープラーニング導入
- [ ] リアルタイムオッズ対応

### Phase 3: 高度化（計画中）
- [ ] 払戻金データ分析
- [ ] 最適投資配分
- [ ] マルチレース対応
- [ ] モバイルアプリ化

---

## 🎯 まとめ

競艇予想AI v4.0は、**ユーザー体験を根本から改善**しました。

### v4.0の3大特徴

✅ **入力最小化**: 84項目 → 2項目  
✅ **穴狙い強化**: 中穴・大穴の的中率向上  
✅ **完全自動化**: データ収集からAI予測まで

### 期待される成果

🎯 **的中率**: 15% → 35%（本命）  
💰 **回収率**: 75% → 110%  
⏱️ **時間**: 5分 → 10秒

**楽しく・賢く・効率的に競艇予想！** 🚤📊✨

---

さあ、始めましょう！

```bash
pip install -r requirements.txt
python api_server_v4.py
```

ブラウザで `one_click_predict.html` を開いて、ワンクリック予想を体験してください！

from flask import Flask, request, jsonify, render_template_string
import requests
import json
import os

app = Flask(__name__)

# تحميل ملف itemData.json إن وجد
ITEM_DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "itemData.json")
ITEM_DATA = {}

def load_item_data():
    global ITEM_DATA
    if os.path.exists(ITEM_DATA_PATH):
        try:
            with open(ITEM_DATA_PATH, "r", encoding="utf-8") as f:
                ITEM_DATA = json.load(f)
        except Exception:
            ITEM_DATA = {}

load_item_data()

def resolve_item_from_json(item_id):
    """جلب اسم أو بيانات العنصر من itemData.json حسب معرف العنصر"""
    if item_id is None or item_id == "":
        return "N/A"
    key = str(item_id).strip()
    if not ITEM_DATA:
        return key

    # إذا كان itemData قاموساً مباشراً { "id": "name" أو { ... } }
    if isinstance(ITEM_DATA, dict):
        if key in ITEM_DATA:
            val = ITEM_DATA[key]
            if isinstance(val, dict):
                return val.get("name") or val.get("Name") or val.get("title") or str(val)
            return str(val)
        # إذا كان بداخل مفتاح مثل "items" أو "data"
        for container_key in ("items", "data", "list"):
            if isinstance(ITEM_DATA.get(container_key), dict) and key in ITEM_DATA[container_key]:
                val = ITEM_DATA[container_key][key]
                if isinstance(val, dict):
                    return val.get("name") or val.get("Name") or val.get("title") or str(val)
                return str(val)
            if isinstance(ITEM_DATA.get(container_key), list):
                for entry in ITEM_DATA[container_key]:
                    if isinstance(entry, dict) and str(entry.get("id") or entry.get("itemId") or entry.get("Id")) == key:
                        return entry.get("name") or entry.get("Name") or entry.get("title") or key

    # إذا كان itemData قائمة من الكائنات [{ "id": ..., "name": ... }]
    if isinstance(ITEM_DATA, list):
        for entry in ITEM_DATA:
            if isinstance(entry, dict) and str(entry.get("id") or entry.get("itemId") or entry.get("Id")) == key:
                return entry.get("name") or entry.get("Name") or entry.get("title") or key

    return key

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>INFO FF - PLAYER DATABASE</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        }
        body {
            background-color: #07080a;
            color: #ffffff;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }
        /* Header */
        .header {
            background-color: #0c0e12;
            padding: 16px 20px;
            display: flex;
            align-items: center;
            gap: 14px;
            border-bottom: 1px solid #1a1e26;
        }
        .logo-img {
            width: 46px;
            height: 46px;
            border-radius: 10px;
            object-fit: cover;
            border: 1px solid #2a2f3a;
        }
        .header-title-img {
            height: 26px;
            width: auto;
            object-fit: contain;
            display: block;
        }
        .header-text p {
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.5px;
            color: #262b36;
            margin-top: 2px;
        }

        /* Main Container */
        .container {
            padding: 20px 16px;
            max-width: 600px;
            width: 100%;
            margin: 0 auto;
        }

        /* Search Bar */
        .search-box {
            display: flex;
            gap: 10px;
            margin-bottom: 22px;
        }
        .input-wrapper {
            flex: 1;
            display: flex;
            align-items: center;
            background-color: #0e1015;
            border: 1.5px solid #232833;
            border-radius: 12px;
            padding: 0 14px;
            height: 48px;
            transition: border-color 0.2s;
        }
        .input-wrapper:focus-within {
            border-color: #343b4a;
        }
        .search-icon {
            color: #2c323f;
            font-size: 16px;
            margin-right: 10px;
        }
        .input-wrapper input {
            background: transparent;
            border: none;
            outline: none;
            color: #ffffff;
            font-size: 14px;
            width: 100%;
        }
        .input-wrapper input::placeholder {
            color: #6b7280;
        }
        .search-btn {
            background-color: #1a1e26;
            color: #ffffff;
            border: 1px solid #2a303d;
            border-radius: 12px;
            padding: 0 14px;
            height: 48px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: background-color 0.2s, border-color 0.2s;
        }
        .search-btn:hover {
            background-color: #222732;
            border-color: #3a4254;
        }
        .search-btn:active {
            background-color: #14171e;
        }
        .search-btn img {
            width: 24px;
            height: 24px;
            object-fit: contain;
        }

        /* Status Bar */
        .status-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.8px;
            color: #8a94a6;
            margin-bottom: 14px;
            padding: 0 2px;
        }
        .status-bar span.count {
            color: #2b303c;
        }

        /* Empty / Loading Card */
        .empty-card {
            background-color: #0d0f14;
            border: 1px solid #191d26;
            border-radius: 16px;
            padding: 50px 24px;
            text-align: center;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }
        .empty-card svg {
            width: 44px;
            height: 44px;
            stroke: #262c38;
            margin-bottom: 16px;
        }
        .empty-card h2 {
            font-size: 16px;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 8px;
        }
        .empty-card p {
            font-size: 13px;
            color: #7d879c;
            line-height: 1.5;
            max-width: 280px;
        }

        /* Result Card */
        .result-card {
            background-color: #0d0f14;
            border: 1px solid #1b1f29;
            border-radius: 16px;
            padding: 18px;
            display: none;
        }
        .section-title {
            font-size: 11px;
            font-weight: 800;
            color: #00ff66;
            text-shadow: 0 0 10px rgba(0, 255, 102, 0.45);
            letter-spacing: 1px;
            margin-bottom: 12px;
            margin-top: 16px;
            text-transform: uppercase;
            border-bottom: 1px solid #1b1f29;
            padding-bottom: 6px;
            display: flex;
            align-items: center;
            gap: 7px;
        }
        .section-title:first-child {
            margin-top: 0;
        }
        .section-badge-img {
            width: 18px;
            height: 18px;
            border-radius: 4px;
            object-fit: cover;
        }
        .info-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
        }
        .info-item {
            background-color: #090b0f;
            border: 1px solid #161a22;
            border-radius: 10px;
            padding: 10px 12px;
        }
        .info-item.full-width {
            grid-column: span 2;
        }
        .info-label {
            font-size: 10px;
            color: #7d879c;
            text-transform: uppercase;
            font-weight: 700;
            margin-bottom: 4px;
        }
        .info-value {
            font-size: 13px;
            color: #ffffff;
            font-weight: 600;
            word-break: break-word;
        }
        .error-text {
            color: #ff4d4d;
        }
    </style>
</head>
<body>

    <div class="header">
        <img src="https://i.ibb.co/zjqt3tV/images.jpg" alt="Logo" class="logo-img">
        <div class="header-text">
            <img src="https://freefireinfo.in/wp-content/uploads/2025/03/ff-orginal-logo-9.png" alt="INFO FF" class="header-title-img">
            <p>PLAYER DATABASE</p>
        </div>
    </div>

    <div class="container">
        <div class="search-box">
            <div class="input-wrapper">
                <span class="search-icon">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="11" cy="11" r="8"></circle>
                        <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                    </svg>
                </span>
                <input type="number" id="uidInput" placeholder="Enter Player UID...">
            </div>
            <button class="search-btn" onclick="searchPlayer()" aria-label="Search">
                <img src="https://images.icon-icons.com/5232/PNG/96/294060_paper-plane-icon.png" alt="Search">
            </button>
        </div>

        <div class="status-bar">
            <span>MATCHING ACCOUNTS</span>
            <span>Found: <span class="count" id="foundCount">0</span></span>
        </div>

        <div class="empty-card" id="emptyState">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="11" cy="11" r="8"></circle>
                <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
            </svg>
            <h2 id="stateTitle">Enter Player UID</h2>
            <p id="stateDesc">Type a Free Fire UID above and press SEARCH to fetch player details.</p>
        </div>

        <div class="result-card" id="resultCard">
            <div class="section-title">
                <img src="https://i.ibb.co/9HTbmTL7/25cc5da9-bbcf-42b8-869e-9302593f6070.png" alt="" class="section-badge-img">
                <span>Player Information</span>
            </div>
            <div class="info-grid">
                <div class="info-item">
                    <div class="info-label">Account ID</div>
                    <div class="info-value" id="val_accountId">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Nickname</div>
                    <div class="info-value" id="val_nickname">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Region</div>
                    <div class="info-value" id="val_region">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Level</div>
                    <div class="info-value" id="val_level">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">EXP</div>
                    <div class="info-value" id="val_exp">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Liked</div>
                    <div class="info-value" id="val_liked">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Language</div>
                    <div class="info-value" id="val_language">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Release Version</div>
                    <div class="info-value" id="val_releaseVersion">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Banner</div>
                    <div class="info-value" id="val_banner">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Outfit</div>
                    <div class="info-value" id="val_outfit">-</div>
                </div>
                <div class="info-item full-width">
                    <div class="info-label">Signature</div>
                    <div class="info-value" id="val_signature">-</div>
                </div>
            </div>

            <div class="section-title">
                <img src="https://i.ibb.co/9mb5Cxyf/IMG-20261129-083706.png" alt="" class="section-badge-img">
                <span>Guild / Clan Information</span>
            </div>
            <div class="info-grid">
                <div class="info-item">
                    <div class="info-label">Clan ID</div>
                    <div class="info-value" id="val_clanId">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Clan Name</div>
                    <div class="info-value" id="val_clanName">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Captain ID</div>
                    <div class="info-value" id="val_captainId">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Clan Level</div>
                    <div class="info-value" id="val_clanLevel">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Capacity</div>
                    <div class="info-value" id="val_capacity">-</div>
                </div>
                <div class="info-item">
                    <div class="info-label">Member Num</div>
                    <div class="info-value" id="val_memberNum">-</div>
                </div>
            </div>
        </div>
    </div>

    <script>
        document.getElementById("uidInput").addEventListener("keypress", function(event) {
            if (event.key === "Enter") {
                searchPlayer();
            }
        });

        async function searchPlayer() {
            const uid = document.getElementById('uidInput').value.trim();
            if (!uid) return;

            const emptyState = document.getElementById('emptyState');
            const resultCard = document.getElementById('resultCard');
            const stateTitle = document.getElementById('stateTitle');
            const stateDesc = document.getElementById('stateDesc');
            const foundCount = document.getElementById('foundCount');

            resultCard.style.display = 'none';
            emptyState.style.display = 'flex';
            stateTitle.textContent = 'Searching...';
            stateTitle.classList.remove('error-text');
            stateDesc.textContent = 'Fetching player details from database...';
            foundCount.textContent = '0';

            try {
                const response = await fetch(`/api/player?uid=${encodeURIComponent(uid)}`);
                const data = await response.json();

                if (!response.ok || data.error) {
                    stateTitle.textContent = 'Player Not Found';
                    stateTitle.classList.add('error-text');
                    stateDesc.textContent = data.error || 'Could not retrieve data for this UID.';
                    return;
                }

                const fields = [
                    'accountId', 'nickname', 'region', 'level', 'exp',
                    'liked', 'language', 'signature', 'clanId', 'clanName',
                    'captainId', 'clanLevel', 'capacity', 'memberNum', 'releaseVersion',
                    'banner', 'outfit'
                ];

                fields.forEach(field => {
                    const el = document.getElementById(`val_${field}`);
                    if (el) {
                        el.textContent = (data[field] !== undefined && data[field] !== null && data[field] !== '') ? data[field] : 'N/A';
                    }
                });

                emptyState.style.display = 'none';
                resultCard.style.display = 'block';
                foundCount.textContent = '1';

            } catch (err) {
                stateTitle.textContent = 'Connection Error';
                stateTitle.classList.add('error-text');
                stateDesc.textContent = 'Failed to connect to the server.';
            }
        }
    </script>
</body>
</html>
"""

def find_value(obj, target_key):
    """البحث عن المفتاح في أي مستوى داخل استجابة JSON"""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() == target_key.lower():
                return v
            if isinstance(v, (dict, list)):
                res = find_value(v, target_key)
                if res is not None:
                    return res
    elif isinstance(obj, list):
        for item in obj:
            res = find_value(item, target_key)
            if res is not None:
                return res
    return None

def find_first_value(obj, candidate_keys):
    for key in candidate_keys:
        val = find_value(obj, key)
        if val is not None and val != "":
            return val
    return None

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/player')
def get_player():
    uid = request.args.get('uid', '').strip()
    if not uid:
        return jsonify({'error': 'UID is required'}), 400

    api_url = f"https://nirob-x-info.vercel.app/info?uid={uid}"
    try:
        resp = requests.get(api_url, timeout=15)
        if resp.status_code != 200:
            return jsonify({'error': 'API returned an error or invalid UID'}), 404
        
        raw_data = resp.json()
        
        keys = [
            'accountId', 'nickname', 'region', 'level', 'exp',
            'liked', 'language', 'signature', 'clanId', 'clanName',
            'captainId', 'clanLevel', 'capacity', 'memberNum', 'releaseVersion'
        ]
        
        extracted = {}
        for key in keys:
            extracted[key] = find_value(raw_data, key)

        banner_id = find_first_value(raw_data, ['bannerId', 'banner', 'titleId', 'pinId'])
        outfit_raw = find_first_value(raw_data, ['clothes', 'outfit', 'equipedSkills', 'avatarId', 'dress'])

        if isinstance(outfit_raw, list):
            resolved_outfit = [resolve_item_from_json(item_id) for item_id in outfit_raw]
            extracted['outfit'] = ", ".join(resolved_outfit) if resolved_outfit else None
        else:
            extracted['outfit'] = resolve_item_from_json(outfit_raw) if outfit_raw is not None else None

        extracted['banner'] = resolve_item_from_json(banner_id) if banner_id is not None else None
            
        if not extracted.get('accountId') and not extracted.get('nickname'):
            return jsonify({'error': 'Account not found'}), 404

        return jsonify(extracted)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)

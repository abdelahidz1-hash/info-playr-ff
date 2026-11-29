From flask import Flask, request, jsonify, render_template_string
import requests

app = Flask(__name__)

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
        .header-text {
            display: flex;
            flex-direction: column;
        }
        .header-brand-img {
            height: 26px;
            width: auto;
            max-width: 170px;
            object-fit: contain;
            align-self: flex-start;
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
            display: none;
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
        .loading-img {
            width: 44px;
            height: 44px;
            object-fit: contain;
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
            display: flex;
            align-items: center;
            gap: 8px;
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
        }
        .section-title:first-child {
            margin-top: 0;
        }
        .section-icon {
            width: 18px;
            height: 18px;
            border-radius: 4px;
            object-fit: cover;
            flex-shrink: 0;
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
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 6px;
            font-size: 10px;
            color: #7d879c;
            text-transform: uppercase;
            font-weight: 700;
            margin-bottom: 4px;
        }
        .copy-btn {
            background: transparent;
            border: none;
            padding: 0;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            opacity: 0.8;
            transition: opacity 0.2s, transform 0.15s;
        }
        .copy-btn:hover {
            opacity: 1;
            transform: scale(1.08);
        }
        .copy-btn:active {
            transform: scale(0.95);
        }
        .copy-btn img {
            width: 14px;
            height: 14px;
            object-fit: contain;
        }
        .copied-badge {
            font-size: 9px;
            color: #00ff66;
            font-weight: 700;
            margin-left: 4px;
        }
        .info-value {
            font-size: 13px;
            color: #ffffff;
            font-weight: 600;
            word-break: break-word;
            display: flex;
            align-items: center;
            gap: 5px;
        }
        .nickname-badge {
            width: 16px;
            height: 16px;
            object-fit: contain;
            flex-shrink: 0;
        }
        .error-text {
            color: #ff4d4d;
        }

        /* Equipped Skills & Weapon Skins Section */
        .sub-label {
            font-size: 10px;
            font-weight: 700;
            color: #8a94a6;
            text-transform: uppercase;
            letter-spacing: 0.8px;
            margin-top: 10px;
            margin-bottom: 8px;
        }
        .items-list-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(76px, 1fr));
            gap: 10px;
            margin-bottom: 8px;
        }
        .id-icon-card {
            background-color: #090b0f;
            border: 1px solid #161a22;
            border-radius: 10px;
            padding: 10px 8px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
        }
        .id-icon-card img {
            width: 48px;
            height: 48px;
            object-fit: contain;
            border-radius: 6px;
        }
        .empty-ids-note {
            background-color: #090b0f;
            border: 1px solid #161a22;
            border-radius: 10px;
            padding: 10px 12px;
            font-size: 12px;
            color: #7d879c;
            margin-bottom: 8px;
        }

        /* Banner and Avatar Section */
        .media-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-bottom: 8px;
        }
        .media-card {
            background-color: #090b0f;
            border: 1px solid #161a22;
            border-radius: 10px;
            padding: 12px 10px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 8px;
            text-align: center;
        }
        .media-card img {
            max-width: 100%;
            height: 64px;
            object-fit: contain;
            border-radius: 8px;
        }
    </style>
</head>
<body>

    <div class="header">
        <div class="header-text">
            <img src="https://freefireinfo.in/wp-content/uploads/2025/03/ff-orginal-logo-9.png" alt="INFO FF" class="header-brand-img">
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
                <input type="text" inputmode="numeric" id="uidInput" placeholder="ID PLAYER FF">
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
            <h2 id="stateTitle"></h2>
            <p id="stateDesc"></p>
        </div>

        <div class="result-card" id="resultCard">
            <div class="section-title">
                <img src="https://i.ibb.co/9HTbmTL7/25cc5da9-bbcf-42b8-869e-9302593f6070.png" alt="Player Icon" class="section-icon">
                <span>Player Information</span>
            </div>
            <div class="info-grid">
                <div class="info-item">
                    <div class="info-label">
                        <span>Account ID</span>
                        <span style="display:flex;align-items:center;">
                            <span class="copied-badge" id="copiedBadge"></span>
                            <button type="button" class="copy-btn" onclick="copyAccountId()" title="Copy Account ID" aria-label="Copy Account ID">
                                <img src="https://images.icon-icons.com/1875/PNG/96/copy_120015.png" alt="Copy">
                            </button>
                        </span>
                    </div>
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
                <div class="info-item full-width">
                    <div class="info-label">Signature</div>
                    <div class="info-value" id="val_signature">-</div>
                </div>
            </div>

            <div class="section-title">
                <img src="https://i.ibb.co/9mb5Cxyf/IMG-20261129-083706.png" alt="Guild Icon" class="section-icon">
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

            <div class="section-title">
                <span>Banner and Avatar</span>
            </div>
            <div class="media-grid">
                <div class="media-card">
                    <div class="info-label"><span>Banner</span></div>
                    <div id="media_bannerId"></div>
                </div>
                <div class="media-card">
                    <div class="info-label"><span>Avatar</span></div>
                    <div id="media_headPic"></div>
                </div>
            </div>

            <div class="section-title">
                <span>Equipped Skills & Weapon Skins</span>
            </div>
            <div class="sub-label">equipedSkills</div>
            <div id="list_equipedSkills" class="items-list-grid"></div>

            <div class="sub-label">weaponSkinShows</div>
            <div id="list_weaponSkinShows" class="items-list-grid"></div>
        </div>
    </div>

    <script>
        const defaultEmptyCardHtml = document.getElementById('emptyState').innerHTML;

        const fancyDigitsMap = {
            '0': '⓿', '1': '❶', '2': '❷', '3': '❸', '4': '❹',
            '5': '❺', '6': '❻', '7': '❼', '8': '❽', '9': '❾'
        };
        const normalDigitsMap = {
            '⓿': '0', '❶': '1', '❷': '2', '❸': '3', '❹': '4',
            '❺': '5', '❻': '6', '❼': '7', '❽': '8', '❾': '9'
        };

        function toFancyDigits(str) {
            return str.replace(/[0-9]/g, ch => fancyDigitsMap[ch] || ch);
        }

        function toNormalDigits(str) {
            return str.replace(/[⓿❶❷❸❹❺❻❼❽❾]/g, ch => normalDigitsMap[ch] || ch).replace(/[^0-9]/g, '');
        }

        const uidInputEl = document.getElementById("uidInput");

        uidInputEl.addEventListener("input", function() {
            const normalVal = toNormalDigits(this.value);
            this.value = toFancyDigits(normalVal);
        });

        uidInputEl.addEventListener("keypress", function(event) {
            if (event.key === "Enter") {
                searchPlayer();
            }
        });

        function copyAccountId() {
            const valEl = document.getElementById('val_accountId');
            const badge = document.getElementById('copiedBadge');
            if (!valEl) return;

            const textToCopy = valEl.textContent.trim();
            if (!textToCopy || textToCopy === '-' || textToCopy === 'N/A') return;

            const showCopied = () => {
                if (badge) {
                    badge.textContent = 'Copied';
                    setTimeout(() => {
                        badge.textContent = '';
                    }, 1500);
                }
            };

            if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(textToCopy).then(showCopied).catch(() => {
                    fallbackCopy(textToCopy, showCopied);
                });
            } else {
                fallbackCopy(textToCopy, showCopied);
            }
        }

        function fallbackCopy(text, callback) {
            const textarea = document.createElement('textarea');
            textarea.value = text;
            textarea.style.position = 'fixed';
            textarea.style.opacity = '0';
            document.body.appendChild(textarea);
            textarea.select();
            try {
                document.execCommand('copy');
                if (callback) callback();
            } catch (e) {}
            document.body.removeChild(textarea);
        }

        function restoreEmptyCard() {
            const emptyState = document.getElementById('emptyState');
            emptyState.innerHTML = defaultEmptyCardHtml;
        }

        function extractIdList(rawValue) {
            if (!rawValue) return [];
            if (Array.isArray(rawValue)) {
                return rawValue
                    .map(item => {
                        if (typeof item === 'object' && item !== null) {
                            return item.id ?? item.skillId ?? item.skinId ?? Object.values(item)[0];
                        }
                        return item;
                    })
                    .filter(v => v !== undefined && v !== null && String(v).trim() !== '');
            }
            if (typeof rawValue === 'object') {
                return Object.values(rawValue)
                    .filter(v => v !== undefined && v !== null && String(v).trim() !== '');
            }
            if (typeof rawValue === 'string') {
                return rawValue.split(',').map(s => s.trim()).filter(Boolean);
            }
            return [rawValue];
        }

        function renderIdIcons(containerId, rawValue) {
            const container = document.getElementById(containerId);
            if (!container) return;

            const ids = extractIdList(rawValue);
            if (ids.length === 0) {
                container.style.display = 'block';
                container.innerHTML = `<div class="empty-ids-note">N/A</div>`;
                return;
            }

            container.style.display = 'grid';
            container.innerHTML = ids.map(id => {
                const cleanId = String(id).trim();
                const imgUrl = `https://cdn.jsdelivr.net/gh/ShahGCreator/icon@main/PNG/${encodeURIComponent(cleanId)}.png`;
                return `
                    <div class="id-icon-card">
                        <img src="${imgUrl}" alt="${cleanId}" onerror="this.style.display='none'">
                    </div>
                `;
            }).join('');
        }

        function renderSingleMediaIcon(containerId, rawValue) {
            const container = document.getElementById(containerId);
            if (!container) return;

            if (rawValue === undefined || rawValue === null || String(rawValue).trim() === '') {
                container.innerHTML = `<span class="info-value" style="color:#7d879c;">N/A</span>`;
                return;
            }

            const cleanId = String(rawValue).trim();
            const imgUrl = `https://cdn.jsdelivr.net/gh/ShahGCreator/icon@main/PNG/${encodeURIComponent(cleanId)}.png`;
            container.innerHTML = `<img src="${imgUrl}" alt="${cleanId}" onerror="this.style.display='none'">`;
        }

        async function searchPlayer() {
            const uid = toNormalDigits(document.getElementById('uidInput').value.trim());
            if (!uid) return;

            const emptyState = document.getElementById('emptyState');
            const resultCard = document.getElementById('resultCard');
            const foundCount = document.getElementById('foundCount');

            resultCard.style.display = 'none';
            emptyState.style.display = 'flex';
            emptyState.innerHTML = `
                <img src="https://images.icon-icons.com/390/PNG/96/clockwise-rotation_38553.png" alt="Loading" class="loading-img">
                <h2 id="stateTitle"></h2>
                <p id="stateDesc">Fetching player details from database...</p>
            `;
            foundCount.textContent = '0';

            try {
                const response = await fetch(`/api/player?uid=${encodeURIComponent(uid)}`);
                const data = await response.json();

                if (!response.ok || data.error) {
                    restoreEmptyCard();
                    const stateTitle = document.getElementById('stateTitle');
                    const stateDesc = document.getElementById('stateDesc');
                    stateTitle.textContent = 'Player Not Found';
                    stateTitle.classList.add('error-text');
                    stateDesc.textContent = data.error || 'Could not retrieve data for this UID.';
                    return;
                }

                const fields = [
                    'accountId', 'nickname', 'region', 'level', 'exp',
                    'liked', 'language', 'signature', 'clanId', 'clanName',
                    'captainId', 'clanLevel', 'capacity', 'memberNum', 'releaseVersion'
                ];

                fields.forEach(field => {
                    const el = document.getElementById(`val_${field}`);
                    if (el) {
                        const valText = (data[field] !== undefined && data[field] !== null && data[field] !== '') ? data[field] : 'N/A';
                        if (field === 'nickname' && valText !== 'N/A') {
                            el.innerHTML = `<img src="https://cdn.jsdelivr.net/gh/0xme/ff-resources@main/pngs/300x300/UI_Icon_Evopass.png" alt="Evo Pass" class="nickname-badge"><span>${valText}</span>`;
                        } else {
                            el.textContent = valText;
                        }
                    }
                });

                renderSingleMediaIcon('media_bannerId', data.bannerId);
                renderSingleMediaIcon('media_headPic', data.headPic);

                renderIdIcons('list_equipedSkills', data.equipedSkills);
                renderIdIcons('list_weaponSkinShows', data.weaponSkinShows);

                emptyState.style.display = 'none';
                resultCard.style.display = 'block';
                foundCount.textContent = '1';

            } catch (err) {
                restoreEmptyCard();
                const stateTitle = document.getElementById('stateTitle');
                const stateDesc = document.getElementById('stateDesc');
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
            'captainId', 'clanLevel', 'capacity', 'memberNum', 'releaseVersion',
            'bannerId', 'headPic',
            'equipedSkills', 'weaponSkinShows'
        ]
        
        extracted = {}
        for key in keys:
            extracted[key] = find_value(raw_data, key)
            
        if not extracted.get('accountId') and not extracted.get('nickname'):
            return jsonify({'error': 'Account not found'}), 404

        return jsonify(extracted)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)

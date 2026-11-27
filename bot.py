from flask import Flask, render_template_string, request, jsonify
import requests

app = Flask(__name__)

# مفتاح الـ API الخاص بك
API_KEY = "22zOp5DPqpJD-6mK0Nlusfp0Gw0WbYbVzs7Mecf7X7o"
API_URL = "https://api.gameskinbo.com/ff-info/get"
ITEM_DATA_URL = "https://raw.githubusercontent.com/abdelahidz1-hash/info-playr-ff/main/itemData.json"

ITEM_DATA_CACHE = None


def load_item_data():
    global ITEM_DATA_CACHE
    if ITEM_DATA_CACHE is not None:
        return ITEM_DATA_CACHE

    resp = requests.get(ITEM_DATA_URL, timeout=20)
    resp.raise_for_status()
    raw = resp.json()

    items_list = raw if isinstance(raw, list) else raw.get("items") or raw.get("data") or []
    by_id = {}
    for entry in items_list:
        if isinstance(entry, dict):
            item_id = entry.get("itemID") or entry.get("itemId") or entry.get("id")
            if item_id is not None:
                by_id[str(item_id).strip()] = entry

    ITEM_DATA_CACHE = by_id
    return ITEM_DATA_CACHE


def extract_outfit_ids(payload):
    found_ids = []
    seen = set()
    outfit_keys = {
        "outfit", "clothes", "cloth", "equippeditems", "equipped_items",
        "dress", "costume", "avatar", "skin", "items", "itemids", "item_ids"
    }

    def add_id(val):
        if isinstance(val, (str, int)):
            s = str(val).strip()
            if s and s not in seen:
                seen.add(s)
                found_ids.append(s)

    def walk(obj, parent_key=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                k_low = str(k).lower()
                if k_low in {"itemid", "item_id"}:
                    add_id(v)
                elif k_low in outfit_keys:
                    if isinstance(v, list):
                        for item in v:
                            if isinstance(item, dict):
                                add_id(item.get("itemID") or item.get("itemId") or item.get("id"))
                            else:
                                add_id(item)
                    elif isinstance(v, dict):
                        for sub_v in v.values():
                            add_id(sub_v)
                    else:
                        add_id(v)
                else:
                    walk(v, k_low)
        elif isinstance(obj, list):
            for item in obj:
                if parent_key in outfit_keys and isinstance(item, (str, int)):
                    add_id(item)
                else:
                    walk(item, parent_key)

    walk(payload)
    return found_ids


HTML_PAGE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>𝐈𝐍𝐅𝐎 𝐏𝐋𝐀𝐘𝐄𝐑 𝐅𝐅</title>
    <style>
        :root {
            --bg-main: #050505;
            --bg-card: #0c0c0f;
            --bg-input: #141418;
            --bg-btn: #0b0b0d;
            --border-dark: #23232a;
            --neon-green: #00ff88;
            --neon-glow: rgba(0, 255, 136, 0.28);
            --text-main: #f3f4f6;
            --text-muted: #71717a;
            --accent-val: #e4e4e7;
        }

        * {
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: radial-gradient(circle at top, #121218 0%, var(--bg-main) 70%);
            color: var(--text-main);
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 20px;
            margin: 0;
        }

        .container {
            width: 100%;
            max-width: 520px;
            background: var(--bg-card);
            padding: 28px 24px;
            border-radius: 18px;
            border: 1px solid var(--border-dark);
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.85), 0 0 25px rgba(0, 255, 136, 0.04);
        }

        h2 {
            text-align: center;
            color: var(--neon-green);
            text-shadow: 0 0 14px var(--neon-glow);
            margin: 0 0 22px 0;
            font-size: 22px;
            letter-spacing: 1px;
        }

        input, select, button {
            width: 100%;
            padding: 13px 15px;
            margin-top: 12px;
            border-radius: 10px;
            border: 1px solid var(--border-dark);
            background: var(--bg-input);
            color: var(--text-main);
            font-size: 15px;
            outline: none;
            transition: border-color 0.25s, box-shadow 0.25s, background 0.25s, transform 0.15s;
        }

        input::placeholder {
            color: var(--text-muted);
        }

        input:focus, select:focus {
            border-color: var(--neon-green);
            box-shadow: 0 0 12px var(--neon-glow);
        }

        button {
            background: var(--bg-btn);
            border: 1px solid #2b2b34;
            color: var(--neon-green);
            font-weight: bold;
            letter-spacing: 1px;
            cursor: pointer;
            margin-top: 18px;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.65);
        }

        button:hover:not(:disabled) {
            background: #121216;
            border-color: var(--neon-green);
            box-shadow: 0 0 16px var(--neon-glow);
        }

        button:active:not(:disabled) {
            transform: scale(0.99);
        }

        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }

        .progress-wrapper {
            display: none;
            margin-top: 18px;
            width: 100%;
            height: 8px;
            background: #141419;
            border-radius: 999px;
            overflow: hidden;
            border: 1px solid #23232c;
        }

        .progress-bar {
            width: 0%;
            height: 100%;
            background: linear-gradient(90deg, #00b862, var(--neon-green));
            box-shadow: 0 0 14px var(--neon-green);
            border-radius: 999px;
            transition: width 10s linear;
        }

        .result {
            margin-top: 22px;
            background: #08080a;
            padding: 16px 18px;
            border-radius: 14px;
            border: 1px solid #1d1d24;
            display: none;
        }

        .row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            padding: 9px 0;
            border-bottom: 1px solid #16161c;
            font-size: 14px;
        }

        .row:last-child {
            border-bottom: none;
        }

        .label {
            color: var(--neon-green);
            font-weight: 700;
            text-shadow: 0 0 10px var(--neon-glow);
            white-space: nowrap;
        }

        .value {
            font-weight: 600;
            color: var(--accent-val);
            text-align: left;
            word-break: break-word;
        }

        .outfit-section {
            margin-top: 16px;
            padding-top: 14px;
            border-top: 1px solid #1d1d24;
        }

        .outfit-title {
            color: var(--neon-green);
            font-weight: 700;
            font-size: 15px;
            text-shadow: 0 0 10px var(--neon-glow);
            margin-bottom: 10px;
        }

        .outfit-item {
            background: #0c0c10;
            border: 1px solid #1c1c24;
            border-radius: 10px;
            padding: 10px 12px;
            margin-bottom: 8px;
            font-size: 13px;
        }

        .outfit-meta {
            color: #a1a1aa;
            font-size: 12px;
            margin-top: 4px;
            direction: ltr;
            text-align: left;
        }

        .error {
            color: #ff4d6d;
            text-align: center;
            margin-top: 14px;
            font-size: 14px;
        }

        pre {
            overflow-x: auto;
            font-size: 12px;
            color: #a1a1aa;
            direction: ltr;
            text-align: left;
            background: #040406;
            padding: 12px;
            border-radius: 10px;
            border: 1px solid #1b1b22;
        }
    </style>
</head>
<body>
    <div class="container">
        <h2>𝐈𝐍𝐅𝐎 𝐏𝐋𝐀𝐘𝐄𝐑 𝐅𝐅</h2>
        <input type="number" id="uid" placeholder="𝐈𝐃 𝐏𝐋𝐀𝐘𝐄𝐑">
        <select id="region">
            <option value="ME">𝐌𝐄</option>
            <option value="BD">𝐁𝐃</option>
            <option value="IND">𝐈𝐍𝐃</option>
            <option value="ID">𝐈𝐃</option>
            <option value="BR">𝐁𝐑</option>
            <option value="US">𝐔𝐒</option>
            <option value="SG">𝐒𝐆</option>
            <option value="PK">𝐁𝐊</option>
        </select>
        <button id="submitBtn" onclick="fetchPlayer()">𝐆𝐄𝐓 𝐈𝐍𝐅𝐎𝐑𝐌𝐀𝐓𝐈𝐎𝐍</button>

        <div id="progressWrapper" class="progress-wrapper">
            <div id="progressBar" class="progress-bar"></div>
        </div>

        <div id="status" class="error"></div>
        <div id="result" class="result"></div>
    </div>

    <script>
        function startTenSecondBar() {
            const wrapper = document.getElementById('progressWrapper');
            const bar = document.getElementById('progressBar');

            wrapper.style.display = 'block';
            bar.style.transition = 'none';
            bar.style.width = '0%';

            void bar.offsetWidth;

            bar.style.transition = 'width 10s linear';
            bar.style.width = '100%';

            return new Promise((resolve) => {
                setTimeout(resolve, 10000);
            });
        }

        function stopProgressBar() {
            const wrapper = document.getElementById('progressWrapper');
            const bar = document.getElementById('progressBar');
            bar.style.transition = 'none';
            bar.style.width = '0%';
            wrapper.style.display = 'none';
        }

        async function fetchPlayer() {
            const uid = document.getElementById('uid').value.trim();
            const region = document.getElementById('region').value;
            const resBox = document.getElementById('result');
            const statusBox = document.getElementById('status');
            const btn = document.getElementById('submitBtn');

            statusBox.innerText = '';
            resBox.style.display = 'none';

            if (!uid) {
                statusBox.className = 'error';
                statusBox.innerText = 'يرجى إدخال 𝐈𝐃 𝐏𝐋𝐀𝐘𝐄𝐑 أولاً.';
                return;
            }

            btn.disabled = true;

            try {
                const [response] = await Promise.all([
                    fetch(`/api/player?uid=${uid}&region=${region}`),
                    startTenSecondBar()
                ]);

                const data = await response.json();
                stopProgressBar();
                btn.disabled = false;

                if (data.error) {
                    statusBox.className = 'error';
                    statusBox.innerText = data.error;
                    return;
                }

                const acc = data.AccountInfo || {};
                const guild = data.GuildInfo || {};
                const social = data.socialinfo || data.SocialInfo || {};
                const matchedItems = Array.isArray(data.MatchedOutfitItems) ? data.MatchedOutfitItems : [];

                let outfitHtml = `<div class="outfit-section"><div class="outfit-title">𝐎𝐔𝐓𝐅𝐈𝐓 / 𝐈𝐓𝐄𝐌𝐒</div>`;
                if (matchedItems.length > 0) {
                    matchedItems.forEach((it) => {
                        const info = it.itemData || {};
                        const title = info.name || info.description || 'غير متوفر';
                        const iconName = info.icon || 'غير متوفر';
                        const itemType = info.itemType || '';
                        outfitHtml += `
                            <div class="outfit-item">
                                <div><span class="label">ID:</span> <span class="value">${it.itemID}</span> — <span class="value">${title}</span></div>
                                <div class="outfit-meta">icon: ${iconName}${itemType ? ` | type: ${itemType}` : ''}</div>
                            </div>
                        `;
                    });
                } else {
                    outfitHtml += `<div class="outfit-item"><span class="value">لا توجد معرفات زي مطابقة في البيانات المستلمة</span></div>`;
                }
                outfitHtml += `</div>`;

                resBox.innerHTML = `
                    <div class="row"><span class="label">𝐍𝐀𝐌𝐄 𝐏𝐋𝐀𝐘𝐄𝐑</span><span class="value">${acc.AccountName ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">𝐄𝐗𝐏 𝐀𝐂𝐂𝐎𝐔𝐍𝐓</span><span class="value">${acc.AccountEXP ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">LEVEL ACCOUNT:</span><span class="value">${acc.AccountLevel ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">𝐑𝐄𝐆𝐈𝐎𝐍 𝐏𝐋𝐀𝐘𝐄𝐑:</span><span class="value">${acc.AccountRegion ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">𝐋𝐈𝐊𝐄 𝐏𝐋𝐀𝐘𝐄𝐑:</span><span class="value">${acc.AccountLikes ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">𝐋𝐄𝐕𝐄𝐋 𝐏𝐑𝐈𝐌𝐄:</span><span class="value">${acc.PrimeLevel ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">𝐈𝐃 𝐂𝐋𝐀𝐍:</span><span class="value">${guild.GuildID ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">𝐋𝐄𝐕𝐄𝐋 𝐂𝐋𝐀𝐍:</span><span class="value">${guild.GuildLevel ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">𝐌𝐄𝐌𝐁𝐄𝐑</span><span class="value">${guild.GuildMember ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">NAME CLAN:</span><span class="value">${guild.GuildName ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">OWNER CLAN:</span><span class="value">${guild.GuildOwner ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">ID ACCOUNT:</span><span class="value">${social.accountId ?? acc.accountId ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">LONGUAGE:</span><span class="value">${social.language ?? 'غير متوفر'}</span></div>
                    <div class="row"><span class="label">BAIO:</span><span class="value">${social.signature ?? social.AccountSignature ?? 'غير متوفر'}</span></div>
                    ${outfitHtml}

                    <details style="margin-top:14px;">
                        <summary style="cursor:pointer; color:#71717a; font-size:13px;">عرض البيانات الكاملة (JSON)</summary>
                        <pre>${JSON.stringify(data, null, 2)}</pre>
                    </details>
                `;
                resBox.style.display = 'block';
            } catch (e) {
                stopProgressBar();
                btn.disabled = false;
                statusBox.className = 'error';
                statusBox.innerText = 'حدث خطأ أثناء الاتصال بالخادم.';
            }
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/api/player")
def get_player():
    uid = request.args.get("uid")
    region = request.args.get("region", "ME")

    if not uid:
        return jsonify({"error": "يرجى إدخال UID"}), 400

    try:
        resp = requests.get(
            API_URL,
            headers={"x-api-key": API_KEY},
            params={"uid": uid, "region": region},
            timeout=15
        )
        if resp.status_code == 401:
            return jsonify({"error": "مفتاح API غير صالح أو مفقود."}), 401
        elif resp.status_code == 429:
            return jsonify({"error": "تم تجاوز الحد المسموح للطلبات لهذا المفتاح."}), 429
        elif resp.status_code != 200:
            return jsonify({"error": f"خطأ من المصدر ({resp.status_code}): {resp.text}"}), resp.status_code

        player_data = resp.json()
        matched_items = []

        try:
            items_by_id = load_item_data()
            outfit_ids = extract_outfit_ids(player_data)
            for item_id in outfit_ids:
                if item_id in items_by_id:
                    matched_items.append({
                        "itemID": item_id,
                        "itemData": items_by_id[item_id]
                    })
        except Exception:
            matched_items = []

        if isinstance(player_data, dict):
            player_data["MatchedOutfitItems"] = matched_items

        return jsonify(player_data)
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"فشل الاتصال بالخادم: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

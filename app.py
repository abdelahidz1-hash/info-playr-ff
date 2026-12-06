from flask import Flask, request, jsonify, render_template_string
import os
import requests

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>INFO FF - PLAYER DATABASE CHAT</title>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@300&display=swap" rel="stylesheet">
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
            height: 100vh;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        /* Header */
        .header {
            background-color: #0c0e12;
            padding: 14px 18px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid #1a1e26;
            flex-shrink: 0;
        }
        .header-text {
            display: flex;
            flex-direction: column;
        }
        .header-brand-title {
            font-size: 16px;
            font-weight: 800;
            letter-spacing: 0.8px;
            color: #ffffff;
        }
        .header-text p {
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.5px;
            color: #7d879c;
            margin-top: 2px;
        }
        .top-bot-btn {
            background-color: #0d0f14;
            border: 1px solid #1b1f29;
            border-radius: 10px;
            padding: 7px 12px;
            color: #00ff66;
            font-size: 12px;
            font-weight: 700;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 6px;
            transition: background-color 0.2s, border-color 0.2s;
        }
        .top-bot-btn:hover {
            background-color: #141821;
            border-color: #00ff66;
        }
        .top-bot-btn img {
            width: 18px;
            height: 18px;
            object-fit: contain;
        }

        /* AI Modal Banner */
        .ai-modal-backdrop {
            display: none;
            position: fixed;
            inset: 0;
            background-color: rgba(0, 0, 0, 0.78);
            z-index: 999;
            align-items: center;
            justify-content: center;
            padding: 14px;
        }
        .ai-modal-backdrop.open {
            display: flex;
        }
        .ai-modal-banner {
            width: 100%;
            max-width: 680px;
            height: 82vh;
            background-color: #0d0f14;
            border: 1px solid #1b1f29;
            border-radius: 16px;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .ai-modal-header {
            background-color: #0c0e12;
            border-bottom: 1px solid #1a1e26;
            padding: 12px 16px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-shrink: 0;
        }
        .ai-modal-title-wrap {
            display: flex;
            align-items: center;
            gap: 8px;
            color: #00ff66;
            font-size: 13px;
            font-weight: 800;
        }
        .ai-modal-title-wrap img {
            width: 22px;
            height: 22px;
            object-fit: contain;
        }
        .ai-close-btn {
            background-color: #1a1e26;
            color: #ffffff;
            border: 1px solid #2a303d;
            border-radius: 8px;
            padding: 5px 10px;
            font-size: 12px;
            font-weight: 700;
            cursor: pointer;
        }
        .ai-chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 14px;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        .ai-msg {
            max-width: 86%;
            padding: 10px 12px;
            border-radius: 12px;
            font-size: 13px;
            line-height: 1.5;
            white-space: pre-wrap;
            word-break: break-word;
        }
        .ai-msg.user {
            align-self: flex-end;
            background-color: #161b24;
            border: 1px solid #252c3a;
            color: #ffffff;
        }
        .ai-msg.bot {
            align-self: flex-start;
            background-color: #090b0f;
            border: 1px solid #161a22;
            color: #ffffff;
        }
        .ai-input-area {
            background-color: #0c0e12;
            border-top: 1px solid #1a1e26;
            padding: 10px 12px;
            display: flex;
            gap: 8px;
            flex-shrink: 0;
        }
        .ai-input-area input {
            flex: 1;
            height: 42px;
            background-color: #0e1015;
            border: 1.5px solid #232833;
            border-radius: 10px;
            padding: 0 12px;
            color: #ffffff;
            font-size: 13px;
            outline: none;
        }
        .ai-input-area input:focus {
            border-color: #343b4a;
        }
        .ai-send-btn {
            height: 42px;
            padding: 0 14px;
            background-color: #1a1e26;
            color: #00ff66;
            border: 1px solid #2a303d;
            border-radius: 10px;
            font-size: 12px;
            font-weight: 700;
            cursor: pointer;
        }

        /* Chat Area */
        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 18px 14px;
            max-width: 680px;
            width: 100%;
            margin: 0 auto;
            display: flex;
            flex-direction: column;
            gap: 14px;
        }

        .message-row {
            display: flex;
            flex-direction: column;
            width: 100%;
        }
        .message-row.user {
            align-items: flex-end;
        }
        .message-row.bot {
            align-items: flex-start;
        }
        .message-row.welcome-right {
            align-items: flex-end;
        }

        .welcome-banner-small {
            background-color: #0d0f14;
            border: 1px solid #191d26;
            border-radius: 14px 14px 4px 14px;
            padding: 10px 14px;
            max-width: 82%;
            display: flex;
            align-items: center;
            gap: 10px;
            direction: rtl;
        }
        .welcome-banner-small img {
            width: 28px;
            height: 28px;
            object-fit: contain;
            flex-shrink: 0;
        }
        .welcome-banner-text {
            font-family: 'Cairo', 'Cairo Black', sans-serif;
            font-weight: 300;
            font-size: 12px;
            line-height: 1.5;
            color: #00ff66;
            text-shadow: 0 0 10px rgba(0, 255, 102, 0.55);
            text-align: right;
        }

        .user-bubble {
            background-color: transparent;
            border: none;
            color: #ffffff;
            padding: 4px 2px;
            border-radius: 0;
            max-width: 82%;
            font-size: 14px;
            font-weight: 600;
            word-break: break-word;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .bot-bubble {
            background-color: #0d0f14;
            border: 1px solid #1b1f29;
            border-radius: 16px 16px 16px 4px;
            padding: 16px;
            width: 100%;
            max-width: 100%;
        }

        .bot-status-bubble {
            background-color: #0d0f14;
            border: 1px solid #191d26;
            border-radius: 16px 16px 16px 4px;
            padding: 14px 16px;
            max-width: 88%;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .bot-status-bubble.welcome-box {
            flex-direction: column;
            align-items: center;
            text-align: center;
            padding: 28px 20px;
            max-width: 100%;
            width: 100%;
        }
        .bot-status-bubble svg {
            width: 36px;
            height: 36px;
            stroke: #3c4558;
            margin-bottom: 10px;
        }
        .loading-img {
            width: 24px;
            height: 24px;
            object-fit: contain;
            flex-shrink: 0;
        }
        .status-title {
            font-size: 14px;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 4px;
        }
        .status-desc {
            font-size: 12px;
            color: #7d879c;
            line-height: 1.45;
        }
        .error-text {
            color: #ff4d4d;
        }

        /* Result Card Inside Bot Bubble */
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
            flex-wrap: wrap;
            gap: 5px;
        }
        .nickname-badge {
            width: 16px;
            height: 16px;
            object-fit: contain;
            flex-shrink: 0;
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
            grid-template-columns: repeat(3, 1fr);
            gap: 8px;
            margin-bottom: 8px;
        }
        .id-icon-card {
            background-color: #090b0f;
            border: 1px solid #161a22;
            border-radius: 10px;
            padding: 8px;
            aspect-ratio: 1 / 1;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 6px;
            text-align: center;
        }
        .id-icon-card img {
            width: 44px;
            height: 44px;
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
            padding: 10px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 6px;
            text-align: center;
        }
        .media-card img {
            max-width: 100%;
            width: 48px;
            height: 48px;
            object-fit: contain;
            border-radius: 6px;
        }

        /* Bottom Chat Input Bar */
        .chat-input-bar {
            background-color: #0c0e12;
            border-top: 1px solid #1a1e26;
            padding: 12px 14px;
            margin-bottom: 52px;
            flex-shrink: 0;
        }
        .search-box {
            display: flex;
            gap: 10px;
            max-width: 680px;
            width: 100%;
            margin: 0 auto;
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
            color: #6b7280;
            font-size: 16px;
            margin-right: 10px;
            display: flex;
            align-items: center;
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
    </style>
</head>
<body>

    <div class="header">
        <div class="header-text">
            <div class="header-brand-title"></div>
            <p></p>
        </div>
        <button type="button" class="top-bot-btn" onclick="openAiModal()" aria-label="AI Bot">
            <img src="https://images.icon-icons.com/3399/PNG/96/bot_icon_214984.png" alt="Bot">
            <span>BOT</span>
        </button>
    </div>

    <div class="ai-modal-backdrop" id="aiModalBackdrop">
        <div class="ai-modal-banner">
            <div class="ai-modal-header">
                <div class="ai-modal-title-wrap">
                    <img src="https://images.icon-icons.com/3399/PNG/96/bot_icon_214984.png" alt="AI Bot">
                    <span>AI CHAT (api.txt)</span>
                </div>
                <button type="button" class="ai-close-btn" onclick="closeAiModal()">✕</button>
            </div>
            <div class="ai-chat-messages" id="aiChatMessages">
                <div class="ai-msg bot">مرحباً بك في دردشة الذكاء الاصطناعي. اكتب رسالتك وسيتم إرسالها عبر api.txt.</div>
            </div>
            <div class="ai-input-area">
                <input type="text" id="aiMessageInput" placeholder="اكتب رسالتك للذكاء الاصطناعي...">
                <button type="button" class="ai-send-btn" onclick="sendAiMessage()">إرسال</button>
            </div>
        </div>
    </div>

    <div class="chat-container" id="chatContainer">
        <div class="message-row welcome-right" id="welcomeRow">
            <div class="welcome-banner-small">
                <img src="https://images.icon-icons.com/3399/PNG/96/bot_icon_214984.png" alt="Bot Icon">
                <div class="welcome-banner-text">
                    مرحبا بك يا صديقي هذا بوت يقوم بجلب معلومات عن اي حساب باستخدام id player
                </div>
            </div>
        </div>
    </div>

    <div class="chat-input-bar">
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
    </div>

    <script>
        const fancyDigitsMap = {
            '0': '⓿', '1': '❶', '2': '❷', '3': '❸', '4': '❹',
            '5': '❺', '6': '❻', '7': '❼', '8': '❽', '9': '❾'
        };
        const normalDigitsMap = {
            '⓿': '0', '❶': '1', '❷': '2', '❸': '3', '❹': '4',
            '❺': '5', '❻': '6', '❼': '7', '❽': '8', '❾': '9'
        };

        const languageMap = {
            'LANGUAGE_EN': 'English',
            'LANGUAGE_AR': 'Arabic',
            'LANGUAGE_FR': 'French',
            'LANGUAGE_ES': 'Spanish',
            'LANGUAGE_PT': 'Portuguese',
            'LANGUAGE_RU': 'Russian',
            'LANGUAGE_TR': 'Turkish',
            'LANGUAGE_DE': 'German',
            'LANGUAGE_IT': 'Italian',
            'LANGUAGE_ID': 'Indonesian',
            'LANGUAGE_TH': 'Thai',
            'LANGUAGE_VI': 'Vietnamese',
            'LANGUAGE_ZH': 'Chinese',
            'LANGUAGE_JA': 'Japanese',
            'LANGUAGE_KO': 'Korean',
            'LANGUAGE_HI': 'Hindi',
            'LANGUAGE_BN': 'Bengali',
            'LANGUAGE_UR': 'Urdu',
            'LANGUAGE_FA': 'Persian',
            'LANGUAGE_MS': 'Malay',
            'LANGUAGE_TL': 'Tagalog'
        };

        let copyCounter = 0;

        function openAiModal() {
            document.getElementById('aiModalBackdrop').classList.add('open');
            setTimeout(() => document.getElementById('aiMessageInput').focus(), 50);
        }

        function closeAiModal() {
            document.getElementById('aiModalBackdrop').classList.remove('open');
        }

        const aiInputEl = document.getElementById('aiMessageInput');
        const aiChatMessagesEl = document.getElementById('aiChatMessages');

        aiInputEl.addEventListener('keypress', function(event) {
            if (event.key === 'Enter') {
                sendAiMessage();
            }
        });

        function appendAiMessage(role, text) {
            const msgDiv = document.createElement('div');
            msgDiv.className = `ai-msg ${role}`;
            msgDiv.textContent = text;
            aiChatMessagesEl.appendChild(msgDiv);
            aiChatMessagesEl.scrollTop = aiChatMessagesEl.scrollHeight;
            return msgDiv;
        }

        async function sendAiMessage() {
            const message = aiInputEl.value.trim();
            if (!message) return;

            aiInputEl.value = '';
            appendAiMessage('user', message);
            const loadingMsg = appendAiMessage('bot', '...');

            try {
                const response = await fetch('/api/ai-chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message })
                });
                const data = await response.json();
                if (!response.ok || data.error) {
                    loadingMsg.textContent = data.error || 'حدث خطأ أثناء الاتصال بالذكاء الاصطناعي.';
                    return;
                }
                loadingMsg.textContent = data.reply || 'لا يوجد رد.';
            } catch (err) {
                loadingMsg.textContent = 'تعذر الاتصال بالخادم.';
            }
        }

        function toFancyDigits(str) {
            return str.replace(/[0-9]/g, ch => fancyDigitsMap[ch] || ch);
        }

        function toNormalDigits(str) {
            return str.replace(/[⓿❶❷❸❹❺❻❼❽❾]/g, ch => normalDigitsMap[ch] || ch).replace(/[^0-9]/g, '');
        }

        const uidInputEl = document.getElementById("uidInput");
        const chatContainerEl = document.getElementById("chatContainer");

        uidInputEl.addEventListener("input", function() {
            const normalVal = toNormalDigits(this.value);
            this.value = toFancyDigits(normalVal);
        });

        uidInputEl.addEventListener("keypress", function(event) {
            if (event.key === "Enter") {
                searchPlayer();
            }
        });

        function scrollToBottom() {
            chatContainerEl.scrollTop = chatContainerEl.scrollHeight;
        }

        function copyTextDirect(textToCopy, badgeId) {
            const badge = document.getElementById(badgeId);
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

        function copySpecificAccountId(valueId, badgeId) {
            const valEl = document.getElementById(valueId);
            const badge = document.getElementById(badgeId);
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

        function buildIdIconsHtml(rawValue) {
            const ids = extractIdList(rawValue);
            if (ids.length === 0) {
                return `<div class="empty-ids-note" style="display:block;">N/A</div>`;
            }

            const cards = ids.map(id => {
                const cleanId = String(id).trim();
                const imgUrl = `https://cdn.jsdelivr.net/gh/ShahGCreator/icon@main/PNG/${encodeURIComponent(cleanId)}.png`;
                return `
                    <div class="id-icon-card">
                        <img src="${imgUrl}" alt="" onerror="this.parentElement.style.display='none'">
                    </div>
                `;
            }).join('');

            return `<div class="items-list-grid">${cards}</div>`;
        }

        function buildSinglePetIconCardHtml(label, rawValue) {
            if (rawValue === undefined || rawValue === null || String(rawValue).trim() === '') {
                return `
                    <div class="id-icon-card">
                        <div class="info-label" style="margin-bottom:0;">${escapeHtmlText(label)}</div>
                        <span class="info-value" style="color:#7d879c;">N/A</span>
                    </div>
                `;
            }

            const cleanId = String(rawValue).trim();
            const imgUrl = `https://cdn.jsdelivr.net/gh/ShahGCreator/icon@main/PNG/${encodeURIComponent(cleanId)}.png`;
            return `
                <div class="id-icon-card">
                    <div class="info-label" style="margin-bottom:0;">${escapeHtmlText(label)}</div>
                    <img src="${imgUrl}" alt="" onerror="this.parentElement.style.display='none'">
                </div>
            `;
        }

        function buildSingleMediaIconHtml(rawValue) {
            if (rawValue === undefined || rawValue === null || String(rawValue).trim() === '') {
                return `<span class="info-value" style="color:#7d879c;">N/A</span>`;
            }

            const cleanId = String(rawValue).trim();
            const imgUrl = `https://cdn.jsdelivr.net/gh/ShahGCreator/icon@main/PNG/${encodeURIComponent(cleanId)}.png`;
            return `<img src="${imgUrl}" alt="" onerror="this.parentElement.style.display='none'">`;
        }

        function escapeHtmlText(str) {
            return String(str)
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;');
        }

        function formatLanguageValue(rawLang) {
            const code = String(rawLang).trim().toUpperCase();
            if (languageMap[code]) {
                return languageMap[code];
            }
            if (code.startsWith('LANGUAGE_')) {
                const suffix = code.replace('LANGUAGE_', '').toLowerCase();
                return suffix.charAt(0).toUpperCase() + suffix.slice(1);
            }
            return String(rawLang);
        }

        function formatSignatureColored(rawSig) {
            const str = String(rawSig);
            const regex = /\[([0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})\]|(#(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3}))/g;
            let lastIndex = 0;
            let currentColor = null;
            let html = '';
            let match;

            while ((match = regex.exec(str)) !== null) {
                if (match.index > lastIndex) {
                    const textPart = escapeHtmlText(str.slice(lastIndex, match.index));
                    if (currentColor) {
                        html += `<span style="color:${currentColor};">${textPart}</span>`;
                    } else {
                        html += textPart;
                    }
                }

                if (match[1]) {
                    let hex = match[1];
                    if (hex.length === 8) {
                        currentColor = '#' + hex;
                    } else {
                        currentColor = '#' + hex;
                    }
                } else if (match[2]) {
                    currentColor = match[2];
                }

                lastIndex = regex.lastIndex;
            }

            if (lastIndex < str.length) {
                const textPart = escapeHtmlText(str.slice(lastIndex));
                if (currentColor) {
                    html += `<span style="color:${currentColor};">${textPart}</span>`;
                } else {
                    html += textPart;
                }
            }

            return html || escapeHtmlText(str);
        }

        function formatFieldValue(field, data) {
            const raw = data[field];
            const valText = (raw !== undefined && raw !== null && raw !== '') ? raw : 'N/A';
            if (field === 'nickname' && valText !== 'N/A') {
                return `<img src="https://cdn.jsdelivr.net/gh/0xme/ff-resources@main/pngs/300x300/FF_Icon_Celebrity.png" alt="Celebrity Badge" class="nickname-badge"><span>${escapeHtmlText(valText)}</span>`;
            }
            if (field === 'language' && valText !== 'N/A') {
                return `${escapeHtmlText(formatLanguageValue(valText))}`;
            }
            if (field === 'signature' && valText !== 'N/A') {
                return formatSignatureColored(valText);
            }
            if (field === 'petIsSelected' && valText !== 'N/A') {
                return `${escapeHtmlText(String(valText))}`;
            }
            return `${escapeHtmlText(valText)}`;
        }

        function buildPlayerResultHtml(data) {
            copyCounter += 1;
            const accIdEl = `val_accountId_${copyCounter}`;
            const badgeEl = `copiedBadge_${copyCounter}`;

            return `
                <div class="bot-bubble">
                    <div class="section-title">
                        <img src="https://i.ibb.co/9HTbmTL7/25cc5da9-bbcf-42b8-869e-9302593f6070.png" alt="Player Icon" class="section-icon">
                        <span>Player Information</span>
                    </div>
                    <div class="info-grid">
                        <div class="info-item">
                            <div class="info-label">
                                <span>Account ID</span>
                                <span style="display:flex;align-items:center;">
                                    <span class="copied-badge" id="${badgeEl}"></span>
                                    <button type="button" class="copy-btn" onclick="copySpecificAccountId('${accIdEl}', '${badgeEl}')" title="Copy Account ID" aria-label="Copy Account ID">
                                        <img src="https://images.icon-icons.com/1875/PNG/96/copy_120015.png" alt="Copy">
                                    </button>
                                </span>
                            </div>
                            <div class="info-value" id="${accIdEl}">${formatFieldValue('accountId', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Nickname</div>
                            <div class="info-value">${formatFieldValue('nickname', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Region</div>
                            <div class="info-value">${formatFieldValue('region', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Level</div>
                            <div class="info-value">${formatFieldValue('level', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">EXP</div>
                            <div class="info-value">${formatFieldValue('exp', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Liked</div>
                            <div class="info-value">${formatFieldValue('liked', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Language</div>
                            <div class="info-value">${formatFieldValue('language', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Release Version</div>
                            <div class="info-value">${formatFieldValue('releaseVersion', data)}</div>
                        </div>
                        <div class="info-item full-width" style="margin-bottom: 14px;">
                            <div class="info-label">Signature</div>
                            <div class="info-value">${formatFieldValue('signature', data)}</div>
                        </div>
                    </div>

                    <div class="section-title" style="margin-top: 22px;">
                        <img src="https://i.ibb.co/9mb5Cxyf/IMG-20261129-083706.png" alt="Guild Icon" class="section-icon">
                        <span>Guild / Clan Information</span>
                    </div>
                    <div class="info-grid" style="margin-bottom: 18px;">
                        <div class="info-item">
                            <div class="info-label">Clan ID</div>
                            <div class="info-value">${formatFieldValue('clanId', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Clan Name</div>
                            <div class="info-value">${formatFieldValue('clanName', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Captain ID</div>
                            <div class="info-value">${formatFieldValue('captainId', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Clan Level</div>
                            <div class="info-value">${formatFieldValue('clanLevel', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Capacity</div>
                            <div class="info-value">${formatFieldValue('capacity', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Member Num</div>
                            <div class="info-value">${formatFieldValue('memberNum', data)}</div>
                        </div>
                    </div>

                    <div class="section-title" style="margin-top: 24px;">
                        <span>Pet FF</span>
                    </div>
                    <div class="info-grid" style="margin-bottom: 8px;">
                        <div class="info-item">
                            <div class="info-label">name</div>
                            <div class="info-value">${formatFieldValue('petName', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">level</div>
                            <div class="info-value">${formatFieldValue('petLevel', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">exp</div>
                            <div class="info-value">${formatFieldValue('petExp', data)}</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">is Selected</div>
                            <div class="info-value">${formatFieldValue('petIsSelected', data)}</div>
                        </div>
                    </div>
                    <div class="items-list-grid">
                        ${buildSinglePetIconCardHtml('id', data.petId)}
                        ${buildSinglePetIconCardHtml('skin Id', data.petSkinId)}
                        ${buildSinglePetIconCardHtml('selected Skill Id', data.petSelectedSkillId)}
                    </div>

                    <div class="section-title">
                        <span>Banner and Avatar</span>
                    </div>
                    <div class="media-grid">
                        <div class="media-card">
                            <div class="info-label"><span>Banner</span></div>
                            <div>${buildSingleMediaIconHtml(data.bannerId)}</div>
                        </div>
                        <div class="media-card">
                            <div class="info-label"><span>Avatar</span></div>
                            <div>${buildSingleMediaIconHtml(data.headPic)}</div>
                        </div>
                    </div>

                    <div class="section-title">
                        <span>Equipped Skills & Weapon Skins</span>
                    </div>
                    <div class="sub-label">equiped Skills</div>
                    ${buildIdIconsHtml(data.equipedSkills)}

                    <div class="sub-label">weapon Skin Shows</div>
                    ${buildIdIconsHtml(data.weaponSkinShows)}
                </div>
            `;
        }

        async function searchPlayer() {
            const rawDisplayUid = uidInputEl.value.trim();
            const uid = toNormalDigits(rawDisplayUid);
            if (!uid) return;

            uidInputEl.value = '';

            const welcomeRow = document.getElementById('welcomeRow');
            if (welcomeRow) {
                welcomeRow.remove();
            }

            copyCounter += 1;
            const userBadgeEl = `userCopiedBadge_${copyCounter}`;

            const userMsgRow = document.createElement('div');
            userMsgRow.className = 'message-row user';
            userMsgRow.innerHTML = `
                <div class="user-bubble">
                    <span class="copied-badge" id="${userBadgeEl}"></span>
                    <button type="button" class="copy-btn" onclick="copyTextDirect('${uid}', '${userBadgeEl}')" title="Copy ID" aria-label="Copy ID">
                        <img src="https://images.icon-icons.com/1875/PNG/96/copy_120015.png" alt="Copy">
                    </button>
                    <span>${rawDisplayUid}</span>
                </div>
            `;
            chatContainerEl.appendChild(userMsgRow);

            const botMsgRow = document.createElement('div');
            botMsgRow.className = 'message-row bot';
            botMsgRow.innerHTML = `
                <div class="bot-status-bubble">
                    <img src="https://images.icon-icons.com/390/PNG/96/clockwise-rotation_38553.png" alt="Loading" class="loading-img">
                    <div>
                        <div class="status-desc">PLAYER INFORMATION</div>
                    </div>
                </div>
            `;
            chatContainerEl.appendChild(botMsgRow);
            scrollToBottom();

            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 10000);

            try {
                const response = await fetch(`/api/player?uid=${encodeURIComponent(uid)}`, {
                    signal: controller.signal
                });
                clearTimeout(timeoutId);
                const data = await response.json();

                if (!response.ok || data.error) {
                    botMsgRow.innerHTML = `
                        <div class="bot-status-bubble">
                            <div>
                                <div class="status-title error-text">Player Not Found</div>
                                <div class="status-desc">${data.error || 'Could not retrieve data for this UID.'}</div>
                            </div>
                        </div>
                    `;
                    scrollToBottom();
                    return;
                }

                botMsgRow.innerHTML = buildPlayerResultHtml(data);
                scrollToBottom();

            } catch (err) {
                clearTimeout(timeoutId);
                botMsgRow.innerHTML = `
                    <div class="bot-status-bubble">
                        <div>
                            <div class="status-title error-text">${err.name === 'AbortError' ? 'Request Timeout' : 'Connection Error'}</div>
                            <div class="status-desc">${err.name === 'AbortError' ? 'Fetching player info exceeded 10 seconds.' : 'Failed to connect to the server.'}</div>
                        </div>
                    </div>
                `;
                scrollToBottom();
            }
        }
    </script>
</body>
</html>
"""

def read_api_txt():
    api_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'api.txt')
    try:
        with open(api_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except FileNotFoundError:
        return ''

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

@app.route('/api/ai-chat', methods=['POST'])
def ai_chat():
    payload_in = request.get_json(silent=True) or {}
    message = (payload_in.get('message') or '').strip()
    if not message:
        return jsonify({'error': 'Message is required'}), 400

    api_content = read_api_txt()
    if not api_content:
        return jsonify({'error': 'api.txt is empty or missing'}), 400

    try:
        if api_content.startswith('http://') or api_content.startswith('https://'):
            resp = requests.post(api_content, json={'message': message, 'prompt': message}, timeout=15)
            if resp.status_code != 200:
                return jsonify({'error': 'AI API returned an error'}), resp.status_code
            try:
                res_json = resp.json()
                reply = (
                    res_json.get('reply')
                    or res_json.get('response')
                    or res_json.get('message')
                    or res_json.get('text')
                    or str(res_json)
                )
            except ValueError:
                reply = resp.text
            return jsonify({'reply': reply})

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_content}"
        body = {
            'contents': [
                {'parts': [{'text': message}]}
            ]
        }
        resp = requests.post(url, json=body, timeout=15)
        if resp.status_code != 200:
            return jsonify({'error': 'Gemini API returned an error'}), resp.status_code

        res_json = resp.json()
        reply = (
            res_json.get('candidates', [{}])[0]
            .get('content', {})
            .get('parts', [{}])[0]
            .get('text', '')
        )
        return jsonify({'reply': reply or 'No response'})
    except requests.Timeout:
        return jsonify({'error': 'AI request timed out'}), 504
    except Exception as e:
        return jsonify({'error': str(e)}), 500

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
        resp = requests.get(api_url, timeout=10)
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

        pet_info = find_value(raw_data, 'petInfo') or {}
        if isinstance(pet_info, dict):
            extracted['petId'] = pet_info.get('id')
            extracted['petName'] = pet_info.get('name')
            extracted['petLevel'] = pet_info.get('level')
            extracted['petExp'] = pet_info.get('exp')
            extracted['petIsSelected'] = pet_info.get('isSelected')
            extracted['petSkinId'] = pet_info.get('skinId')
            extracted['petSelectedSkillId'] = pet_info.get('selectedSkillId')
        else:
            extracted['petId'] = None
            extracted['petName'] = None
            extracted['petLevel'] = None
            extracted['petExp'] = None
            extracted['petIsSelected'] = find_value(raw_data, 'isSelected')
            extracted['petSkinId'] = find_value(raw_data, 'skinId')
            extracted['petSelectedSkillId'] = find_value(raw_data, 'selectedSkillId')
            
        if not extracted.get('accountId') and not extracted.get('nickname'):
            return jsonify({'error': 'Account not found'}), 404

        return jsonify(extracted)
    except requests.Timeout:
        return jsonify({'error': 'Request timed out after 10 seconds'}), 504
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)

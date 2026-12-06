from flask import Flask, request, jsonify, render_template_string
import requests
import os
import threading

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GIFT_FILE_PATH = os.path.join(BASE_DIR, "gift.txt")
USED_GIFT_FILE_PATH = os.path.join(BASE_DIR, "used_gifts.txt")
BONUS_ATTEMPTS_PER_CODE = 10
gift_lock = threading.Lock()


def ensure_gift_files():
    if not os.path.exists(GIFT_FILE_PATH):
        with open(GIFT_FILE_PATH, "w", encoding="utf-8") as f:
            f.write("# ضع كل كود هدية في سطر مستقل\n")
    if not os.path.exists(USED_GIFT_FILE_PATH):
        with open(USED_GIFT_FILE_PATH, "w", encoding="utf-8") as f:
            f.write("")


def load_codes(filepath):
    ensure_gift_files()
    codes = set()
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            cleaned = line.strip()
            if not cleaned or cleaned.startswith("#"):
                continue
            codes.add(cleaned.upper())
    return codes


def save_remaining_codes(codes_set):
    with open(GIFT_FILE_PATH, "w", encoding="utf-8") as f:
        for code in sorted(codes_set):
            f.write(f"{code}\n")


def mark_code_as_used(code_upper):
    with open(USED_GIFT_FILE_PATH, "a", encoding="utf-8") as f:
        f.write(f"{code_upper}\n")


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>INFO FF - PLAYER DATABASE CHAT</title>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700;900&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-main: #06070a;
            --bg-surface: rgba(14, 17, 23, 0.85);
            --bg-card: #0c0f14;
            --bg-card-inner: #080a0e;
            --border-subtle: rgba(255, 255, 255, 0.06);
            --border-hover: rgba(0, 255, 102, 0.35);
            --accent: #00ff66;
            --accent-dim: rgba(0, 255, 102, 0.12);
            --accent-glow: rgba(0, 255, 102, 0.4);
            --text-primary: #f8fafc;
            --text-secondary: #8b95a5;
            --text-muted: #5a6475;
            --danger: #ff4d4f;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            -webkit-tap-highlight-color: transparent;
        }

        /* Custom Scrollbar */
        ::-webkit-scrollbar {
            width: 5px;
            height: 5px;
        }
        ::-webkit-scrollbar-track {
            background: transparent;
        }
        ::-webkit-scrollbar-thumb {
            background: #1f2430;
            border-radius: 10px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #2f3749;
        }

        body {
            background-color: var(--bg-main);
            background-image: 
                radial-gradient(circle at 50% 0%, rgba(0, 255, 102, 0.05) 0%, transparent 45%),
                radial-gradient(circle at 85% 90%, rgba(16, 185, 129, 0.03) 0%, transparent 40%);
            color: var(--text-primary);
            height: 100vh;
            height: 100dvh;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }

        /* Header */
        .header {
            background: rgba(10, 12, 17, 0.8);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            padding: 14px 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid var(--border-subtle);
            flex-shrink: 0;
            position: relative;
            z-index: 20;
            box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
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
            color: var(--text-secondary);
            margin-top: 2px;
        }

        /* Circular History Button in Header */
        .history-btn {
            width: 42px;
            height: 42px;
            border-radius: 50%;
            background: linear-gradient(145deg, #161a22, #0f1218);
            border: 1px solid var(--border-subtle);
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
            padding: 0;
            flex-shrink: 0;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
        }
        .history-btn:hover {
            background: #1b202b;
            border-color: var(--border-hover);
            box-shadow: 0 0 16px rgba(0, 255, 102, 0.15);
            transform: translateY(-1px);
        }
        .history-btn:active {
            transform: scale(0.93);
        }
        .history-btn img {
            width: 19px;
            height: 19px;
            object-fit: contain;
            filter: brightness(0) invert(1);
            opacity: 0.9;
        }

        /* History Popover Banner */
        .history-backdrop {
            display: none;
            position: fixed;
            inset: 0;
            background: rgba(3, 4, 7, 0.6);
            backdrop-filter: blur(4px);
            -webkit-backdrop-filter: blur(4px);
            z-index: 40;
            animation: fadeIn 0.2s ease;
        }
        .history-backdrop.open {
            display: block;
        }
        .history-popover {
            display: none;
            position: fixed;
            top: 70px;
            right: 18px;
            width: 325px;
            max-width: calc(100vw - 36px);
            background: rgba(13, 16, 22, 0.95);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 18px;
            padding: 14px;
            box-shadow: 0 20px 45px rgba(0, 0, 0, 0.85), 0 0 0 1px rgba(0, 255, 102, 0.06);
            z-index: 50;
            direction: rtl;
            animation: popSlideDown 0.25s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .history-popover.open {
            display: block;
        }
        .history-popover-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            padding-bottom: 10px;
            margin-bottom: 10px;
            border-bottom: 1px solid var(--border-subtle);
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1px;
            color: var(--accent);
            text-shadow: 0 0 12px var(--accent-glow);
        }
        .history-quota-timer {
            font-family: 'Inter', 'Cairo', sans-serif;
            font-size: 10.5px;
            font-weight: 700;
            color: var(--text-primary);
            text-shadow: none;
            letter-spacing: 0.4px;
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid var(--border-subtle);
            border-radius: 8px;
            padding: 3px 7px;
            white-space: nowrap;
            direction: ltr;
        }
        .history-list {
            display: flex;
            flex-direction: column;
            gap: 8px;
            max-height: 290px;
            overflow-y: auto;
        }
        .history-item {
            background-color: var(--bg-card-inner);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 10px 12px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            transition: border-color 0.2s, background-color 0.2s, transform 0.2s;
        }
        .history-item:hover {
            border-color: rgba(255, 255, 255, 0.14);
            background-color: #0d1017;
        }
        .history-item-info {
            display: flex;
            flex-direction: column;
            min-width: 0;
            flex: 1;
            text-align: right;
        }
        .history-item-uid {
            font-size: 13px;
            font-weight: 700;
            color: #ffffff;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            letter-spacing: 0.4px;
        }
        .history-item-nick {
            font-size: 11px;
            color: var(--text-secondary);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            margin-top: 3px;
        }
        .history-item-actions {
            display: flex;
            align-items: center;
            gap: 6px;
            flex-shrink: 0;
        }
        .history-action-btn {
            width: 34px;
            height: 34px;
            border-radius: 10px;
            background-color: #131720;
            border: 1px solid var(--border-subtle);
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            padding: 0;
            transition: all 0.2s ease;
        }
        .history-action-btn:hover {
            background-color: #1c222e;
            border-color: var(--border-hover);
            transform: translateY(-1px);
        }
        .history-action-btn:active {
            transform: scale(0.94);
        }
        .history-action-btn img {
            width: 15px;
            height: 15px;
            object-fit: contain;
        }
        .history-empty {
            font-family: 'Cairo', sans-serif;
            text-align: center;
            color: var(--text-secondary);
            font-size: 13px;
            padding: 20px 8px;
        }

        /* Chat Area */
        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 22px 16px 28px;
            max-width: 720px;
            width: 100%;
            margin: 0 auto;
            display: flex;
            flex-direction: column;
            gap: 16px;
            scroll-behavior: smooth;
        }

        .message-row {
            display: flex;
            flex-direction: column;
            width: 100%;
            animation: messageSlideUp 0.35s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .message-row.user {
            align-items: flex-end;
        }
        .message-row.bot {
            align-items: flex-start;
        }
        .message-row.welcome-right {
            align-items: flex-end;
            margin-top: 6px;
        }

        .welcome-banner-small {
            background: linear-gradient(145deg, rgba(16, 20, 28, 0.92), rgba(10, 13, 18, 0.96));
            border: 1px solid rgba(0, 255, 102, 0.18);
            border-radius: 18px 18px 4px 18px;
            padding: 0;
            max-width: 320px;
            width: 100%;
            display: flex;
            flex-direction: column;
            align-items: stretch;
            gap: 0;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.04);
        }
        .welcome-banner-small img {
            width: 100%;
            height: 175px;
            object-fit: cover;
            display: block;
            flex-shrink: 0;
        }
        .welcome-banner-text {
            font-family: 'Inter', 'Cairo', sans-serif;
            font-weight: 800;
            font-size: 13px;
            line-height: 1.45;
            letter-spacing: 0.7px;
            padding: 11px 14px;
            margin: 0;
            color: var(--accent);
            text-shadow: 0 0 12px rgba(0, 255, 102, 0.35);
            text-align: center;
        }
        .welcome-banner-subtext {
            font-family: 'Cairo', sans-serif;
            font-weight: 350;
            font-size: 12.5px;
            line-height: 1.65;
            padding: 0 14px 13px;
            margin: 0;
            color: var(--text-primary);
            direction: rtl;
            text-align: right;
            white-space: pre-line;
        }

        .user-bubble {
            background: linear-gradient(135deg, #151a23 0%, #0f131a 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            color: #ffffff;
            padding: 9px 14px;
            border-radius: 16px 16px 4px 16px;
            max-width: 85%;
            font-size: 14px;
            font-weight: 700;
            letter-spacing: 0.5px;
            word-break: break-word;
            display: flex;
            align-items: center;
            gap: 8px;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35);
        }

        .bot-bubble {
            background: linear-gradient(180deg, #0e1117 0%, #0a0c10 100%);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 20px 20px 20px 6px;
            padding: 18px;
            width: 100%;
            max-width: 100%;
            box-shadow: 0 16px 40px rgba(0, 0, 0, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.04);
        }

        .bot-status-bubble {
            background: rgba(14, 17, 23, 0.9);
            border: 1px solid var(--border-subtle);
            border-radius: 18px 18px 18px 6px;
            padding: 14px 18px;
            max-width: 88%;
            display: flex;
            align-items: center;
            gap: 12px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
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
            width: 22px;
            height: 22px;
            object-fit: contain;
            flex-shrink: 0;
            animation: spinSlow 1.1s linear infinite;
            filter: drop-shadow(0 0 6px var(--accent-glow));
        }
        .status-title {
            font-size: 14px;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 3px;
        }
        .status-desc {
            font-size: 12px;
            font-weight: 600;
            letter-spacing: 0.6px;
            color: var(--text-secondary);
            line-height: 1.45;
        }
        .error-text {
            color: var(--danger);
        }
        .success-text {
            color: var(--accent);
        }

        /* Result Card Inside Bot Bubble */
        .section-title {
            display: flex;
            align-items: center;
            gap: 9px;
            font-size: 11px;
            font-weight: 800;
            color: var(--accent);
            text-shadow: 0 0 12px rgba(0, 255, 102, 0.35);
            letter-spacing: 1.2px;
            margin-bottom: 14px;
            margin-top: 18px;
            text-transform: uppercase;
            border-bottom: 1px solid rgba(255, 255, 255, 0.06);
            padding-bottom: 8px;
            position: relative;
        }
        .section-title::after {
            content: '';
            position: absolute;
            bottom: -1px;
            left: 0;
            width: 42px;
            height: 2px;
            background: var(--accent);
            border-radius: 2px;
            box-shadow: 0 0 8px var(--accent);
        }
        .section-title:first-child {
            margin-top: 0;
        }
        .section-icon {
            width: 20px;
            height: 20px;
            border-radius: 5px;
            object-fit: cover;
            flex-shrink: 0;
        }
        .info-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
        }
        .info-item {
            background-color: var(--bg-card-inner);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 11px 13px;
            transition: border-color 0.2s ease, transform 0.2s ease, background-color 0.2s ease;
        }
        .info-item:hover {
            border-color: rgba(255, 255, 255, 0.13);
            background-color: #0b0e14;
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
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.7px;
            font-weight: 700;
            margin-bottom: 5px;
        }
        .copy-btn {
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 6px;
            padding: 3px 5px;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            opacity: 0.85;
            transition: all 0.2s ease;
        }
        .copy-btn:hover {
            opacity: 1;
            background: var(--accent-dim);
            border-color: var(--border-hover);
            transform: scale(1.06);
        }
        .copy-btn:active {
            transform: scale(0.94);
        }
        .copy-btn img {
            width: 13px;
            height: 13px;
            object-fit: contain;
        }
        .copied-badge {
            font-size: 9px;
            color: var(--accent);
            font-weight: 800;
            letter-spacing: 0.4px;
            margin-right: 4px;
        }
        .info-value {
            font-size: 13.5px;
            color: #ffffff;
            font-weight: 600;
            word-break: break-word;
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 6px;
            line-height: 1.4;
        }
        .nickname-badge {
            width: 18px;
            height: 18px;
            object-fit: contain;
            flex-shrink: 0;
            filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.5));
        }

        /* Equipped Skills & Weapon Skins Section */
        .sub-label {
            font-size: 10px;
            font-weight: 700;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.9px;
            margin-top: 12px;
            margin-bottom: 8px;
        }
        .items-list-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 9px;
            margin-bottom: 10px;
        }
        .id-icon-card {
            background: radial-gradient(circle at center, #10151f 0%, #080a0e 100%);
            border: 1px solid var(--border-subtle);
            border-radius: 13px;
            padding: 10px;
            aspect-ratio: 1 / 1;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 7px;
            text-align: center;
            transition: all 0.22s ease;
        }
        .id-icon-card:hover {
            border-color: var(--border-hover);
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.45);
        }
        .id-icon-card img {
            width: 48px;
            height: 48px;
            object-fit: contain;
            border-radius: 8px;
            filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.6));
        }
        .empty-ids-note {
            background-color: var(--bg-card-inner);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 12px 14px;
            font-size: 12px;
            color: var(--text-muted);
            margin-bottom: 8px;
            text-align: center;
        }

        /* Banner and Avatar Section */
        .media-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            margin-bottom: 10px;
        }
        .media-card {
            background: radial-gradient(circle at center, #10151f 0%, #080a0e 100%);
            border: 1px solid var(--border-subtle);
            border-radius: 13px;
            padding: 12px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 8px;
            text-align: center;
            transition: all 0.22s ease;
        }
        .media-card:hover {
            border-color: var(--border-hover);
            transform: translateY(-2px);
        }
        .media-card img {
            max-width: 100%;
            width: 54px;
            height: 54px;
            object-fit: contain;
            border-radius: 8px;
            filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.55));
        }

        /* Bottom Chat Input Bar */
        .chat-input-bar {
            background: rgba(10, 12, 17, 0.85);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border-top: 1px solid var(--border-subtle);
            padding: 14px 16px;
            margin-bottom: 52px;
            flex-shrink: 0;
            box-shadow: 0 -8px 28px rgba(0, 0, 0, 0.45);
        }
        .search-box {
            display: flex;
            gap: 10px;
            max-width: 720px;
            width: 100%;
            margin: 0 auto;
        }
        .input-wrapper {
            flex: 1;
            display: flex;
            align-items: center;
            background-color: #0d1016;
            border: 1.5px solid #202531;
            border-radius: 14px;
            padding: 0 15px;
            height: 50px;
            transition: all 0.25s ease;
            box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.35);
        }
        .input-wrapper:focus-within {
            border-color: var(--accent);
            background-color: #10141c;
            box-shadow: 0 0 0 3px rgba(0, 255, 102, 0.1), inset 0 2px 6px rgba(0, 0, 0, 0.35);
        }
        .input-wrapper.locked-mode {
            border-color: rgba(255, 77, 79, 0.45);
        }
        .input-wrapper.locked-mode:focus-within {
            border-color: var(--accent);
        }
        .search-icon {
            color: #6b7280;
            font-size: 16px;
            margin-right: 11px;
            display: flex;
            align-items: center;
            transition: color 0.2s ease;
        }
        .input-wrapper:focus-within .search-icon {
            color: var(--accent);
        }
        .input-wrapper input {
            background: transparent;
            border: none;
            outline: none;
            color: #ffffff;
            font-size: 14.5px;
            font-weight: 600;
            letter-spacing: 0.6px;
            width: 100%;
        }
        .input-wrapper input::placeholder {
            color: #5c6577;
            font-weight: 500;
            letter-spacing: 0.8px;
        }
        .search-btn {
            background: linear-gradient(135deg, #1b212c 0%, #131720 100%);
            color: #ffffff;
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-radius: 14px;
            padding: 0 16px;
            height: 50px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
        }
        .search-btn:hover:not(:disabled) {
            background: linear-gradient(135deg, #222a38 0%, #181e29 100%);
            border-color: var(--border-hover);
            box-shadow: 0 0 18px rgba(0, 255, 102, 0.2);
            transform: translateY(-1px);
        }
        .search-btn:active:not(:disabled) {
            transform: scale(0.95);
        }
        .search-btn:disabled {
            opacity: 0.75;
            cursor: not-allowed;
        }
        .search-btn img {
            width: 22px;
            height: 22px;
            object-fit: contain;
        }

        /* Animations */
        @keyframes spinSlow {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }
        @keyframes messageSlideUp {
            from {
                opacity: 0;
                transform: translateY(12px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        @keyframes popSlideDown {
            from {
                opacity: 0;
                transform: translateY(-10px) scale(0.97);
            }
            to {
                opacity: 1;
                transform: translateY(0) scale(1);
            }
        }
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }

        @media (max-width: 480px) {
            .info-grid {
                gap: 8px;
            }
            .info-item {
                padding: 9px 11px;
            }
            .bot-bubble {
                padding: 14px;
            }
        }
    </style>
</head>
<body>

    <div class="header">
        <div class="header-text">
            <div class="header-brand-title"></div>
            <p></p>
        </div>
        <button type="button" class="history-btn" onclick="toggleHistoryPopover()" title="سجل الحسابات" aria-label="سجل الحسابات">
            <img src="https://images.icon-icons.com/1993/PNG/96/ago_clock_history_report_statistics_story_time_icon_123211.png" alt="History">
        </button>
    </div>

    <div class="history-backdrop" id="historyBackdrop" onclick="closeHistoryPopover()"></div>
    <div class="history-popover" id="historyPopover">
        <div class="history-popover-header">
            <span>LISTE 5 ACCOUNT</span>
            <span class="history-quota-timer" id="historyQuotaTimer">10/10 • 24:00:00</span>
        </div>
        <div class="history-list" id="historyList"></div>
    </div>

    <div class="chat-container" id="chatContainer">
        <div class="message-row welcome-right" id="welcomeRow">
            <div class="welcome-banner-small">
                <img src="https://images6.alphacoders.com/109/thumb-350-1091084.webp" alt="Bot Banner">
                <div class="welcome-banner-text">THE BOT INFO PLAYER FF</div>
                <div class="welcome-banner-subtext">مرحباً بك يا صديقي! 👋🎮

يُقدِّم لك هذا البوت خدمة جلب معلومات أي حساب في لعبة فري فاير (Free Fire) باستخدام معرّف الحساب (ID) فقط، وبشكل سريع وسهل.

✨ أبرز المميزات:
🔍 بحث فوري: استخراج معلومات الحساب عبر الـ ID فقط.
🔄 تحديثات مستمرة: سيتم إضافة تحسينات ومزايا جديدة للبوت باستمرار.
🎁 رصيد يومي مجاني: تحصل على 10 محاولات مجانية تتجدد كل 24 ساعة.

💡 طريقة الاستخدام: أرسل معرّف الحساب (ID) الخاص بك للبدء.</div>
            </div>
        </div>
    </div>

    <div class="chat-input-bar">
        <div class="search-box">
            <div class="input-wrapper" id="inputWrapper">
                <span class="search-icon">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="11" cy="11" r="8"></circle>
                        <line x1="21" y1="21" x2="16.65" x2="16.65"></line>
                    </svg>
                </span>
                <input type="text" inputmode="numeric" id="uidInput" placeholder="ID PLAYER FF">
            </div>
            <button class="search-btn" id="searchBtn" onclick="handleActionSubmit()" aria-label="Search">
                <img id="searchBtnIcon" src="https://images.icon-icons.com/5232/PNG/96/294060_paper-plane-icon.png" alt="Search">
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

        const HISTORY_STORAGE_KEY = 'info_ff_recent_accounts_v1';
        const QUOTA_STORAGE_KEY = 'info_ff_daily_quota_v1';
        const MAX_DAILY_ATTEMPTS = 10;
        const WINDOW_MS = 24 * 60 * 60 * 1000;
        const SEND_ICON_URL = 'https://images.icon-icons.com/5232/PNG/96/294060_paper-plane-icon.png';
        const LOCK_ICON_URL = 'https://images.icon-icons.com/2440/PNG/96/lock_icon_148524.png';

        let copyCounter = 0;

        function getQuotaState() {
            const now = Date.now();
            try {
                const raw = localStorage.getItem(QUOTA_STORAGE_KEY);
                const parsed = raw ? JSON.parse(raw) : null;
                if (!parsed || typeof parsed.resetAt !== 'number' || now >= parsed.resetAt) {
                    const fresh = { used: 0, limit: MAX_DAILY_ATTEMPTS, resetAt: now + WINDOW_MS };
                    localStorage.setItem(QUOTA_STORAGE_KEY, JSON.stringify(fresh));
                    return fresh;
                }
                const limit = Number(parsed.limit) > 0 ? Number(parsed.limit) : MAX_DAILY_ATTEMPTS;
                return {
                    used: Number(parsed.used) || 0,
                    limit: limit,
                    resetAt: parsed.resetAt
                };
            } catch (e) {
                return { used: 0, limit: MAX_DAILY_ATTEMPTS, resetAt: now + WINDOW_MS };
            }
        }

        function isQuotaExhausted() {
            const state = getQuotaState();
            return state.used >= state.limit;
        }

        function formatRemainingTime(remainingMs) {
            const totalSeconds = Math.max(0, Math.floor(remainingMs / 1000));
            const hours = Math.floor(totalSeconds / 3600);
            const minutes = Math.floor((totalSeconds % 3600) / 60);
            const seconds = totalSeconds % 60;
            const pad = n => String(n).padStart(2, '0');
            return `${pad(hours)}:${pad(minutes)}:${pad(seconds)}`;
        }

        function updateQuotaTimerDisplay() {
            const timerEl = document.getElementById('historyQuotaTimer');
            const state = getQuotaState();
            const remainingAttempts = Math.max(0, state.limit - state.used);
            if (timerEl) {
                const remainingTime = formatRemainingTime(state.resetAt - Date.now());
                timerEl.textContent = `${remainingAttempts}/${state.limit} • ${remainingTime}`;
            }
            updateSendButtonLockState();
        }

        function consumeQuotaAttempt() {
            const state = getQuotaState();
            const updated = {
                used: Math.min(state.limit, state.used + 1),
                limit: state.limit,
                resetAt: state.resetAt
            };
            try {
                localStorage.setItem(QUOTA_STORAGE_KEY, JSON.stringify(updated));
            } catch (e) {}
            updateSendButtonLockState();
            updateQuotaTimerDisplay();
            return updated;
        }

        function addBonusAttempts(bonusCount) {
            const state = getQuotaState();
            const updated = {
                used: 0,
                limit: Math.max(MAX_DAILY_ATTEMPTS, Number(bonusCount) || MAX_DAILY_ATTEMPTS),
                resetAt: state.resetAt
            };
            try {
                localStorage.setItem(QUOTA_STORAGE_KEY, JSON.stringify(updated));
            } catch (e) {}
            updateSendButtonLockState();
            updateQuotaTimerDisplay();
        }

        function updateSendButtonLockState() {
            const btn = document.getElementById('searchBtn');
            const icon = document.getElementById('searchBtnIcon');
            const input = document.getElementById('uidInput');
            const wrapper = document.getElementById('inputWrapper');
            if (!btn || !icon || !input || !wrapper) return;

            if (isQuotaExhausted()) {
                btn.disabled = false;
                icon.src = LOCK_ICON_URL;
                icon.alt = 'Locked';
                input.type = 'text';
                input.removeAttribute('inputmode');
                input.placeholder = 'REDEEM CODE';
                wrapper.classList.add('locked-mode');
            } else {
                btn.disabled = false;
                icon.src = SEND_ICON_URL;
                icon.alt = 'Search';
                input.type = 'text';
                input.setAttribute('inputmode', 'numeric');
                input.placeholder = 'ID PLAYER FF';
                wrapper.classList.remove('locked-mode');
            }
        }

        function getHistoryList() {
            try {
                const raw = localStorage.getItem(HISTORY_STORAGE_KEY);
                const parsed = raw ? JSON.parse(raw) : [];
                return Array.isArray(parsed) ? parsed.slice(0, 5) : [];
            } catch (e) {
                return [];
            }
        }

        function saveHistoryList(list) {
            try {
                localStorage.setItem(HISTORY_STORAGE_KEY, JSON.stringify(list.slice(0, 5)));
            } catch (e) {}
        }

        function addAccountToHistory(uid, nickname) {
            const cleanUid = String(uid || '').trim();
            if (!cleanUid) return;
            const cleanNick = nickname ? String(nickname) : '';
            let list = getHistoryList().filter(item => String(item.uid) !== cleanUid);
            list.unshift({ uid: cleanUid, nickname: cleanNick });
            list = list.slice(0, 5);
            saveHistoryList(list);
            renderHistoryPopover();
        }

        function deleteHistoryItem(uid) {
            const cleanUid = String(uid || '').trim();
            const list = getHistoryList().filter(item => String(item.uid) !== cleanUid);
            saveHistoryList(list);
            renderHistoryPopover();
        }

        function searchFromHistory(uid) {
            closeHistoryPopover();
            if (isQuotaExhausted()) {
                updateSendButtonLockState();
                return;
            }
            const cleanUid = String(uid || '').trim();
            if (!cleanUid) return;
            uidInputEl.value = toFancyDigits(cleanUid);
            searchPlayer();
        }

        function toggleHistoryPopover() {
            const popover = document.getElementById('historyPopover');
            const backdrop = document.getElementById('historyBackdrop');
            const isOpen = popover.classList.contains('open');
            if (isOpen) {
                closeHistoryPopover();
            } else {
                renderHistoryPopover();
                updateQuotaTimerDisplay();
                popover.classList.add('open');
                backdrop.classList.add('open');
            }
        }

        function closeHistoryPopover() {
            document.getElementById('historyPopover').classList.remove('open');
            document.getElementById('historyBackdrop').classList.remove('open');
        }

        function renderHistoryPopover() {
            const container = document.getElementById('historyList');
            const list = getHistoryList();

            if (!list.length) {
                container.innerHTML = `<div class="history-empty">لا توجد حسابات محفوظة</div>`;
                return;
            }

            container.innerHTML = list.map(item => {
                const safeUidAttr = escapeHtmlText(item.uid);
                const fancyUid = toFancyDigits(String(item.uid));
                const nickHtml = item.nickname
                    ? `<div class="history-item-nick">${escapeHtmlText(item.nickname)}</div>`
                    : '';
                return `
                    <div class="history-item">
                        <div class="history-item-info">
                            <div class="history-item-uid">${escapeHtmlText(fancyUid)}</div>
                            ${nickHtml}
                        </div>
                        <div class="history-item-actions">
                            <button type="button" class="history-action-btn" onclick="searchFromHistory('${safeUidAttr}')" title="بحث" aria-label="بحث">
                                <img src="https://images.icon-icons.com/5232/PNG/96/294060_paper-plane-icon.png" alt="Search">
                            </button>
                            <button type="button" class="history-action-btn" onclick="deleteHistoryItem('${safeUidAttr}')" title="حذف" aria-label="حذف">
                                <img src="https://images.icon-icons.com/1744/PNG/96/3643729-bin-delete-garbage-rubbish-trash-waste_113421.png" alt="Delete">
                            </button>
                        </div>
                    </div>
                `;
            }).join('');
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
            if (!isQuotaExhausted()) {
                const normalVal = toNormalDigits(this.value);
                this.value = toFancyDigits(normalVal);
            }
        });

        uidInputEl.addEventListener("keypress", function(event) {
            if (event.key === "Enter") {
                handleActionSubmit();
            }
        });

        function handleActionSubmit() {
            if (isQuotaExhausted()) {
                redeemCode();
            } else {
                searchPlayer();
            }
        }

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
                return languageMap[code].toUpperCase();
            }
            if (code.startsWith('LANGUAGE_')) {
                const suffix = code.replace('LANGUAGE_', '').toLowerCase();
                return (suffix.charAt(0).toUpperCase() + suffix.slice(1)).toUpperCase();
            }
            return String(rawLang).toUpperCase();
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

        function getNicknameBadgeUrl(data) {
            const under5Badge = "https://i.ibb.co/k20X79NP/image.png";
            const over5Badge = "https://cdn.jsdelivr.net/gh/0xme/ff-resources@main/pngs/300x300/FF_Icon_Celebrity.png";
            const rawCreateAt = data.createAt;

            if (rawCreateAt !== undefined && rawCreateAt !== null && String(rawCreateAt).trim() !== '') {
                let ts = Number(rawCreateAt);
                if (!Number.isNaN(ts) && ts > 0) {
                    if (ts > 1e12) ts = ts / 1000;
                    const fiveYearsInSeconds = 5 * 365.25 * 24 * 3600;
                    const ageInSeconds = (Date.now() / 1000) - ts;
                    return ageInSeconds >= fiveYearsInSeconds ? over5Badge : under5Badge;
                }
                const parsedDate = Date.parse(String(rawCreateAt));
                if (!Number.isNaN(parsedDate)) {
                    const fiveYearsInMs = 5 * 365.25 * 24 * 3600 * 1000;
                    return (Date.now() - parsedDate) >= fiveYearsInMs ? over5Badge : under5Badge;
                }
            }

            return under5Badge;
        }

        function formatFieldValue(field, data) {
            const raw = data[field];
            const valText = (raw !== undefined && raw !== null && raw !== '') ? raw : 'N/A';
            if (field === 'nickname' && valText !== 'N/A') {
                const badgeUrl = getNicknameBadgeUrl(data);
                return `<img src="${badgeUrl}" alt="Badge" class="nickname-badge"><span>${escapeHtmlText(valText)}</span>`;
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

        async function redeemCode() {
            const code = uidInputEl.value.trim();
            if (!code) return;

            uidInputEl.value = '';

            const welcomeRow = document.getElementById('welcomeRow');
            if (welcomeRow) {
                welcomeRow.remove();
            }

            const userMsgRow = document.createElement('div');
            userMsgRow.className = 'message-row user';
            userMsgRow.innerHTML = `
                <div class="user-bubble">
                    <span>${escapeHtmlText(code)}</span>
                </div>
            `;
            chatContainerEl.appendChild(userMsgRow);

            const botMsgRow = document.createElement('div');
            botMsgRow.className = 'message-row bot';
            botMsgRow.innerHTML = `
                <div class="bot-status-bubble">
                    <img src="https://images.icon-icons.com/390/PNG/96/clockwise-rotation_38553.png" alt="Loading" class="loading-img">
                    <div>
                        <div class="status-desc">REDEEM CODE</div>
                    </div>
                </div>
            `;
            chatContainerEl.appendChild(botMsgRow);
            scrollToBottom();

            try {
                const response = await fetch('/api/redeem', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ code: code })
                });
                const result = await response.json();

                if (!response.ok || !result.valid) {
                    botMsgRow.innerHTML = `
                        <div class="bot-status-bubble">
                            <div>
                                <div class="status-title error-text">Invalid Code</div>
                                <div class="status-desc">${escapeHtmlText(result.message || 'الكود غير صحيح أو تم استخدامه مسبقاً.')}</div>
                            </div>
                        </div>
                    `;
                    scrollToBottom();
                    return;
                }

                addBonusAttempts(result.attempts || MAX_DAILY_ATTEMPTS);
                botMsgRow.innerHTML = `
                    <div class="bot-status-bubble">
                        <div>
                            <div class="status-title success-text">Code Redeemed</div>
                            <div class="status-desc">${escapeHtmlText(result.message || 'تمت إضافة محاولات جديدة بنجاح.')}</div>
                        </div>
                    </div>
                `;
                scrollToBottom();
            } catch (err) {
                botMsgRow.innerHTML = `
                    <div class="bot-status-bubble">
                        <div>
                            <div class="status-title error-text">Connection Error</div>
                            <div class="status-desc">Failed to verify code.</div>
                        </div>
                    </div>
                `;
                scrollToBottom();
            }
        }

        async function searchPlayer() {
            if (isQuotaExhausted()) {
                updateSendButtonLockState();
                updateQuotaTimerDisplay();
                return;
            }

            const rawDisplayUid = uidInputEl.value.trim();
            const uid = toNormalDigits(rawDisplayUid);
            if (!uid) return;

            uidInputEl.value = '';
            consumeQuotaAttempt();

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

                addAccountToHistory(data.accountId || uid, data.nickname || '');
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

        renderHistoryPopover();
        updateQuotaTimerDisplay();
        setInterval(updateQuotaTimerDisplay, 1000);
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
    ensure_gift_files()
    return render_template_string(HTML_TEMPLATE)


@app.route('/api/redeem', methods=['POST'])
def redeem_gift_code():
    payload = request.get_json(silent=True) or {}
    code = str(payload.get('code', '')).strip().upper()
    if not code:
        return jsonify({'valid': False, 'message': 'يرجى إدخال الكود.'}), 400

    with gift_lock:
        available_codes = load_codes(GIFT_FILE_PATH)
        used_codes = load_codes(USED_GIFT_FILE_PATH)

        if code in used_codes:
            return jsonify({'valid': False, 'message': 'تم استخدام هذا الكود مسبقاً.'}), 400

        if code not in available_codes:
            return jsonify({'valid': False, 'message': 'الكود غير موجود في ملف gift.txt.'}), 404

        available_codes.remove(code)
        save_remaining_codes(available_codes)
        mark_code_as_used(code)

    return jsonify({
        'valid': True,
        'attempts': BONUS_ATTEMPTS_PER_CODE,
        'message': f'تم تفعيل الكود بنجاح وإضافة {BONUS_ATTEMPTS_PER_CODE} محاولات.'
    })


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
            'equipedSkills', 'weaponSkinShows',
            'createAt', 'createdAt', 'create_time', 'accountCreateTime'
        ]

        extracted = {}
        for key in keys:
            extracted[key] = find_value(raw_data, key)

        if not extracted.get('createAt'):
            extracted['createAt'] = (
                extracted.get('createdAt')
                or extracted.get('create_time')
                or extracted.get('accountCreateTime')
            )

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
    ensure_gift_files()
    app.run(host='127.0.0.1', port=5000, debug=False)

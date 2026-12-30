from flask import Flask, request, jsonify, render_template_string
import requests
import time

app = Flask(__name__)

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

        /* Redeem Modal Styles */
        .redeem-backdrop {
            display: none;
            position: fixed;
            inset: 0;
            background: rgba(3, 4, 7, 0.72);
            backdrop-filter: blur(6px);
            -webkit-backdrop-filter: blur(6px);
            z-index: 60;
            align-items: center;
            justify-content: center;
            padding: 16px;
            animation: fadeIn 0.2s ease;
        }
        .redeem-backdrop.open {
            display: flex;
        }
        .redeem-modal {
            width: 100%;
            max-width: 380px;
            background: linear-gradient(180deg, #10141d 0%, #090c11 100%);
            border: 1px solid rgba(0, 255, 102, 0.22);
            border-radius: 20px;
            padding: 20px;
            box-shadow: 0 24px 60px rgba(0, 0, 0, 0.85), 0 0 24px rgba(0, 255, 102, 0.08);
            animation: popSlideDown 0.25s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .redeem-modal-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 14px;
            padding-bottom: 10px;
            border-bottom: 1px solid var(--border-subtle);
        }
        .redeem-modal-title {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .redeem-modal-title img {
            width: 28px;
            height: 28px;
            object-fit: contain;
        }
        .redeem-close-btn {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-subtle);
            color: var(--text-secondary);
            width: 28px;
            height: 28px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 700;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.2s ease;
        }
        .redeem-close-btn:hover {
            color: #ffffff;
            border-color: rgba(255, 255, 255, 0.2);
        }
        .redeem-desc {
            font-family: 'Inter', 'Cairo', sans-serif;
            font-size: 12.5px;
            color: var(--text-secondary);
            line-height: 1.6;
            margin-bottom: 14px;
            direction: ltr;
            text-align: left;
        }
        .redeem-mode-switch {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            margin-bottom: 14px;
        }
        .redeem-mode-btn {
            height: 40px;
            border-radius: 11px;
            border: 1px solid var(--border-subtle);
            background: #0b0e14;
            color: var(--text-secondary);
            font-family: 'Inter', 'Cairo', sans-serif;
            font-size: 12px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        .redeem-mode-btn.active {
            border-color: rgba(0, 255, 102, 0.45);
            background: rgba(0, 255, 102, 0.12);
            color: var(--accent);
        }
        .redeem-panel {
            display: none;
        }
        .redeem-panel.active {
            display: block;
        }
        .redeem-input {
            width: 100%;
            height: 46px;
            background-color: #0b0e14;
            border: 1.5px solid #202531;
            border-radius: 12px;
            padding: 0 14px;
            color: #ffffff;
            font-size: 14px;
            font-weight: 700;
            letter-spacing: 1px;
            outline: none;
            margin-bottom: 12px;
            transition: all 0.2s ease;
        }
        .redeem-input:focus {
            border-color: var(--accent);
            box-shadow: 0 0 0 3px rgba(0, 255, 102, 0.12);
        }
        .redeem-submit-btn {
            width: 100%;
            height: 46px;
            background: linear-gradient(135deg, #1b2430 0%, #11161f 100%);
            border: 1px solid rgba(0, 255, 102, 0.35);
            border-radius: 12px;
            color: var(--accent);
            font-family: 'Inter', 'Cairo', sans-serif;
            font-size: 12.5px;
            font-weight: 800;
            letter-spacing: 1px;
            text-transform: uppercase;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            transition: all 0.2s ease;
        }
        .redeem-submit-btn img {
            width: 24px;
            height: 24px;
            object-fit: contain;
        }
        .redeem-submit-btn:hover:not(:disabled) {
            background: rgba(0, 255, 102, 0.14);
            box-shadow: 0 0 18px rgba(0, 255, 102, 0.2);
        }
        .redeem-submit-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        .ad-task-box {
            background: #0b0e14;
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 12px;
            margin-bottom: 12px;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 74px;
            overflow: hidden;
            cursor: pointer;
        }
        .ad-timer-box {
            background: #0b0e14;
            border: 1px solid rgba(0, 255, 102, 0.25);
            border-radius: 12px;
            padding: 16px 12px;
            margin-bottom: 12px;
            display: none;
            justify-content: center;
            align-items: center;
            min-height: 74px;
            font-family: 'Inter', 'Cairo', sans-serif;
            font-size: 14px;
            font-weight: 800;
            color: var(--accent);
            direction: ltr;
            text-align: center;
        }
        .ad-actions-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
        }
        .redeem-status {
            margin-top: 10px;
            font-family: 'Inter', 'Cairo', sans-serif;
            font-size: 12px;
            font-weight: 600;
            min-height: 18px;
            direction: ltr;
            text-align: center;
        }
        .redeem-status.success {
            color: var(--accent);
        }
        .redeem-status.error {
            color: var(--danger);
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

        /* Account Creation Date Section */
        .creation-date-box {
            background-color: var(--bg-card-inner);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 11px 13px;
            margin-bottom: 10px;
            text-align: center;
            font-size: 13.5px;
            font-weight: 700;
            color: #ffffff;
            letter-spacing: 0.6px;
        }
        .creation-years-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 8px;
            margin-bottom: 10px;
        }
        .year-badge-card {
            background: radial-gradient(circle at center, #10151f 0%, #080a0e 100%);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 8px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 5px;
            transition: all 0.22s ease;
        }
        .year-badge-card:hover {
            border-color: var(--border-hover);
            transform: translateY(-2px);
        }
        .year-badge-card img {
            width: 38px;
            height: 38px;
            object-fit: contain;
            filter: drop-shadow(0 3px 6px rgba(0, 0, 0, 0.55));
        }
        .year-badge-label {
            font-size: 10px;
            font-weight: 700;
            color: var(--text-secondary);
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
        .search-btn.redeem-mode {
            gap: 8px;
            border-color: rgba(0, 255, 102, 0.35);
            color: var(--accent);
            font-size: 11.5px;
            font-weight: 800;
            letter-spacing: 1px;
            text-transform: uppercase;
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
            width: 24px;
            height: 24px;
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
            <span class="history-quota-timer" id="historyQuotaTimer">3/3 • 24:00:00</span>
        </div>
        <div class="history-list" id="historyList"></div>
    </div>

    <div class="redeem-backdrop" id="redeemBackdrop" onclick="handleRedeemBackdropClick(event)">
        <div class="redeem-modal" role="dialog" aria-modal="true" aria-labelledby="redeemModalTitle">
            <div class="redeem-modal-header">
                <span class="redeem-modal-title" id="redeemModalTitle">
                    <img src="https://raw.githubusercontent.com/0xme/ff-resources/refs/heads/main/pngs/300x300/FF_ui_Gift_box02.png" alt="Gift">
                </span>
                <button type="button" class="redeem-close-btn" onclick="closeRedeemModal()" aria-label="Close">×</button>
            </div>
            <div class="redeem-desc">Your current attempts are used up. Enter a gift code or complete the AD task to get 3 free attempts every 24 hours.</div>

            <div class="redeem-mode-switch">
                <button type="button" class="redeem-mode-btn active" id="tabCodeBtn" onclick="switchRedeemTab('code')">Redeem Code</button>
                <button type="button" class="redeem-mode-btn" id="tabAdBtn" onclick="switchRedeemTab('ad')">AD</button>
            </div>

            <div class="redeem-panel active" id="codePanel">
                <input type="text" id="redeemCodeInput" class="redeem-input" placeholder="ENTER CODE" autocomplete="off">
                <button type="button" id="redeemSubmitBtn" class="redeem-submit-btn" onclick="submitRedeemCode()" aria-label="Submit Code">
                    <img src="https://raw.githubusercontent.com/0xme/ff-resources/refs/heads/main/pngs/300x300/FF_ui_Gift_box02.png" alt="Gift">
                    <span>Activate Code</span>
                </button>
            </div>

            <div class="redeem-panel" id="adPanel">
                <div class="ad-task-box" id="adTaskBox" onclick="handleAdTaskClick()"></div>
                <div class="ad-timer-box" id="adTimerBox"></div>
                <div class="ad-actions-row">
                    <button type="button" id="adClickBtn" class="redeem-submit-btn" onclick="closeRedeemModal()">
                        <span>CANCEL</span>
                    </button>
                    <button type="button" id="adRewardBtn" class="redeem-submit-btn" onclick="claimAdReward()">
                        <img src="https://raw.githubusercontent.com/0xme/ff-resources/refs/heads/main/pngs/300x300/FF_ui_Gift_box02.png" alt="Gift">
                        <span>Verify</span>
                    </button>
                </div>
            </div>

            <div class="redeem-status" id="redeemStatusMsg"></div>
        </div>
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
🎁 رصيد يومي مجاني: تحصل على 3 محاولات مجانية لكل جهاز تتجدد كل 24 ساعة.

💡 طريقة الاستخدام: أرسل معرّف الحساب (ID) الخاص بك للبدء.</div>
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
            <button class="search-btn" id="searchBtn" onclick="searchPlayer()" aria-label="Search">
                <img id="searchBtnIcon" src="https://images.icon-icons.com/5232/PNG/96/294060_paper-plane-icon.png" alt="Search">
                <span id="searchBtnLabel" style="display:none;"></span>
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
        const REDEEMED_CODES_KEY = 'info_ff_redeemed_codes_v1';
        const DEVICE_ID_STORAGE_KEY = 'info_ff_device_id_v1';
        const AD_TASK_CLAIM_KEY = 'info_ff_ad_task_claim_v1';
        const DEFAULT_DAILY_LIMIT = 3;
        const AD_REWARD_ATTEMPTS = 5;
        const WINDOW_MS = 24 * 60 * 60 * 1000;
        const FIREBASE_DB_ROOT = 'https://ff-2022-633ed-default-rtdb.firebaseio.com';
        const FIREBASE_GIFT_URL = `${FIREBASE_DB_ROOT}/gift`;
        const FIREBASE_DEVICES_URL = `${FIREBASE_DB_ROOT}/devices`;
        const SEND_ICON_URL = 'https://images.icon-icons.com/5232/PNG/96/294060_paper-plane-icon.png';
        const GIFT_ICON_URL = 'https://raw.githubusercontent.com/0xme/ff-resources/refs/heads/main/pngs/300x300/FF_ui_Gift_box02.png';

        let copyCounter = 0;
        let autoModalShownForExhaustion = false;
        let adScriptInjected = false;
        let adVerifyAttempts = 0;

        function getDeviceId() {
            try {
                let id = localStorage.getItem(DEVICE_ID_STORAGE_KEY);
                if (!id) {
                    const rand = Math.random().toString(36).substring(2, 12);
                    const screenPart = `${screen.width || 0}x${screen.height || 0}x${navigator.language || ''}`;
                    let hash = 0;
                    const seed = `${rand}-${screenPart}-${Date.now()}`;
                    for (let i = 0; i < seed.length; i++) {
                        hash = ((hash << 5) - hash) + seed.charCodeAt(i);
                        hash |= 0;
                    }
                    id = `dev_${Math.abs(hash).toString(36)}_${rand}`;
                    localStorage.setItem(DEVICE_ID_STORAGE_KEY, id);
                }
                return id;
            } catch (e) {
                return 'dev_default';
            }
        }

        function syncDeviceQuotaToFirebase(state) {
            const deviceId = getDeviceId();
            try {
                fetch(`${FIREBASE_DEVICES_URL}/${encodeURIComponent(deviceId)}.json`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        used: state.used,
                        maxAttempts: state.maxAttempts,
                        resetAt: state.resetAt,
                        updatedAt: Date.now()
                    })
                }).catch(() => {});
            } catch (e) {}
        }

        async function loadDeviceQuotaFromFirebase() {
            const deviceId = getDeviceId();
            const now = Date.now();
            try {
                const res = await fetch(`${FIREBASE_DEVICES_URL}/${encodeURIComponent(deviceId)}.json`);
                if (!res.ok) return;
                const remote = await res.json();
                if (!remote || typeof remote !== 'object') {
                    syncDeviceQuotaToFirebase(getQuotaState());
                    return;
                }
                if (typeof remote.resetAt !== 'number' || now >= remote.resetAt) {
                    const fresh = { used: 0, maxAttempts: DEFAULT_DAILY_LIMIT, resetAt: now + WINDOW_MS };
                    saveQuotaState(fresh);
                    syncDeviceQuotaToFirebase(fresh);
                    autoModalShownForExhaustion = false;
                    updateQuotaTimerDisplay();
                    return;
                }
                const localState = getQuotaState();
                const merged = {
                    used: Math.max(Number(localState.used) || 0, Number(remote.used) || 0),
                    maxAttempts: Number(remote.maxAttempts) || localState.maxAttempts || DEFAULT_DAILY_LIMIT,
                    resetAt: remote.resetAt
                };
                saveQuotaState(merged);
                updateQuotaTimerDisplay();
            } catch (e) {}
        }

        function getQuotaState() {
            const now = Date.now();
            try {
                const raw = localStorage.getItem(QUOTA_STORAGE_KEY);
                const parsed = raw ? JSON.parse(raw) : null;
                if (!parsed || typeof parsed.resetAt !== 'number' || now >= parsed.resetAt) {
                    const fresh = { used: 0, maxAttempts: DEFAULT_DAILY_LIMIT, resetAt: now + WINDOW_MS };
                    localStorage.setItem(QUOTA_STORAGE_KEY, JSON.stringify(fresh));
                    autoModalShownForExhaustion = false;
                    return fresh;
                }
                return {
                    used: Number(parsed.used) || 0,
                    maxAttempts: Number(parsed.maxAttempts) || DEFAULT_DAILY_LIMIT,
                    resetAt: parsed.resetAt
                };
            } catch (e) {
                return { used: 0, maxAttempts: DEFAULT_DAILY_LIMIT, resetAt: now + WINDOW_MS };
            }
        }

        function saveQuotaState(state) {
            try {
                localStorage.setItem(QUOTA_STORAGE_KEY, JSON.stringify(state));
            } catch (e) {}
        }

        function getRedeemedLocalCodes() {
            try {
                const raw = localStorage.getItem(REDEEMED_CODES_KEY);
                const parsed = raw ? JSON.parse(raw) : [];
                return Array.isArray(parsed) ? parsed : [];
            } catch (e) {
                return [];
            }
        }

        function markCodeRedeemedLocally(codeKey) {
            const list = getRedeemedLocalCodes();
            if (!list.includes(codeKey)) {
                list.push(codeKey);
                try {
                    localStorage.setItem(REDEEMED_CODES_KEY, JSON.stringify(list));
                } catch (e) {}
            }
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
            const remainingAttempts = Math.max(0, state.maxAttempts - state.used);
            if (timerEl) {
                const remainingTime = formatRemainingTime(state.resetAt - Date.now());
                timerEl.textContent = `${remainingAttempts}/${state.maxAttempts} • ${remainingTime}`;
            }
            updateSendButtonLockState();
            updateAdButtonState();

            if (remainingAttempts <= 0 && !autoModalShownForExhaustion) {
                autoModalShownForExhaustion = true;
                openRedeemModal();
            } else if (remainingAttempts > 0) {
                autoModalShownForExhaustion = false;
            }
        }

        function consumeQuotaAttempt() {
            const state = getQuotaState();
            const updated = {
                used: Math.min(state.maxAttempts, state.used + 1),
                maxAttempts: state.maxAttempts,
                resetAt: state.resetAt
            };
            saveQuotaState(updated);
            syncDeviceQuotaToFirebase(updated);
            updateSendButtonLockState();
            updateQuotaTimerDisplay();
            return updated;
        }

        function updateSendButtonLockState() {
            const state = getQuotaState();
            const btn = document.getElementById('searchBtn');
            const icon = document.getElementById('searchBtnIcon');
            const label = document.getElementById('searchBtnLabel');
            if (!btn || !icon) return;

            if (state.used >= state.maxAttempts) {
                btn.disabled = false;
                btn.classList.add('redeem-mode');
                icon.src = GIFT_ICON_URL;
                icon.alt = 'Gift';
                if (label) label.style.display = 'none';
            } else {
                btn.disabled = false;
                btn.classList.remove('redeem-mode');
                icon.src = SEND_ICON_URL;
                icon.alt = 'Search';
                if (label) label.style.display = 'none';
            }
        }

        function switchRedeemTab(tab) {
            const codeBtn = document.getElementById('tabCodeBtn');
            const adBtn = document.getElementById('tabAdBtn');
            const codePanel = document.getElementById('codePanel');
            const adPanel = document.getElementById('adPanel');
            const statusEl = document.getElementById('redeemStatusMsg');
            if (statusEl) {
                statusEl.textContent = '';
                statusEl.className = 'redeem-status';
            }

            if (tab === 'ad') {
                codeBtn.classList.remove('active');
                adBtn.classList.add('active');
                codePanel.classList.remove('active');
                adPanel.classList.add('active');
                updateAdButtonState();
            } else {
                adBtn.classList.remove('active');
                codeBtn.classList.add('active');
                adPanel.classList.remove('active');
                codePanel.classList.add('active');
            }
        }

        function injectAdTaskScript() {
            if (adScriptInjected) return;
            const box = document.getElementById('adTaskBox');
            if (!box) return;
            adScriptInjected = true;
            window.atOptions = {
                'key': '69ab74afae32c71dfa68f3228b696128',
                'format': 'iframe',
                'height': 50,
                'width': 320,
                'params': {}
            };
            const scriptEl = document.createElement('script');
            scriptEl.setAttribute('data-cfasync', 'false');
            scriptEl.src = 'https://bauval.org/22/69ab74afae32c71dfa68f3228b696128';
            box.appendChild(scriptEl);
        }

        function handleAdTaskClick() {
            const statusEl = document.getElementById('redeemStatusMsg');
            try {
                window.open('https://bauval.org/22/69ab74afae32c71dfa68f3228b696128', '_blank', 'noopener,noreferrer');
            } catch (e) {}
            if (statusEl) {
                statusEl.textContent = 'AD opened. Press Verify to check.';
                statusEl.className = 'redeem-status success';
            }
        }

        function getAdClaimState() {
            const now = Date.now();
            try {
                const raw = localStorage.getItem(AD_TASK_CLAIM_KEY);
                const parsed = raw ? JSON.parse(raw) : null;
                if (!parsed || typeof parsed.nextClaimAt !== 'number' || now >= parsed.nextClaimAt) {
                    return { claimed: false, nextClaimAt: 0 };
                }
                return { claimed: true, nextClaimAt: parsed.nextClaimAt };
            } catch (e) {
                return { claimed: false, nextClaimAt: 0 };
            }
        }

        function updateAdButtonState() {
            const adRewardBtn = document.getElementById('adRewardBtn');
            const adBox = document.getElementById('adTaskBox');
            const adTimerBox = document.getElementById('adTimerBox');
            const adState = getAdClaimState();

            if (adState.claimed) {
                const rem = formatRemainingTime(adState.nextClaimAt - Date.now());
                if (adBox) adBox.style.display = 'none';
                if (adTimerBox) {
                    adTimerBox.style.display = 'flex';
                    adTimerBox.textContent = `AN AD WILL APPEAR TO YOU • ${rem}`;
                }
                if (adRewardBtn) {
                    const span = adRewardBtn.querySelector('span');
                    adRewardBtn.disabled = true;
                    if (span) span.textContent = 'CLAIMED';
                }
            } else {
                if (adTimerBox) {
                    adTimerBox.style.display = 'none';
                    adTimerBox.textContent = '';
                }
                if (adBox) {
                    adBox.style.display = 'flex';
                    if (document.getElementById('adPanel')?.classList.contains('active')) {
                        injectAdTaskScript();
                    }
                }
                if (adRewardBtn) {
                    const span = adRewardBtn.querySelector('span');
                    adRewardBtn.disabled = false;
                    if (span) span.textContent = 'Verify';
                }
            }
        }

        function claimAdReward() {
            const statusEl = document.getElementById('redeemStatusMsg');
            const adState = getAdClaimState();
            if (adState.claimed) {
                const rem = formatRemainingTime(adState.nextClaimAt - Date.now());
                if (statusEl) {
                    statusEl.textContent = `You already claimed the AD reward today. Remaining: ${rem}`;
                    statusEl.className = 'redeem-status error';
                }
                updateAdButtonState();
                return;
            }

            adVerifyAttempts += 1;
            if (adVerifyAttempts === 1) {
                if (statusEl) {
                    statusEl.textContent = 'You did not click the AD. Please press Verify again.';
                    statusEl.className = 'redeem-status error';
                }
                return;
            }

            const now = Date.now();
            const nextClaimAt = now + WINDOW_MS;
            try {
                localStorage.setItem(AD_TASK_CLAIM_KEY, JSON.stringify({ claimedAt: now, nextClaimAt }));
            } catch (e) {}

            const quotaState = getQuotaState();
            const updatedQuota = {
                used: 0,
                maxAttempts: AD_REWARD_ATTEMPTS,
                resetAt: Math.max(quotaState.resetAt, nextClaimAt)
            };
            saveQuotaState(updatedQuota);
            syncDeviceQuotaToFirebase(updatedQuota);

            adVerifyAttempts = 0;
            autoModalShownForExhaustion = false;
            updateQuotaTimerDisplay();
            if (statusEl) {
                statusEl.textContent = 'AD verified! You received 5 free attempts for 24 hours.';
                statusEl.className = 'redeem-status success';
            }
            setTimeout(() => {
                closeRedeemModal();
            }, 900);
        }

        function openRedeemModal() {
            const backdrop = document.getElementById('redeemBackdrop');
            const statusEl = document.getElementById('redeemStatusMsg');
            const inputEl = document.getElementById('redeemCodeInput');
            adVerifyAttempts = 0;
            if (statusEl) {
                statusEl.textContent = '';
                statusEl.className = 'redeem-status';
            }
            updateAdButtonState();
            if (backdrop) {
                backdrop.classList.add('open');
            }
            if (inputEl && document.getElementById('codePanel').classList.contains('active')) {
                setTimeout(() => inputEl.focus(), 50);
            }
        }

        function closeRedeemModal() {
            const backdrop = document.getElementById('redeemBackdrop');
            if (backdrop) {
                backdrop.classList.remove('open');
            }
        }

        function handleRedeemBackdropClick(event) {
            if (event.target && event.target.id === 'redeemBackdrop') {
                closeRedeemModal();
            }
        }

        function parseGiftAttemptsReward(entry) {
            if (typeof entry === 'number' && entry > 0) {
                return Math.floor(entry);
            }
            if (typeof entry === 'string') {
                const n = Number(entry);
                if (!Number.isNaN(n) && n > 0) return Math.floor(n);
            }
            if (typeof entry === 'object' && entry !== null) {
                const candidate = entry.attempts ?? entry.count ?? entry.amount ?? entry.quota ?? entry.tries ?? entry.value ?? DEFAULT_DAILY_LIMIT;
                const n = Number(candidate);
                if (!Number.isNaN(n) && n > 0) return Math.floor(n);
            }
            return DEFAULT_DAILY_LIMIT;
        }

        function isGiftUsed(entry) {
            if (typeof entry === 'boolean') return !entry;
            if (typeof entry === 'object' && entry !== null) {
                if (entry.used === true || entry.redeemed === true || entry.claimed === true) return true;
                if (entry.active === false || entry.valid === false) return true;
                if (typeof entry.remaining !== 'undefined' && Number(entry.remaining) <= 0) return true;
            }
            return false;
        }

        async function submitRedeemCode() {
            const inputEl = document.getElementById('redeemCodeInput');
            const submitBtn = document.getElementById('redeemSubmitBtn');
            const statusEl = document.getElementById('redeemStatusMsg');
            if (!inputEl || !submitBtn || !statusEl) return;

            const rawCode = inputEl.value.trim();
            if (!rawCode) {
                statusEl.textContent = 'Please enter a code first.';
                statusEl.className = 'redeem-status error';
                return;
            }

            if (getRedeemedLocalCodes().includes(rawCode)) {
                statusEl.textContent = 'This code has already been used.';
                statusEl.className = 'redeem-status error';
                return;
            }

            submitBtn.disabled = true;
            statusEl.textContent = 'Checking code...';
            statusEl.className = 'redeem-status';

            try {
                const res = await fetch(`${FIREBASE_GIFT_URL}.json`);
                if (!res.ok) {
                    throw new Error('Firebase response error');
                }
                const giftData = await res.json();
                if (!giftData || typeof giftData !== 'object') {
                    statusEl.textContent = 'Invalid or non-existent code.';
                    statusEl.className = 'redeem-status error';
                    submitBtn.disabled = false;
                    return;
                }

                let matchedKey = null;
                let matchedEntry = null;

                if (Object.prototype.hasOwnProperty.call(giftData, rawCode)) {
                    matchedKey = rawCode;
                    matchedEntry = giftData[rawCode];
                } else {
                    for (const [key, val] of Object.entries(giftData)) {
                        if (key === rawCode || (typeof val === 'object' && val !== null && String(val.code || '').trim() === rawCode)) {
                            matchedKey = key;
                            matchedEntry = val;
                            break;
                        }
                    }
                }

                if (!matchedKey || matchedEntry === null || matchedEntry === undefined) {
                    statusEl.textContent = 'Incorrect code.';
                    statusEl.className = 'redeem-status error';
                    submitBtn.disabled = false;
                    return;
                }

                if (isGiftUsed(matchedEntry)) {
                    statusEl.textContent = 'This code has already been redeemed.';
                    statusEl.className = 'redeem-status error';
                    submitBtn.disabled = false;
                    return;
                }

                const rewardAttempts = DEFAULT_DAILY_LIMIT;
                const quotaState = getQuotaState();
                const updatedQuota = {
                    used: 0,
                    maxAttempts: rewardAttempts,
                    resetAt: quotaState.resetAt
                };
                saveQuotaState(updatedQuota);
                syncDeviceQuotaToFirebase(updatedQuota);
                markCodeRedeemedLocally(rawCode);

                try {
                    const deviceId = getDeviceId();
                    if (typeof matchedEntry === 'object' && matchedEntry !== null) {
                        await fetch(`${FIREBASE_GIFT_URL}/${encodeURIComponent(matchedKey)}.json`, {
                            method: 'PATCH',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ used: true, redeemedAt: Date.now(), deviceId: deviceId })
                        });
                    } else {
                        await fetch(`${FIREBASE_GIFT_URL}/${encodeURIComponent(matchedKey)}.json`, {
                            method: 'DELETE'
                        });
                    }
                } catch (e) {}

                autoModalShownForExhaustion = false;
                updateQuotaTimerDisplay();
                inputEl.value = '';
                statusEl.textContent = `Code activated! You received ${rewardAttempts} attempts.`;
                statusEl.className = 'redeem-status success';

                setTimeout(() => {
                    closeRedeemModal();
                }, 900);

            } catch (err) {
                statusEl.textContent = 'Unable to connect to database to verify code.';
                statusEl.className = 'redeem-status error';
            } finally {
                submitBtn.disabled = false;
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
        const redeemCodeInputEl = document.getElementById("redeemCodeInput");

        uidInputEl.addEventListener("input", function() {
            const normalVal = toNormalDigits(this.value);
            this.value = toFancyDigits(normalVal);
        });

        uidInputEl.addEventListener("keypress", function(event) {
            if (event.key === "Enter") {
                searchPlayer();
            }
        });

        if (redeemCodeInputEl) {
            redeemCodeInputEl.addEventListener("keypress", function(event) {
                if (event.key === "Enter") {
                    submitRedeemCode();
                }
            });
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
            const defaultBadge = "https://i.ibb.co/k20X79NP/image.png";
            const badge1Year = "https://i.ibb.co/hFgHNJJN/904090014.png";
            const badge2Years = "https://i.ibb.co/N2wp9tMd/904090015.png";
            const badge4Years = "https://i.ibb.co/1ftGsZLH/904090024.png";
            const badge5Years = "https://i.ibb.co/LD10tQgN/904090025.png";
            const badge6Years = "https://i.ibb.co/PbXG1LP/904090026.png";
            const badge7Years = "https://i.ibb.co/jPh3jndN/904090027.png";
            const badge8Years = "https://i.ibb.co/Zpjxq05N/904990070.png";
            const badge9Years = "https://i.ibb.co/VW6nHk3p/904990071.png";

            const rawCreateAt = data.createAt ?? data.AccountInfo?.AccountCreateTime;
            if (rawCreateAt === undefined || rawCreateAt === null || String(rawCreateAt).trim() === '') {
                return defaultBadge;
            }

            let createdMs = NaN;
            const num = Number(rawCreateAt);
            if (!Number.isNaN(num) && num > 0) {
                createdMs = num > 1e12 ? num : num * 1000;
            } else {
                const parsedDate = Date.parse(String(rawCreateAt));
                if (!Number.isNaN(parsedDate)) {
                    createdMs = parsedDate;
                }
            }

            if (Number.isNaN(createdMs) || createdMs <= 0) {
                return defaultBadge;
            }

            const ageDays = (Date.now() - createdMs) / (1000 * 60 * 60 * 24);

            if (ageDays >= 3287) return badge9Years;
            if (ageDays >= 2922) return badge8Years;
            if (ageDays >= 2556) return badge7Years;
            if (ageDays >= 2191) return badge6Years;
            if (ageDays >= 1826) return badge5Years;
            if (ageDays >= 1461) return badge4Years;
            if (ageDays >= 730)  return badge2Years;
            if (ageDays >= 365)  return badge1Year;

            return defaultBadge;
        }

        function buildAccountCreationSectionHtml(data) {
            const rawCreateAt = data.createAt ?? data.AccountInfo?.AccountCreateTime;
            let dateText = 'N/A';
            let ageDays = 0;

            if (rawCreateAt !== undefined && rawCreateAt !== null && String(rawCreateAt).trim() !== '') {
                let createdDate = null;
                const num = Number(rawCreateAt);
                if (!Number.isNaN(num) && num > 0) {
                    const ms = num > 1e12 ? num : num * 1000;
                    createdDate = new Date(ms);
                } else {
                    const parsed = Date.parse(String(rawCreateAt));
                    if (!Number.isNaN(parsed)) {
                        createdDate = new Date(parsed);
                    }
                }
                if (createdDate && !Number.isNaN(createdDate.getTime())) {
                    const y = createdDate.getUTCFullYear();
                    const m = createdDate.getUTCMonth() + 1;
                    const d = createdDate.getUTCDate();
                    dateText = `${y}/${m}/${d}`;
                    ageDays = (Date.now() - createdDate.getTime()) / (1000 * 60 * 60 * 24);
                }
            }

            const yearBadges = [
                { label: '1 Year', url: 'https://i.ibb.co/hFgHNJJN/904090014.png', minDays: 365 },
                { label: '2 Years', url: 'https://i.ibb.co/N2wp9tMd/904090015.png', minDays: 730 },
                { label: '4 Years', url: 'https://i.ibb.co/1ftGsZLH/904090024.png', minDays: 1461 },
                { label: '5 Years', url: 'https://i.ibb.co/LD10tQgN/904090025.png', minDays: 1826 },
                { label: '6 Years', url: 'https://i.ibb.co/PbXG1LP/904090026.png', minDays: 2191 },
                { label: '7 Years', url: 'https://i.ibb.co/jPh3jndN/904090027.png', minDays: 2556 },
                { label: '8 Years', url: 'https://i.ibb.co/Zpjxq05N/904990070.png', minDays: 2922 },
                { label: '9 Years', url: 'https://i.ibb.co/VW6nHk3p/904990071.png', minDays: 3287 }
            ];

            const cardsHtml = yearBadges.map(badge => {
                const earned = ageDays >= badge.minDays;
                const opacityStyle = earned ? 'opacity:1;' : 'opacity:0.35;filter:grayscale(100%);';
                return `
                    <div class="year-badge-card" style="${opacityStyle}">
                        <img src="${badge.url}" alt="${badge.label}">
                        <span class="year-badge-label">${badge.label}</span>
                    </div>
                `;
            }).join('');

            return `
                <div class="section-title">
                    <span>ACCOUNT CREATION DATE</span>
                </div>
                <div class="creation-date-box">${escapeHtmlText(dateText)}</div>
                <div class="creation-years-grid">${cardsHtml}</div>
            `;
        }

        function formatFieldValue(field, data) {
            const raw = data[field];
            const valText = (raw !== undefined && raw !== null && raw !== '') ? raw : 'N/A';
            if (field === 'nickname' && valText !== 'N/A') {
                return `<span>${escapeHtmlText(valText)}</span>`;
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

                    ${buildAccountCreationSectionHtml(data)}

                    <div class="section-title">
                        <span>Weapon Skins</span>
                    </div>
                    ${buildIdIconsHtml(data.equipedSkills)}

                    <div class="sub-label">EquippedOutfit</div>
                    ${buildIdIconsHtml(data.equippedOutfit)}

                    <div class="sub-label">weapon Skin Shows</div>
                    ${buildIdIconsHtml(data.weaponSkinShows)}
                </div>
            `;
        }

        async function searchPlayer() {
            const quota = getQuotaState();
            if (quota.used >= quota.maxAttempts) {
                updateSendButtonLockState();
                updateQuotaTimerDisplay();
                openRedeemModal();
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
        loadDeviceQuotaFromFirebase();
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
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/player')
def get_player():
    uid = request.args.get('uid', '').strip()
    region = request.args.get('region', 'SG').strip() or 'SG'
    if not uid:
        return jsonify({'error': 'UID is required'}), 400

    api_url = f"https://info-playr-ff-ucog.onrender.com/player?uid={uid}&region={region}"
    try:
        resp = requests.get(api_url, timeout=10)
        if resp.status_code != 200:
            return jsonify({'error': 'API returned an error or invalid UID'}), 404

        try:
            raw_data = resp.json()
        except ValueError:
            return jsonify({'error': 'Invalid response format from external API'}), 502

        account_info = find_value(raw_data, 'AccountInfo') or {}
        if not isinstance(account_info, dict):
            account_info = {}

        account_profile_info = find_value(raw_data, 'AccountProfileInfo') or {}
        if not isinstance(account_profile_info, dict):
            account_profile_info = {}

        equipped_items_info = find_value(raw_data, 'EquippedItemsInfo') or {}
        if not isinstance(equipped_items_info, dict):
            equipped_items_info = {}

        social_info = find_value(raw_data, 'SocialInfo') or {}
        if not isinstance(social_info, dict):
            social_info = {}

        pet_info = find_value(raw_data, 'PetInfo') or {}
        if not isinstance(pet_info, dict):
            pet_info = {}

        credit_score_info = find_value(raw_data, 'CreditScoreInfo') or {}
        if not isinstance(credit_score_info, dict):
            credit_score_info = {}

        guild_info = find_value(raw_data, 'GuildInfo') or {}
        if not isinstance(guild_info, dict):
            guild_info = {}

        guild_owner_info = find_value(raw_data, 'GuildOwnerInfo') or {}
        if not isinstance(guild_owner_info, dict):
            guild_owner_info = {}

        account_create_time = account_info.get('AccountCreateTime')

        extracted = {
            'accountId': social_info.get('accountId') or uid,
            'nickname': account_info.get('AccountName'),
            'region': account_info.get('AccountRegion'),
            'level': account_info.get('AccountLevel'),
            'exp': account_info.get('AccountEXP'),
            'liked': account_info.get('AccountLikes'),
            'primeLevel': account_info.get('PrimeLevel'),
            'lastLogin': account_info.get('AccountLastlogin'),
            'seasonId': account_info.get('AccountSeasonId'),
            'createAt': account_create_time,
            'title': account_profile_info.get('Title'),
            'language': social_info.get('language'),
            'modePrefer': social_info.get('modePrefer'),
            'signature': social_info.get('signature'),
            'releaseVersion': find_value(raw_data, 'ReleaseVersion'),
            'accountType': find_value(raw_data, 'AccountType'),
            'bannerId': equipped_items_info.get('EquippedBannerId'),
            'headPic': equipped_items_info.get('EquippedAvatarId'),
            'equippedBPBadges': equipped_items_info.get('EquippedBPBadges'),
            'equippedBPID': equipped_items_info.get('EquippedBPID'),
            'equippedOutfit': equipped_items_info.get('EquippedOutfit'),
            'equippedWeapon': equipped_items_info.get('EquippedWeapon'),
            'equipedSkills': equipped_items_info.get('EquippedSkills'),
            'weaponSkinShows': equipped_items_info.get('EquippedWeapon'),
            'clanId': guild_info.get('GuildID'),
            'clanName': guild_info.get('GuildName'),
            'captainId': guild_info.get('GuildOwner'),
            'clanLevel': guild_info.get('GuildLevel'),
            'capacity': guild_info.get('GuildCapacity'),
            'memberNum': guild_info.get('GuildMember'),
            'petId': pet_info.get('id'),
            'petName': pet_info.get('name'),
            'petLevel': pet_info.get('level'),
            'petExp': pet_info.get('exp'),
            'petIsSelected': pet_info.get('isSelected'),
            'petSkinId': pet_info.get('skinId'),
            'petSelectedSkillId': pet_info.get('selectedSkillId'),
            'creditScore': credit_score_info.get('creditScore'),
            'rewardState': credit_score_info.get('rewardState'),
            'periodicSummaryEndTime': credit_score_info.get('periodicSummaryEndTime'),
            'AccountInfo': {
                'AccountName': account_info.get('AccountName'),
                'AccountLevel': account_info.get('AccountLevel'),
                'AccountEXP': account_info.get('AccountEXP'),
                'AccountRegion': account_info.get('AccountRegion'),
                'PrimeLevel': account_info.get('PrimeLevel'),
                'AccountLikes': account_info.get('AccountLikes'),
                'AccountLastlogin': account_info.get('AccountLastlogin'),
                'AccountCreateTime': account_create_time,
                'AccountSeasonId': account_info.get('AccountSeasonId'),
            },
            'AccountProfileInfo': {
                'Title': account_profile_info.get('Title'),
            },
            'EquippedItemsInfo': {
                'EquippedAvatarId': equipped_items_info.get('EquippedAvatarId'),
                'EquippedBPBadges': equipped_items_info.get('EquippedBPBadges'),
                'EquippedBPID': equipped_items_info.get('EquippedBPID'),
                'EquippedBannerId': equipped_items_info.get('EquippedBannerId'),
                'EquippedOutfit': equipped_items_info.get('EquippedOutfit'),
                'EquippedWeapon': equipped_items_info.get('EquippedWeapon'),
                'EquippedSkills': equipped_items_info.get('EquippedSkills'),
            },
            'SocialInfo': {
                'accountId': social_info.get('accountId'),
                'language': social_info.get('language'),
                'modePrefer': social_info.get('modePrefer'),
                'signature': social_info.get('signature'),
            },
            'PetInfo': {
                'id': pet_info.get('id'),
                'level': pet_info.get('level'),
                'exp': pet_info.get('exp'),
                'isSelected': pet_info.get('isSelected'),
                'skinId': pet_info.get('skinId'),
                'selectedSkillId': pet_info.get('selectedSkillId'),
            },
            'AccountType': find_value(raw_data, 'AccountType'),
            'ReleaseVersion': find_value(raw_data, 'ReleaseVersion'),
            'CreditScoreInfo': {
                'creditScore': credit_score_info.get('creditScore'),
                'rewardState': credit_score_info.get('rewardState'),
                'periodicSummaryEndTime': credit_score_info.get('periodicSummaryEndTime'),
            },
            'GuildInfo': {
                'GuildCapacity': guild_info.get('GuildCapacity'),
                'GuildID': guild_info.get('GuildID'),
                'GuildLevel': guild_info.get('GuildLevel'),
                'GuildMember': guild_info.get('GuildMember'),
                'GuildName': guild_info.get('GuildName'),
                'GuildOwner': guild_info.get('GuildOwner'),
            },
            'GuildOwnerInfo': guild_owner_info,
        }

        if not extracted.get('accountId') and not extracted.get('nickname'):
            return jsonify({'error': 'Account not found'}), 404

        return jsonify(extracted)
    except requests.Timeout:
        return jsonify({'error': 'Request timed out after 10 seconds'}), 504
    except requests.RequestException as e:
        return jsonify({'error': str(e)}), 502
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)

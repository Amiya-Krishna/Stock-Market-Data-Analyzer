import webbrowser
import threading
import json
import os
import tempfile
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from src.config import DEFAULT_END_DATE, DEFAULT_START_DATE, IMAGES_DIR, OUTPUT_DIR, UPLOADS_DIR
from src.pipeline import run_analysis_pipeline


HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Stock Market Data Analyzer</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/luxon@3.4.4/build/global/luxon.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/chartjs-adapter-luxon@1.3.1/dist/chartjs-adapter-luxon.min.js"></script>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6.4.0/css/all.min.css">
  <style>
    :root {
      --bg: #f4f7fb;
      --panel: rgba(255,255,255,0.9);
      --panel-border: rgba(15, 23, 42, 0.08);
      --ink: #0f172a;
      --muted: #5b6b80;
      --accent: #0ea5a4;
      --accent-2: #2563eb;
      --danger: #dc2626;
      --success: #059669;
      --warning: #d97706;
      --shadow: 0 18px 45px rgba(15, 23, 42, 0.08);
      --shadow-hover: 0 25px 60px rgba(15, 23, 42, 0.12);
      --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }

    [data-theme="dark"] {
      --bg: #0f172a;
      --panel: rgba(30, 41, 59, 0.9);
      --panel-border: rgba(148, 163, 184, 0.1);
      --ink: #f1f5f9;
      --muted: #94a3b8;
      --accent: #06b6d4;
      --accent-2: #3b82f6;
      --shadow: 0 18px 45px rgba(0, 0, 0, 0.3);
      --shadow-hover: 0 25px 60px rgba(0, 0, 0, 0.4);
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Inter", "Segoe UI", system-ui, sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle at top left, rgba(14,165,164,0.18), transparent 28%),
        radial-gradient(circle at top right, rgba(37,99,235,0.16), transparent 24%),
        linear-gradient(180deg, #f8fbff 0%, #edf4fb 100%);
      min-height: 100vh;
      transition: var(--transition);
    }

    body[data-theme="dark"] {
      background:
        radial-gradient(circle at top left, rgba(6,182,212,0.15), transparent 28%),
        radial-gradient(circle at top right, rgba(59,130,246,0.12), transparent 24%),
        linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    }

    .shell {
      width: min(1440px, calc(100% - 32px));
      margin: 24px auto;
    }

    .hero {
      padding: 28px;
      border-radius: 24px;
      background: linear-gradient(135deg, #0f766e 0%, #0f4c81 58%, #1d4ed8 100%);
      color: white;
      box-shadow: var(--shadow);
      margin-bottom: 20px;
      position: relative;
      overflow: hidden;
    }

    .hero::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="rgba(255,255,255,0.1)"/><circle cx="75" cy="75" r="1" fill="rgba(255,255,255,0.1)"/><circle cx="50" cy="50" r="1" fill="rgba(255,255,255,0.05)"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
      opacity: 0.1;
    }

    .hero-content {
      position: relative;
      z-index: 1;
    }

    .hero h1 {
      margin: 0 0 8px;
      font-size: clamp(2rem, 4vw, 3rem);
      line-height: 1;
      font-weight: 800;
    }

    .hero p {
      margin: 0 0 20px;
      color: rgba(255,255,255,0.82);
      max-width: 760px;
      font-size: 1.1rem;
      line-height: 1.5;
    }

    .hero-controls {
      display: flex;
      gap: 12px;
      align-items: center;
      flex-wrap: wrap;
    }

    .hero-action {
      width: auto;
      min-width: 154px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
      padding: 11px 18px;
      background: rgba(255,255,255,0.14);
      border: 1px solid rgba(255,255,255,0.22);
      color: white;
      border-radius: 14px;
      cursor: pointer;
      font-size: 0.92rem;
      font-weight: 700;
      transition: var(--transition);
      backdrop-filter: blur(12px);
      box-shadow: none;
    }

    .hero-action::before {
      display: none;
    }

    .hero-action:hover {
      background: rgba(255,255,255,0.2);
      transform: translateY(-1px);
      box-shadow: 0 14px 28px rgba(15, 23, 42, 0.18);
    }

    .theme-toggle {
      background: rgba(15, 23, 42, 0.18);
    }

    .refresh-btn {
      background: rgba(255,255,255,0.22);
    }

    .hero-meta {
      display: flex;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      margin-top: 14px;
      color: rgba(255,255,255,0.74);
      font-size: 0.88rem;
    }

    .hero-meta-badge {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 7px 12px;
      border-radius: 999px;
      background: rgba(15, 23, 42, 0.18);
      border: 1px solid rgba(255,255,255,0.14);
    }

    #last-updated {
      color: rgba(255,255,255,0.82);
    }

    .layout {
      display: grid;
      grid-template-columns: 340px 1fr;
      gap: 20px;
    }

    .panel {
      background: var(--panel);
      border: 1px solid var(--panel-border);
      border-radius: 22px;
      box-shadow: var(--shadow);
      backdrop-filter: blur(10px);
      transition: var(--transition);
    }

    .panel:hover {
      box-shadow: var(--shadow-hover);
      transform: translateY(-2px);
    }

    .sidebar { padding: 18px; }
    .main { padding: 18px; }

    .section-title {
      margin: 0 0 14px;
      font-size: 1rem;
      font-weight: 700;
      color: #16324f;
      letter-spacing: 0.02em;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    [data-theme="dark"] .section-title {
      color: #e2e8f0;
    }

    .section-title i {
      color: var(--accent);
    }

    label {
      display: block;
      font-size: 0.9rem;
      margin-bottom: 6px;
      color: #29435c;
      font-weight: 600;
    }

    [data-theme="dark"] label {
      color: #cbd5e1;
    }

    input, select, button {
      width: 100%;
      border-radius: 14px;
      border: 1px solid rgba(15, 23, 42, 0.12);
      padding: 12px 14px;
      font: inherit;
      transition: var(--transition);
    }

    [data-theme="dark"] input, [data-theme="dark"] select {
      background: rgba(30, 41, 59, 0.8);
      border-color: rgba(148, 163, 184, 0.2);
      color: var(--ink);
    }

    input:focus, select:focus {
      outline: none;
      border-color: var(--accent);
      box-shadow: 0 0 0 3px rgba(14, 165, 164, 0.1);
    }

    input, select {
      background: rgba(255,255,255,0.95);
      margin-bottom: 12px;
    }

    button {
      background: linear-gradient(135deg, var(--accent), var(--accent-2));
      color: white;
      border: none;
      font-weight: 700;
      cursor: pointer;
      transition: var(--transition);
      box-shadow: 0 12px 24px rgba(14,165,164,0.22);
      position: relative;
      overflow: hidden;
    }

    button::before {
      content: '';
      position: absolute;
      top: 0;
      left: -100%;
      width: 100%;
      height: 100%;
      background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
      transition: left 0.5s;
    }

    button:hover::before {
      left: 100%;
    }

    button:hover {
      transform: translateY(-2px);
      box-shadow: 0 16px 32px rgba(14,165,164,0.3);
    }

    button:active {
      transform: translateY(0);
    }

    .secondary {
      background: #e8eef7;
      color: #16324f;
      box-shadow: none;
      margin-top: 10px;
    }

    [data-theme="dark"] .secondary {
      background: rgba(51, 65, 85, 0.8);
      color: #e2e8f0;
    }

    .secondary:hover {
      background: #d1e0f0;
    }

    [data-theme="dark"] .secondary:hover {
      background: rgba(51, 65, 85, 0.9);
    }

    .helper {
      font-size: 0.85rem;
      color: var(--muted);
      line-height: 1.5;
      margin-top: 8px;
    }

    .status {
      margin-top: 16px;
      padding: 14px 16px;
      border-radius: 16px;
      background: #eef8ff;
      color: #11436c;
      font-size: 0.95rem;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    [data-theme="dark"] .status {
      background: rgba(30, 58, 138, 0.2);
      color: #bfdbfe;
    }

    .status i {
      font-size: 1.1em;
    }

    .status.success {
      background: #ecfdf5;
      color: #064e3b;
    }

    [data-theme="dark"] .status.success {
      background: rgba(5, 150, 105, 0.2);
      color: #a7f3d0;
    }

    .status.error {
      background: #fef2f2;
      color: var(--danger);
    }

    [data-theme="dark"] .status.error {
      background: rgba(220, 38, 38, 0.2);
      color: #fca5a5;
    }

    .status.loading {
      background: #fefce8;
      color: #92400e;
    }

    [data-theme="dark"] .status.loading {
      background: rgba(217, 119, 6, 0.2);
      color: #fcd34d;
    }

    .metrics {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 14px;
      margin-bottom: 18px;
    }

    .metric-card {
      padding: 18px;
      border-radius: 18px;
      background: linear-gradient(180deg, rgba(255,255,255,0.95), rgba(248,251,255,0.95));
      border: 1px solid rgba(15, 23, 42, 0.06);
      transition: var(--transition);
      cursor: pointer;
      position: relative;
      overflow: hidden;
    }

    [data-theme="dark"] .metric-card {
      background: linear-gradient(180deg, rgba(30, 41, 59, 0.9), rgba(51, 65, 85, 0.9));
      border-color: rgba(148, 163, 184, 0.1);
    }

    .metric-card::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: linear-gradient(135deg, rgba(14,165,164,0.05), rgba(37,99,235,0.05));
      opacity: 0;
      transition: var(--transition);
    }

    .metric-card:hover::before {
      opacity: 1;
    }

    .metric-card:hover {
      transform: translateY(-4px);
      box-shadow: 0 20px 40px rgba(15, 23, 42, 0.1);
    }

    .metric-label {
      font-size: 0.88rem;
      color: var(--muted);
      margin-bottom: 10px;
      font-weight: 600;
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .metric-value {
      font-size: clamp(1.1rem, 2vw, 1.7rem);
      font-weight: 800;
      color: #102a43;
      line-height: 1.2;
    }

    [data-theme="dark"] .metric-value {
      color: #f1f5f9;
    }

    .metric-trend {
      font-size: 0.8rem;
      margin-top: 4px;
      padding: 2px 8px;
      border-radius: 12px;
      font-weight: 600;
    }

    .metric-trend.up {
      background: rgba(5, 150, 105, 0.1);
      color: var(--success);
    }

    .metric-trend.down {
      background: rgba(220, 38, 38, 0.1);
      color: var(--danger);
    }

    .metric-trend.neutral {
      background: rgba(217, 119, 6, 0.1);
      color: var(--warning);
    }

    .tabs {
      display: flex;
      border-bottom: 1px solid var(--panel-border);
      margin-bottom: 20px;
    }

    .tab {
      padding: 12px 20px;
      background: none;
      border: none;
      color: var(--muted);
      cursor: pointer;
      font-weight: 600;
      transition: var(--transition);
      border-bottom: 2px solid transparent;
      position: relative;
    }

    .tab.active {
      color: var(--accent);
      border-bottom-color: var(--accent);
    }

    .tab:hover {
      color: var(--accent);
    }

    .tab-content {
      display: none;
    }

    .tab-content.active {
      display: block;
    }

    .content-grid {
      display: grid;
      grid-template-columns: 1.1fr 0.9fr;
      gap: 18px;
    }

    .stack {
      display: grid;
      gap: 18px;
    }

    .card-body {
      padding: 18px;
    }

    .overview-summary {
      display: grid;
      gap: 14px;
    }

    .overview-header {
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: flex-start;
      flex-wrap: wrap;
      padding: 18px;
      border-radius: 18px;
      background: linear-gradient(135deg, rgba(14,165,164,0.08), rgba(37,99,235,0.08));
      border: 1px solid rgba(14, 165, 164, 0.12);
    }

    [data-theme="dark"] .overview-header {
      background: linear-gradient(135deg, rgba(6,182,212,0.12), rgba(59,130,246,0.12));
      border-color: rgba(103, 232, 249, 0.12);
    }

    .overview-title {
      display: grid;
      gap: 6px;
    }

    .overview-title h3 {
      margin: 0;
      font-size: 1.15rem;
      color: #102a43;
    }

    [data-theme="dark"] .overview-title h3 {
      color: #f8fafc;
    }

    .overview-subtitle {
      color: var(--muted);
      font-size: 0.92rem;
    }

    .trend-badge {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 10px 14px;
      border-radius: 999px;
      font-weight: 700;
      font-size: 0.9rem;
      border: 1px solid transparent;
    }

    .trend-badge.up {
      color: #065f46;
      background: rgba(5, 150, 105, 0.12);
      border-color: rgba(5, 150, 105, 0.18);
    }

    .trend-badge.down {
      color: #991b1b;
      background: rgba(220, 38, 38, 0.12);
      border-color: rgba(220, 38, 38, 0.18);
    }

    .trend-badge.neutral {
      color: #92400e;
      background: rgba(217, 119, 6, 0.12);
      border-color: rgba(217, 119, 6, 0.18);
    }

    [data-theme="dark"] .trend-badge.up {
      color: #a7f3d0;
    }

    [data-theme="dark"] .trend-badge.down {
      color: #fca5a5;
    }

    [data-theme="dark"] .trend-badge.neutral {
      color: #fde68a;
    }

    .overview-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
    }

    .summary-card {
      padding: 16px;
      border-radius: 16px;
      background: rgba(255,255,255,0.88);
      border: 1px solid rgba(15, 23, 42, 0.06);
    }

    [data-theme="dark"] .summary-card {
      background: rgba(30, 41, 59, 0.7);
      border-color: rgba(148, 163, 184, 0.1);
    }

    .summary-label {
      font-size: 0.82rem;
      color: var(--muted);
      margin-bottom: 8px;
      font-weight: 700;
    }

    .summary-value {
      font-size: 1.15rem;
      font-weight: 800;
      color: #102a43;
      line-height: 1.25;
    }

    [data-theme="dark"] .summary-value {
      color: #f8fafc;
    }

    .summary-note {
      margin-top: 6px;
      color: var(--muted);
      font-size: 0.86rem;
    }

    .report-links {
      display: grid;
      gap: 10px;
    }

    .report-link {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      align-items: center;
      padding: 12px 14px;
      border-radius: 14px;
      background: rgba(14, 165, 164, 0.05);
      border: 1px solid rgba(14, 165, 164, 0.1);
      font-size: 0.9rem;
      color: #16324f;
    }

    [data-theme="dark"] .report-link {
      background: rgba(6, 182, 212, 0.08);
      border-color: rgba(103, 232, 249, 0.12);
      color: #e2e8f0;
    }

    .report-link strong {
      font-size: 0.92rem;
    }

    .report-link span {
      color: var(--muted);
      text-align: right;
      word-break: break-all;
      font-size: 0.8rem;
    }

    pre {
      margin: 0;
      white-space: pre-wrap;
      word-wrap: break-word;
      font-family: "JetBrains Mono", "Cascadia Code", "Consolas", monospace;
      font-size: 0.86rem;
      line-height: 1.55;
      color: #20364d;
      background: rgba(0,0,0,0.03);
      padding: 16px;
      border-radius: 12px;
      border: 1px solid rgba(0,0,0,0.05);
    }

    [data-theme="dark"] pre {
      color: #cbd5e1;
      background: rgba(0,0,0,0.2);
      border-color: rgba(255,255,255,0.1);
    }

    .signals {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
    }

    .signal-pill {
      padding: 14px;
      border-radius: 16px;
      background: #f5fbff;
      border: 1px solid rgba(15, 23, 42, 0.07);
      transition: var(--transition);
    }

    [data-theme="dark"] .signal-pill {
      background: rgba(30, 58, 138, 0.1);
      border-color: rgba(148, 163, 184, 0.1);
    }

    .signal-pill:hover {
      transform: translateY(-2px);
      box-shadow: 0 8px 16px rgba(15, 23, 42, 0.1);
    }

    .signal-pill strong {
      display: block;
      font-size: 0.82rem;
      color: var(--muted);
      margin-bottom: 8px;
    }

    .signal-pill span {
      font-weight: 800;
      color: #0b3657;
      font-size: 1.1em;
    }

    [data-theme="dark"] .signal-pill span {
      color: #bfdbfe;
    }

    .signal-buy {
      background: rgba(5, 150, 105, 0.1);
      border-color: rgba(5, 150, 105, 0.2);
    }

    .signal-sell {
      background: rgba(220, 38, 38, 0.1);
      border-color: rgba(220, 38, 38, 0.2);
    }

    .signal-hold {
      background: rgba(217, 119, 6, 0.1);
      border-color: rgba(217, 119, 6, 0.2);
    }

    .chart-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 14px;
    }

    .chart-grid img {
      width: 100%;
      border-radius: 16px;
      border: 1px solid rgba(15, 23, 42, 0.08);
      background: white;
      transition: var(--transition);
      cursor: pointer;
    }

    [data-theme="dark"] .chart-grid img {
      background: var(--panel);
      border-color: var(--panel-border);
    }

    .chart-grid img:hover {
      transform: scale(1.02);
      box-shadow: 0 12px 24px rgba(15, 23, 42, 0.15);
    }

    .chart-container {
      position: relative;
      height: 300px;
      margin-bottom: 20px;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      overflow: hidden;
      border-radius: 14px;
      font-size: 0.9rem;
    }

    th, td {
      padding: 10px 12px;
      border-bottom: 1px solid rgba(15, 23, 42, 0.07);
      text-align: left;
    }

    [data-theme="dark"] th, [data-theme="dark"] td {
      border-bottom-color: rgba(148, 163, 184, 0.1);
    }

    th {
      background: #f6faff;
      color: #1f3d5a;
      font-weight: 700;
      position: sticky;
      top: 0;
    }

    [data-theme="dark"] th {
      background: rgba(51, 65, 85, 0.8);
      color: #e2e8f0;
    }

    tbody tr:hover {
      background: rgba(14, 165, 164, 0.05);
    }

    [data-theme="dark"] tbody tr:hover {
      background: rgba(14, 165, 164, 0.1);
    }

    .hidden { display: none; }
    .error {
      background: #fef2f2;
      color: var(--danger);
    }

    .search-container {
      position: relative;
      margin-bottom: 12px;
    }

    .search-input {
      padding-left: 40px;
    }

    .search-icon {
      position: absolute;
      left: 12px;
      top: 50%;
      transform: translateY(-50%);
      color: var(--muted);
      font-size: 0.9rem;
    }

    .suggestions {
      position: absolute;
      top: 100%;
      left: 0;
      right: 0;
      background: var(--panel);
      border: 1px solid var(--panel-border);
      border-radius: 14px;
      box-shadow: var(--shadow);
      max-height: 200px;
      overflow-y: auto;
      z-index: 1000;
      display: none;
    }

    .suggestion {
      padding: 12px 14px;
      cursor: pointer;
      transition: var(--transition);
      border-bottom: 1px solid var(--panel-border);
    }

    .suggestion:last-child {
      border-bottom: none;
    }

    .suggestion:hover {
      background: rgba(14, 165, 164, 0.1);
    }

    .comparison-section {
      margin-top: 20px;
      padding-top: 20px;
      border-top: 1px solid var(--panel-border);
    }

    .comparison-inputs {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
      margin-bottom: 16px;
    }

    .export-btn {
      background: linear-gradient(135deg, #059669, #0d9488);
      margin-top: 10px;
    }

    .export-btn:hover {
      box-shadow: 0 16px 32px rgba(5, 150, 105, 0.3);
    }

    .loading-spinner {
      display: inline-block;
      width: 16px;
      height: 16px;
      border: 2px solid rgba(255,255,255,0.3);
      border-radius: 50%;
      border-top-color: white;
      animation: spin 1s ease-in-out infinite;
    }

    @keyframes spin {
      to { transform: rotate(360deg); }
    }

    .pulse {
      animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
    }

    @keyframes pulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.5; }
    }

    .notification {
      position: fixed;
      top: 20px;
      right: 20px;
      padding: 16px 20px;
      border-radius: 12px;
      background: var(--success);
      color: white;
      box-shadow: var(--shadow);
      transform: translateX(400px);
      transition: transform 0.3s ease;
      z-index: 10000;
      max-width: 300px;
    }

    .notification.show {
      transform: translateX(0);
    }

    .notification.error {
      background: var(--danger);
    }

    .notification.warning {
      background: var(--warning);
    }

    @media (max-width: 1100px) {
      .layout, .content-grid { grid-template-columns: 1fr; }
      .metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .overview-grid { grid-template-columns: 1fr 1fr; }
    }

    @media (max-width: 700px) {
      .metrics, .signals { grid-template-columns: 1fr; }
      .shell { width: min(100% - 18px, 100%); margin: 10px auto; }
      .hero-controls { justify-content: center; }
      .comparison-inputs { grid-template-columns: 1fr; }
      .overview-grid { grid-template-columns: 1fr; }
      .overview-header { padding: 16px; }
      .hero-action { width: 100%; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
      }
    }
  </style>
</head>
<body>
  <div class="shell">
    <section class="hero">
      <div class="hero-content">
        <h1><i class="fas fa-chart-line"></i> Stock Market Data Analyzer</h1>
        <p>Analyze live market data, uploaded CSV files, or offline demo data through a powerful, interactive browser-based dashboard with real-time metrics, advanced charts, signals, and comprehensive reports.</p>
        <div class="hero-controls">
          <button class="hero-action theme-toggle" id="theme-toggle">
            <i class="fas fa-moon"></i> Dark Mode
          </button>
          <button class="hero-action refresh-btn" id="refresh-btn">
            <i class="fas fa-sync-alt"></i> Refresh Data
          </button>
        </div>
        <div class="hero-meta">
          <div class="hero-meta-badge">
            <i class="fas fa-clock"></i>
            <span id="last-updated">No recent analysis</span>
          </div>
        </div>
      </div>
    </section>

    <div class="layout">
      <aside class="panel sidebar">
        <h2 class="section-title">
          <i class="fas fa-sliders-h"></i> Analysis Controls
        </h2>
        <form id="analysis-form">
          <div class="search-container">
            <i class="fas fa-search search-icon"></i>
            <input id="ticker" name="ticker" value="AAPL" maxlength="5" placeholder="Search ticker..." autocomplete="off" />
            <div class="suggestions" id="suggestions"></div>
          </div>

          <label for="start_date">Start Date</label>
          <input id="start_date" name="start_date" type="date" value="{{START_DATE}}" />

          <label for="end_date">End Date</label>
          <input id="end_date" name="end_date" type="date" value="{{END_DATE}}" />

          <label for="source">Data Source</label>
          <select id="source" name="source">
            <option value="demo">Demo Data</option>
            <option value="live">Live Yahoo Finance</option>
            <option value="csv">Upload CSV</option>
          </select>

          <div id="csv-wrap" class="hidden">
            <label for="csv_file">CSV File</label>
            <input id="csv_file" name="csv_file" type="file" accept=".csv" />
          </div>

          <button type="submit" id="analyze-btn">
            <i class="fas fa-play"></i> Run Analysis
          </button>
          <button type="button" class="secondary" id="outputs-btn">
            <i class="fas fa-folder-open"></i> Open Outputs Folder
          </button>
          <button type="button" class="export-btn" id="export-btn">
            <i class="fas fa-download"></i> Export Report
          </button>
        </form>

        <div class="comparison-section">
          <h3 class="section-title" style="font-size: 0.9rem; margin-bottom: 12px;">
            <i class="fas fa-balance-scale"></i> Compare Tickers
          </h3>
          <div class="comparison-inputs">
            <input id="compare-ticker1" placeholder="Ticker 1" maxlength="5" />
            <input id="compare-ticker2" placeholder="Ticker 2" maxlength="5" />
          </div>
          <button type="button" class="secondary" id="compare-btn">
            <i class="fas fa-chart-bar"></i> Compare
          </button>
        </div>

        <div id="status" class="status">
          <i class="fas fa-info-circle"></i>
          Ready. Demo mode works offline, while live mode depends on Yahoo Finance access.
        </div>
        <p class="helper">
          <i class="fas fa-lightbulb"></i>
          CSV files should include columns like Date, Open, High, Low, Close, Adj Close, and Volume.
          If live fetching fails, switch to Demo Data or upload a CSV export.
        </p>
      </aside>

      <main class="panel main">
        <div class="tabs">
          <button class="tab active" data-tab="overview">
            <i class="fas fa-tachometer-alt"></i> Overview
          </button>
          <button class="tab" data-tab="charts">
            <i class="fas fa-chart-area"></i> Charts
          </button>
          <button class="tab" data-tab="signals">
            <i class="fas fa-signal"></i> Signals
          </button>
          <button class="tab" data-tab="data">
            <i class="fas fa-table"></i> Data
          </button>
          <button class="tab" data-tab="reports">
            <i class="fas fa-file-alt"></i> Reports
          </button>
        </div>

        <div id="overview-tab" class="tab-content active">
          <div class="metrics" id="metrics">
            <div class="metric-card" data-metric="price">
              <div class="metric-label">
                <i class="fas fa-dollar-sign"></i> Current Price
              </div>
              <div class="metric-value" id="metric-price">$0.00</div>
            </div>
            <div class="metric-card" data-metric="change">
              <div class="metric-label">
                <i class="fas fa-arrow-up"></i> Daily Change
              </div>
              <div class="metric-value" id="metric-change">0.00%</div>
            </div>
            <div class="metric-card" data-metric="trend">
              <div class="metric-label">
                <i class="fas fa-chart-line"></i> Trend
              </div>
              <div class="metric-value" id="metric-trend">Awaiting analysis</div>
            </div>
            <div class="metric-card" data-metric="records">
              <div class="metric-label">
                <i class="fas fa-database"></i> Records
              </div>
              <div class="metric-value" id="metric-records">0 rows</div>
            </div>
          </div>

          <div class="content-grid">
            <div class="stack">
              <section class="panel">
                <div class="card-body">
                  <h2 class="section-title">
                    <i class="fas fa-clipboard-list"></i> Executive Overview
                  </h2>
                  <div id="overview" class="overview-summary">
                    <div class="overview-header">
                      <div class="overview-title">
                        <h3>Run an analysis to populate the dashboard.</h3>
                        <div class="overview-subtitle">You will see the most useful price, return, and risk numbers here.</div>
                      </div>
                      <div class="trend-badge neutral">
                        <i class="fas fa-wave-square"></i>
                        <span>Waiting for data</span>
                      </div>
                    </div>
                  </div>
                </div>
              </section>

              <section class="panel">
                <div class="card-body">
                  <h2 class="section-title">
                    <i class="fas fa-images"></i> Generated Charts
                  </h2>
                  <div class="chart-grid" id="chart-grid"></div>
                </div>
              </section>
            </div>

            <div class="stack">
              <section class="panel">
                <div class="card-body">
                  <h2 class="section-title">
                    <i class="fas fa-bolt"></i> Current Signals
                  </h2>
                  <div class="signals">
                    <div class="signal-pill" id="signal-sma">
                      <strong>SMA Signal</strong>
                      <span>--</span>
                    </div>
                    <div class="signal-pill" id="signal-rsi">
                      <strong>RSI Signal</strong>
                      <span>--</span>
                    </div>
                    <div class="signal-pill" id="signal-bb">
                      <strong>Bollinger Signal</strong>
                      <span>--</span>
                    </div>
                    <div class="signal-pill" id="signal-rsi-value">
                      <strong>RSI Value</strong>
                      <span>--</span>
                    </div>
                  </div>
                </div>
              </section>

              <section class="panel">
                <div class="card-body">
                  <h2 class="section-title">
                    <i class="fas fa-folder"></i> Generated Reports
                  </h2>
                  <div id="report-paths" class="report-links">
                    <div class="report-link">
                      <strong>Reports pending</strong>
                      <span>Run an analysis to generate files.</span>
                    </div>
                  </div>
                </div>
              </section>
            </div>
          </div>
        </div>

        <div id="charts-tab" class="tab-content">
          <div class="chart-container">
            <canvas id="priceChart"></canvas>
          </div>
          <div class="chart-container">
            <canvas id="volumeChart"></canvas>
          </div>
        </div>

        <div id="signals-tab" class="tab-content">
          <div class="content-grid">
            <div class="stack">
              <section class="panel">
                <div class="card-body">
                  <h2 class="section-title">
                    <i class="fas fa-chart-line"></i> Technical Indicators
                  </h2>
                  <div class="chart-container">
                    <canvas id="indicatorsChart"></canvas>
                  </div>
                </div>
              </section>
            </div>
            <div class="stack">
              <section class="panel">
                <div class="card-body">
                  <h2 class="section-title">
                    <i class="fas fa-signal"></i> Signal Details
                  </h2>
                  <div id="signal-details">
                    <p>Run an analysis to see detailed signal information.</p>
                  </div>
                </div>
              </section>
            </div>
          </div>
        </div>

        <div id="data-tab" class="tab-content">
          <section class="panel">
            <div class="card-body">
              <h2 class="section-title">
                <i class="fas fa-table"></i> Data Preview
              </h2>
              <div style="overflow:auto">
                <table id="data-table"></table>
              </div>
            </div>
          </section>
        </div>

        <div id="reports-tab" class="tab-content">
          <div class="stack">
            <section class="panel">
              <div class="card-body">
                <h2 class="section-title">
                  <i class="fas fa-file-alt"></i> Report Preview
                </h2>
                <pre id="report-preview">The text report preview will appear here.</pre>
              </div>
            </section>
          </div>
        </div>
      </main>
    </div>
  </div>

  <div class="notification" id="notification">
    <i class="fas fa-check-circle"></i>
    <span id="notification-text">Analysis completed successfully!</span>
  </div>

  <script>
    // Theme management
    const themeToggle = document.getElementById('theme-toggle');
    const body = document.body;
    const savedTheme = localStorage.getItem('theme') || 'light';

    function setTheme(theme) {
      body.setAttribute('data-theme', theme);
      localStorage.setItem('theme', theme);
      themeToggle.innerHTML = theme === 'dark'
        ? '<i class="fas fa-sun"></i> Light Mode'
        : '<i class="fas fa-moon"></i> Dark Mode';
    }

    setTheme(savedTheme);
    themeToggle.addEventListener('click', () => {
      const currentTheme = body.getAttribute('data-theme');
      setTheme(currentTheme === 'dark' ? 'light' : 'dark');
    });

    // Tab management
    const tabs = document.querySelectorAll('.tab');
    const tabContents = document.querySelectorAll('.tab-content');

    tabs.forEach(tab => {
      tab.addEventListener('click', () => {
        const targetTab = tab.getAttribute('data-tab');

        tabs.forEach(t => t.classList.remove('active'));
        tabContents.forEach(tc => tc.classList.remove('active'));

        tab.classList.add('active');
        document.getElementById(targetTab + '-tab').classList.add('active');
      });
    });

    // Ticker search with suggestions
    const tickerInput = document.getElementById('ticker');
    const suggestions = document.getElementById('suggestions');
    const popularTickers = [
      'AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX',
      'BABA', 'ORCL', 'CRM', 'AMD', 'INTC', 'UBER', 'SPOT', 'PYPL'
    ];

    function showSuggestions(query) {
      if (!query) {
        suggestions.style.display = 'none';
        return;
      }

      const filtered = popularTickers.filter(ticker =>
        ticker.toLowerCase().includes(query.toLowerCase())
      ).slice(0, 8);

      if (filtered.length === 0) {
        suggestions.style.display = 'none';
        return;
      }

      suggestions.innerHTML = filtered.map(ticker =>
        `<div class="suggestion" data-ticker="${ticker}">${ticker}</div>`
      ).join('');

      suggestions.style.display = 'block';
    }

    tickerInput.addEventListener('input', (e) => {
      showSuggestions(e.target.value);
    });

    tickerInput.addEventListener('focus', () => {
      if (tickerInput.value) showSuggestions(tickerInput.value);
    });

    document.addEventListener('click', (e) => {
      if (!tickerInput.contains(e.target) && !suggestions.contains(e.target)) {
        suggestions.style.display = 'none';
      }
    });

    suggestions.addEventListener('click', (e) => {
      if (e.target.classList.contains('suggestion')) {
        tickerInput.value = e.target.getAttribute('data-ticker');
        suggestions.style.display = 'none';
      }
    });

    // Form handling
    const form = document.getElementById("analysis-form");
    const source = document.getElementById("source");
    const csvWrap = document.getElementById("csv-wrap");
    const statusEl = document.getElementById("status");
    const analyzeBtn = document.getElementById("analyze-btn");
    const notification = document.getElementById("notification");
    const notificationText = document.getElementById("notification-text");

    let currentCharts = [];
    let currentData = [];

    source.addEventListener("change", () => {
      csvWrap.classList.toggle("hidden", source.value !== "csv");
    });

    document.getElementById("outputs-btn").addEventListener("click", async () => {
      await fetch("/open-outputs", { method: "POST" });
    });

    document.getElementById("export-btn").addEventListener("click", () => {
      if (currentData.length > 0) {
        exportToCSV(currentData);
        showNotification("Data exported successfully!", "success");
      } else {
        showNotification("No data to export. Run analysis first.", "warning");
      }
    });

    document.getElementById("refresh-btn").addEventListener("click", () => {
      if (currentData.length > 0) {
        form.dispatchEvent(new Event('submit'));
      } else {
        showNotification("No analysis to refresh. Run analysis first.", "warning");
      }
    });

    function showNotification(message, type = "success") {
      notificationText.textContent = message;
      notification.className = `notification ${type} show`;
      setTimeout(() => {
        notification.classList.remove('show');
      }, 3000);
    }

    function setLoading(loading) {
      analyzeBtn.disabled = loading;
      analyzeBtn.innerHTML = loading
        ? '<div class="loading-spinner"></div> Analyzing...'
        : '<i class="fas fa-play"></i> Run Analysis';

      statusEl.className = loading ? "status loading" : "status";
      statusEl.innerHTML = loading
        ? '<i class="fas fa-spinner loading-spinner"></i> Running analysis. Please wait while charts and reports are generated.'
        : '<i class="fas fa-check-circle"></i> Analysis complete.';

      if (loading) {
        document.querySelectorAll('.metric-value').forEach(el => el.classList.add('pulse'));
      } else {
        document.querySelectorAll('.metric-value').forEach(el => el.classList.remove('pulse'));
      }
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      setLoading(true);

      const body = new FormData(form);
      try {
        const response = await fetch("/analyze", { method: "POST", body });
        const payload = await response.json();
        if (!response.ok) {
          throw new Error(payload.error || "Analysis failed.");
        }
        render(payload);
        showNotification("Analysis completed successfully!", "success");
      } catch (error) {
        statusEl.className = "status error";
        statusEl.innerHTML = `<i class="fas fa-exclamation-triangle"></i> ${error.message}`;
        showNotification("Analysis failed. Please try again.", "error");
      } finally {
        setLoading(false);
      }
    });

    function render(payload) {
      currentData = payload.data_preview.rows.map(row =>
        Object.fromEntries(payload.data_preview.columns.map((col, i) => [col, row[i]]))
      );

      // Update metrics
      document.getElementById("metric-price").textContent = payload.headline_metrics.current_price;
      document.getElementById("metric-change").textContent = payload.headline_metrics.daily_change;
      document.getElementById("metric-trend").textContent = payload.headline_metrics.trend;
      document.getElementById("metric-records").textContent = payload.headline_metrics.records;

      // Update signals with colors
      updateSignal("signal-sma", payload.signal_summary.sma_signal);
      updateSignal("signal-rsi", payload.signal_summary.rsi_signal);
      updateSignal("signal-bb", payload.signal_summary.bb_signal);
      updateSignal("signal-rsi-value", payload.signal_summary.rsi_value);

      // Update content
      renderOverview(payload.overview_summary);
      renderReportPaths(payload.report_paths);
      document.getElementById("report-preview").textContent = payload.report_preview;
      document.getElementById("last-updated").textContent = `Last updated ${new Date().toLocaleString()}`;

      // Update charts
      const chartGrid = document.getElementById("chart-grid");
      chartGrid.innerHTML = "";
      currentCharts = payload.charts;
      payload.charts.forEach((chart) => {
        const img = document.createElement("img");
        img.src = chart.url;
        img.alt = chart.name;
        img.title = chart.name;
        img.addEventListener('click', () => {
          window.open(chart.url, '_blank');
        });
        chartGrid.appendChild(img);
      });

      // Update data table
      const dataTable = document.getElementById("data-table");
      dataTable.innerHTML = "";
      const head = document.createElement("thead");
      const headRow = document.createElement("tr");
      payload.data_preview.columns.forEach((column) => {
        const th = document.createElement("th");
        th.textContent = column;
        headRow.appendChild(th);
      });
      head.appendChild(headRow);
      dataTable.appendChild(head);

      const body = document.createElement("tbody");
      payload.data_preview.rows.forEach((row) => {
        const tr = document.createElement("tr");
        row.forEach((value) => {
          const td = document.createElement("td");
          td.textContent = value;
          tr.appendChild(td);
        });
        body.appendChild(tr);
      });
      dataTable.appendChild(body);

      // Create interactive charts
      createInteractiveCharts(payload);
    }

    function renderOverview(summary) {
      const overviewEl = document.getElementById("overview");
      const trendTone = getTrendTone(summary.trend);
      overviewEl.innerHTML = `
        <div class="overview-header">
          <div class="overview-title">
            <h3>${summary.ticker} at a glance</h3>
            <div class="overview-subtitle">${summary.source} • ${summary.period}</div>
          </div>
          <div class="trend-badge ${trendTone}">
            <i class="fas ${trendTone === 'up' ? 'fa-arrow-trend-up' : trendTone === 'down' ? 'fa-arrow-trend-down' : 'fa-minus'}"></i>
            <span>${summary.trend}</span>
          </div>
        </div>
        <div class="overview-grid">
          <div class="summary-card">
            <div class="summary-label">Price Range</div>
            <div class="summary-value">${summary.current_price}</div>
            <div class="summary-note">52-week range ${summary.high_low}</div>
          </div>
          <div class="summary-card">
            <div class="summary-label">Performance</div>
            <div class="summary-value">${summary.total_return}</div>
            <div class="summary-note">Avg price ${summary.average_price}</div>
          </div>
          <div class="summary-card">
            <div class="summary-label">Risk Snapshot</div>
            <div class="summary-value">${summary.volatility}</div>
            <div class="summary-note">Max drawdown ${summary.max_drawdown}</div>
          </div>
          <div class="summary-card">
            <div class="summary-label">Trading Activity</div>
            <div class="summary-value">${summary.average_volume}</div>
            <div class="summary-note">${summary.records}</div>
          </div>
        </div>
      `;
    }

    function renderReportPaths(reportPaths) {
      const reportPathsEl = document.getElementById("report-paths");
      reportPathsEl.innerHTML = reportPaths.map((report) => `
        <div class="report-link">
          <strong>${report.label}</strong>
          <span title="${report.path}">${getFileName(report.path)}</span>
        </div>
      `).join("");
    }

    function getTrendTone(trend) {
      const value = (trend || "").toLowerCase();
      if (value.includes("up")) return "up";
      if (value.includes("down") || value.includes("bear")) return "down";
      return "neutral";
    }

    function getFileName(path) {
      return String(path || "").split(/[/\\\\]/).pop() || path;
    }

    function updateSignal(elementId, value) {
      const element = document.getElementById(elementId);
      const span = element.querySelector('span');
      span.textContent = value;

      element.className = 'signal-pill';
      if (value.toLowerCase().includes('buy') || value.toLowerCase().includes('bullish')) {
        element.classList.add('signal-buy');
      } else if (value.toLowerCase().includes('sell') || value.toLowerCase().includes('bearish')) {
        element.classList.add('signal-sell');
      } else {
        element.classList.add('signal-hold');
      }
    }

    function createInteractiveCharts(payload) {
      // Price chart
      const priceCtx = document.getElementById('priceChart').getContext('2d');
      const priceData = currentData.slice(-50); // Last 50 data points

      new Chart(priceCtx, {
        type: 'line',
        data: {
          labels: priceData.map(d => d.Date),
          datasets: [{
            label: 'Close Price',
            data: priceData.map(d => parseFloat(d.Close || d['Adj Close'] || 0)),
            borderColor: 'rgb(14, 165, 164)',
            backgroundColor: 'rgba(14, 165, 164, 0.1)',
            tension: 0.1,
            fill: true
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              display: true,
              position: 'top'
            },
            tooltip: {
              mode: 'index',
              intersect: false
            }
          },
          scales: {
            x: {
              display: true,
              title: {
                display: true,
                text: 'Date'
              }
            },
            y: {
              display: true,
              title: {
                display: true,
                text: 'Price ($)'
              }
            }
          },
          interaction: {
            mode: 'nearest',
            axis: 'x',
            intersect: false
          }
        }
      });

      // Volume chart
      const volumeCtx = document.getElementById('volumeChart').getContext('2d');
      new Chart(volumeCtx, {
        type: 'bar',
        data: {
          labels: priceData.map(d => d.Date),
          datasets: [{
            label: 'Volume',
            data: priceData.map(d => parseFloat(d.Volume || 0)),
            backgroundColor: 'rgba(37, 99, 235, 0.6)',
            borderColor: 'rgb(37, 99, 235)',
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              display: true,
              position: 'top'
            }
          },
          scales: {
            x: {
              display: true,
              title: {
                display: true,
                text: 'Date'
              }
            },
            y: {
              display: true,
              title: {
                display: true,
                text: 'Volume'
              }
            }
          }
        }
      });
    }

    function exportToCSV(data) {
      if (data.length === 0) return;

      const headers = Object.keys(data[0]);
      const csvContent = [
        headers.join(','),
        ...data.map(row => headers.map(header => row[header]).join(','))
      ].join('\\n');

      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      const link = document.createElement('a');
      const url = URL.createObjectURL(blob);
      link.setAttribute('href', url);
      link.setAttribute('download', 'stock_data_export.csv');
      link.style.visibility = 'hidden';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }

    // Comparison functionality
    document.getElementById('compare-btn').addEventListener('click', () => {
      const ticker1 = document.getElementById('compare-ticker1').value.trim().toUpperCase();
      const ticker2 = document.getElementById('compare-ticker2').value.trim().toUpperCase();

      if (!ticker1 || !ticker2) {
        showNotification("Please enter both tickers to compare.", "warning");
        return;
      }

      showNotification("Comparison feature coming soon!", "warning");
    });

    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => {
      if (e.ctrlKey || e.metaKey) {
        switch(e.key) {
          case 'Enter':
            e.preventDefault();
            form.dispatchEvent(new Event('submit'));
            break;
          case 'r':
            e.preventDefault();
            document.getElementById('refresh-btn').click();
            break;
          case 'e':
            e.preventDefault();
            document.getElementById('export-btn').click();
            break;
        }
      }
    });

    // Auto-refresh for live data (every 5 minutes)
    let autoRefreshInterval;
    function startAutoRefresh() {
      if (source.value === 'live') {
        autoRefreshInterval = setInterval(() => {
          if (currentData.length > 0) {
            form.dispatchEvent(new Event('submit'));
          }
        }, 300000); // 5 minutes
      }
    }

    function stopAutoRefresh() {
      if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
      }
    }

    source.addEventListener('change', () => {
      stopAutoRefresh();
      startAutoRefresh();
    });

    // Initialize
    startAutoRefresh();
  </script>
</body>
</html>
"""


class StockAnalyzerHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            content = HTML.replace("{{START_DATE}}", DEFAULT_START_DATE).replace("{{END_DATE}}", DEFAULT_END_DATE)
            self._send_text(content, "text/html; charset=utf-8")
            return

        if self.path.startswith("/images/"):
            filename = os.path.basename(self.path)
            file_path = os.path.join(IMAGES_DIR, filename)
            if os.path.exists(file_path):
                self._send_file(file_path, "image/png")
            else:
                self.send_error(HTTPStatus.NOT_FOUND, "Image not found")
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Route not found")

    def do_POST(self):
        if self.path == "/analyze":
            try:
                payload = self._handle_analysis()
                self._send_json(payload)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        if self.path == "/open-outputs":
            try:
                os.startfile(OUTPUT_DIR)
            except Exception:
                pass
            self._send_json({"ok": True})
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Route not found")

    def _handle_analysis(self):
        form = self._parse_multipart_form()
        ticker = (form.get("ticker") or "AAPL").strip().upper()
        start_date = (form.get("start_date") or DEFAULT_START_DATE).strip()
        end_date = (form.get("end_date") or DEFAULT_END_DATE).strip()
        source = (form.get("source") or "demo").strip()

        csv_path = None
        if source == "csv":
            file_info = form.get("csv_file")
            if not file_info:
                raise ValueError("Upload a CSV file when using CSV mode.")
            filename, data = file_info
            suffix = os.path.splitext(filename or "upload.csv")[1] or ".csv"
            os.makedirs(UPLOADS_DIR, exist_ok=True)
            with tempfile.NamedTemporaryFile(delete=False, dir=UPLOADS_DIR, suffix=suffix) as tmp:
                tmp.write(data)
                csv_path = tmp.name

        result = run_analysis_pipeline(
            ticker=ticker,
            start_date=start_date,
            end_date=end_date,
            source=source,
            csv_path=csv_path,
        )
        return build_response_payload(result)

    def _parse_multipart_form(self):
        ctype = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in ctype:
            raise ValueError("Invalid form submission.")

        boundary_token = ctype.split("boundary=")[-1].encode()
        content_length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(content_length)
        boundary = b"--" + boundary_token

        fields = {}
        for part in raw.split(boundary):
            if not part or part in (b"--\r\n", b"--", b"\r\n"):
                continue

            part = part.strip(b"\r\n")
            headers_blob, _, body = part.partition(b"\r\n\r\n")
            header_text = headers_blob.decode("utf-8", errors="ignore")
            disposition = ""
            for line in header_text.split("\r\n"):
                if line.lower().startswith("content-disposition:"):
                    disposition = line
                    break

            if 'name="' not in disposition:
                continue

            name = disposition.split('name="', 1)[1].split('"', 1)[0]
            filename = None
            if 'filename="' in disposition:
                filename = disposition.split('filename="', 1)[1].split('"', 1)[0]

            body = body.rstrip(b"\r\n")
            if filename is not None and body:
                fields[name] = (filename, body)
            else:
                fields[name] = body.decode("utf-8", errors="ignore")

        return fields

    def _send_text(self, text, content_type, status=HTTPStatus.OK):
        data = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, payload, status=HTTPStatus.OK):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_file(self, file_path, content_type):
        with open(file_path, "rb") as handle:
            data = handle.read()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def build_response_payload(result):
    report = result["analysis_report"]
    returns = report["returns_analysis"]
    price = report["price_stats"]
    volume = report["volume_stats"]
    quality = result["quality_report"]

    charts = []
    for name, path in result["charts"].items():
        if path and os.path.exists(path):
            charts.append({"name": name, "url": f"/images/{os.path.basename(path)}"})

    report_preview = ""
    text_report_path = result["report_paths"]["text"]
    if os.path.exists(text_report_path):
        with open(text_report_path, "r", encoding="utf-8") as handle:
            report_preview = handle.read()

    data = result["enriched_data"].copy().tail(25)
    if "Date" in data.columns:
        data["Date"] = data["Date"].astype(str)
    preview_columns = list(data.columns[:10])
    preview_rows = []
    for _, row in data[preview_columns].iterrows():
        formatted = []
        for value in row.tolist():
            if isinstance(value, float):
                formatted.append(f"{value:.2f}")
            else:
                formatted.append(str(value))
        preview_rows.append(formatted)

    return {
        "ticker": result["ticker"],
        "data_origin": result["data_origin"],
        "headline_metrics": {
            "current_price": f"${result['headline_metrics']['current_price']:.2f}",
            "daily_change": f"{result['headline_metrics']['daily_change']:+.2f} ({result['headline_metrics']['daily_change_pct']:+.2f}%)",
            "trend": result["headline_metrics"]["trend"],
            "records": f"{result['headline_metrics']['records']} rows",
        },
        "signal_summary": {
            "sma_signal": result["signal_summary"]["sma_signal"],
            "rsi_signal": result["signal_summary"]["rsi_signal"],
            "bb_signal": result["signal_summary"]["bb_signal"],
            "rsi_value": str(result["signal_summary"]["rsi_value"]),
        },
        "overview_summary": {
            "ticker": result["ticker"],
            "source": result["data_origin"],
            "period": report["data_period"],
            "trend": report["trend"],
            "current_price": f"${price['current_price']:.2f}",
            "high_low": f"${price['highest_price']:.2f} / ${price['lowest_price']:.2f}",
            "average_price": f"${price['average_price']:.2f}",
            "total_return": f"{returns['total_return'] * 100:.2f}%",
            "volatility": f"{returns['volatility'] * 100:.2f}% annual volatility",
            "max_drawdown": f"{returns['max_drawdown'] * 100:.2f}%",
            "average_volume": f"{volume['average_volume']:,.0f}",
            "records": f"{quality['total_records']} records",
        },
        "charts": charts,
        "report_paths": [
            {"label": "Raw data CSV", "path": result["data_path"]},
            {"label": "Text report", "path": result["report_paths"]["text"]},
            {"label": "JSON report", "path": result["report_paths"]["json"]},
            {"label": "Indicators CSV", "path": result["report_paths"]["csv"]},
            {"label": "PDF report", "path": result["report_paths"]["pdf"]},
        ],
        "report_preview": report_preview,
        "data_preview": {
            "columns": preview_columns,
            "rows": preview_rows,
        },
    }


def run_server(host="127.0.0.1", port=8000):
    url = f"http://{host}:{port}"

    server = ThreadingHTTPServer((host, port), StockAnalyzerHandler)

    print(f"Stock Market Data Analyzer running at {url}")

    # 👉 Open browser automatically (after slight delay)
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    server.serve_forever()


if __name__ == "__main__":
    run_server()

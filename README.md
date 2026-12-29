# 888 URL to Markdown (888-url2md)

> **感謝原作者 (Acknowledgement)**: 本專案基於著名的 [Jina AI Reader (`jina-ai/reader`)](https://github.com/jina-ai/reader) 開源專案進行二次開發與增強。特別感謝 Jina AI 團隊打造優秀且強大的網頁轉 Markdown 引擎！

![](orca-paste-1786412619636-3f8c16d7-d443-4bf2-a8a6-a590eb770344.png)

![](orca-paste-1786412602143-e0add715-4984-4eb9-a636-d3f1ef26ecb0.png)



A high-performance Web Reader, Multi-URL Batch Crawling, and Web Search API service designed specifically for LLMs, RAG pipelines, and AI Agents. Converts web pages and search queries into clean Markdown or structured JSON.

Currently deployed at: [**create360.ai**](https://create360.ai) (or easily self-hosted).

---

## 🚀 核心特性 (Features)

1. **單頁 / 多網址併發批次抓取 (Multi-URL Batch Crawling)**
  - 支援 `GET /<URL>`、`POST /v1/batch`、`POST /batch` 以及 `POST /`（傳送 `urls` 陣列）。
  - **高併發處理**：同時併行抓取多個網址，顯著降低 LLM 工具調用的往返時間 (RTT)。
  - **獨立容錯 (Fault Isolation)**：單一網址失敗（如 404 或 DNS 錯誤）不會中斷整批請求，成功頁面依舊正常返回。
2. **即時 Web 搜尋 (Real-time Web Search &amp; SERP)**
  - 支援 `GET /s/<query>` 與 `GET /search?q=<query>`。
  - 內建開箱即用的 DuckDuckGo HTML SERP，完全免金鑰即可搜尋全球網頁與繁體中文內容並即時轉為 Markdown。
3. **Agent Skill &amp; 首頁自動教學 (Interactive `SKILL.md`)**
  - 訪問首頁 `GET /`（使用 Markdown/Text）或 `GET /skill.md` 時，自動提供標準的 `**SKILL.md` 說明文件**，教導首次訪問的 LLM 如何安裝與呼叫 `888-url2md` 工具。
4. **符合 `/llms.txt` 與 `/llms-full.txt` 最新標準 (llmstxt.org)**
  - 內建 `/llms.txt` 與 `/llms-full.txt` 端點，方便 AI Agent（如 Cursor, Windsurf, LangChain, LlamaIndex, OpenAI GPTs, Claude 等）在 Inference 階段自動識別與導覽網站能力。
5. **動態 Domain 參數化 (Dynamic Domain Detection)**
  - 自動偵測環境變數 (`PUBLIC_DOMAIN`, `BASE_URL`) 或 HTTP 請求 Header (`x-forwarded-host`, `Host`)，自動將說明文件與 JSON 內的網址替換為目前部署的域名（如 `https://create360.ai` 或 `http://localhost:3000`）。
6. **超極速多引擎文件轉譯 (High-Speed Multi-Engine Document Parser)**
  - 整合 Firecrawl 開源 Rust 文檔解析引擎 `@firecrawl/anydoc` 與高效排版轉譯管線。
  - 支援 PDF, Word (.docx/.doc), Excel (.xlsx/.xls), PowerPoint (.pptx/.ppt), EPUB, RTF, OpenDocument (ODT/ODS/ODP), CSV 等 14+ 種文件格式。
  - 提供 **&lt; 5ms 毫秒級解析超高速度**與統一高品質 GitHub-Flavored Markdown 輸出，大幅超越傳統 LibreOffice 轉換速度。
7. **Magika 本地檔案格式辨識 (Local File-Type Detection)**
  - 在 Docker build 階段內建固定版本的 Magika AI 模型，服務運行時從本地載入一次，不依賴模型下載網路。
  - 預設只對缺失或 generic `Content-Type` 的檔案校正類型；設定 `MAGIKA_VERIFY_DECLARED_TYPE=true` 可嚴格校驗所有宣告類型，未知類型維持既有 fallback。
8. **WebMCP 瀏覽器工具 (WebMCP Browser Tools)**
  - 在支援 WebMCP 的 Chrome 瀏覽器中，首頁會透過 `document.modelContext` 註冊 `search_web`、`read_web_page` 與 `read_web_pages` 唯讀工具。
  - 工具會回傳乾淨 Markdown，並同步更新首頁結果區；不支援 WebMCP 的瀏覽器維持原本表單功能。
9. **進階爬取與資料抽取 (Advanced Crawling & Extraction)**
  - 可用 CSS/XPath schema 直接抽取重複資料並回傳 `extracted` JSON。
  - 可選用 `contentFilter: "pruning"` 或 `"bm25"` 產生較精簡的 `fitMarkdown`。
  - 支援有上限的 BFS deep crawl、prefetch、session cookie 延續與 virtual scroll。
  - 長任務支援 `asyncJob`、進度查詢、取消與 HTTPS webhook。
10. **PaddleOCR 繁簡中英圖片與 PDF 文件辨識與高可用容錯叢集 (PaddleOCR PP-OCRv4 & Failover Cluster)**
  - 支援 `POST /api/ocr` 與首頁圖片辨識區，支援直接上傳圖片、貼上截圖（Ctrl+V / Cmd+V）以及原生 **PDF 文件 (`.pdf`)** 多頁光學辨識。
  - **PP-OCRv4 旗艦雙向引擎**：預設採用中英文雙向增強模型，精準辨識繁體中文、簡體中文、大小寫英文字母、數字與表格結構，並支援動態語系快取。
  - **二維幾何表格重建 (GFM Markdown Table Reconstruction)**：內建 2D 空間邊界分析與縱向通道（Gutters）偵測算法，自動將圖片、截圖與掃描 PDF 中的多欄多列數據精準轉換為標準 GitHub-Flavored Markdown 表格，告別單純逐行堆疊。
  - **繁體中文直排（豎排）閱讀流向重構 (Vertical Layout Reconstruction)**：自動識別直排排版（如台灣國小考卷、公文、古籍），依「文字由上至下、欄位由右至左」重新組裝，支援多層上下分欄切片（Multi-Tier Lane Segmentation）與語句跨欄折行黏合，杜絕橫向切片串接錯亂與直排假表格。
  - **多引擎文件轉換與 OCR 手動切換開關**：前端「文件轉換 (Document)」區提供「`[x] 啟用 OCR 圖片/掃描文件文字辨識`」開關；API 亦支援 Header `X-With-Ocr: true`、`X-Ocr: true` 或 Query `ocr=true` 顯式強制啟動 PaddleOCR。針對無文字圖層的純圖片型掃描 PDF（抽取字元 < 50），系統亦會自動平滑降級調用 OCR 引擎逐頁抽取並重構 Markdown 表格。
  - **高可用備援池（Failover Pool）**：支援以逗號分隔多個節點（`OCR_SERVICE_URLS`，如 `https://ocr.aiurl.tw,https://ocr2.aiurl.tw`），主節點異常自動平滑故障轉移。
  - **防驚群效應（Anti-Thundering Herd）**：內建 Single-Flight 請求合併、隨機抖動背景輪詢（Jittered Probing）與熔斷冷卻期（Circuit Breaker Cooldown）。
  - **動態特性探測**：節點在線時顯示圖片 OCR 區與 `/#ocr` 錨點，全部離線時隱藏該區。
11. **繁中與國際規則個資去識別化與 Clef 隱私防護引擎 (PII De-identification & Clef Privacy Shield)**
  - **全方位個資過濾與校驗**：內建台灣身分證字號 (TWID) 權重模數校驗、統一編號 (統編) 2023 最新 mod-5/10 演算校驗、台灣手機號碼 (`09xx`)、市內電話 (`02..08`)、台灣地址結構、百家姓與中文姓名上下文評估與停用詞過濾、公司名稱、電子郵件、IPv4/IPv6、國際信用卡 (Luhn 檢核)、美國 SSN、國際電話、IBAN (mod-97) 與出生日期檢驗。
  - **三種標記模式與統計保留**：支援隨機十六進位代碼可逆標記 (`code`, 如 `[姓名:王8f2a1b]`)、類別標記 (`category`, 如 `[姓名]`) 與符號遮罩 (`mask`, 如 `○○○`)；支援統計保留模式（保留姓氏、身分證首兩碼、電信前綴，便於分析）。
  - **RFC 4180 CSV 映射表與無損還原**：輸出標準 CSV 對照表，支援憑表無損還原原始文本。
  - **3 級容錯 Clef / Jev System One 隱私評估客戶端**：支援三階層自動故障轉移（自建 Clef-Flash <200ms -> 備援 Clef-Flash-Q4 -> TypeSafe Jev），深度評估未脫敏文本個資暴露風險與去識別化完整度評分。
  - **純後端 API 與爬蟲/文檔無縫整合**：提供 `POST /api/deid`、`POST /api/deid/score`、`POST /api/deid/restore`；所有網頁抓取與文件解析皆可透過 `?deid=true` 或 Header `X-Deidentify: true` 一鍵啟用個資脫敏。
12. **PaperPilot Pure-Rust PDF & OCR 側車微服務整合 (PaperPilot Rust Engine Integration)**
  - **純 Rust 高效能 PDF 轉 Markdown**：透過 HTTP/REST 介接 [PaperPilot Gateway](https://github.com/KrushnaVardhanReddy/PaperPilot)（基於 Axum），支援 Tika 4 相容端點 `/tika/json/md` 與 `/tika/text`，以 Rust `pdf_oxide` / `lopdf` 即時抽取結構化表格與佈局感知 Markdown。
  - **雙軌優先與智慧降級**：配置 `PAPERPILOT_ENDPOINT` 時自動啟用；若未配置或連線異常，系統自動平滑無縫回退至內建 `AnyDoc`、`pdfjs-dist` 與 PaddleOCR 微服務，確保高可用性與 100% 向下相容。
  - **微服務能力與監控**：支援 `GET /api/paperpilot/status` 與 `GET /api/capabilities` 動態回報節點連線健康狀態與延遲。

---

## 🐳 Docker 安裝與部署 (Docker Deployment)

本專案提供多種 Docker 安裝與部署方式，可直接使用 GHCR (GitHub Container Registry) 預建映像檔或自原始碼構建。Production Compose 會由 Watchtower 每 60 秒檢查 `url2md` scope 的 image 更新。

### 1. 使用 GHCR 預建映像檔 (Quickstart via GHCR)

```bash
# 1. 從 GitHub Container Registry 拉取最新 (latest) 映像檔
docker pull ghcr.io/tbdavid2019/888-url2md:latest

# 2. 啟動容器 (對外 Port 8081，設定公開域名)
docker run -d \
  --name 888-url2md \
  -p 8081:8081 \
  --security-opt seccomp=unconfined \
  --restart always \
  -e PUBLIC_DOMAIN='https://create360.ai' \
  ghcr.io/tbdavid2019/888-url2md:latest
```

### 2. 從原始碼本地構建與運行 (Build from Source)

```bash
# 1. 複製儲存庫
git clone https://github.com/tbdavid2019/888-url2md.git
cd 888-url2md

# 2. 構建 Docker 映像檔
# Docker build 會下載並驗證固定版本的 Magika 模型，封裝在映像檔內
docker build -t 888-url2md:latest .

# 3. 啟動容器
docker run -d \
  --name 888-url2md \
  -p 8081:8081 \
  --security-opt seccomp=unconfined \
  --restart always \
  -e PUBLIC_DOMAIN='https://create360.ai' \
  888-url2md:latest
```

### 3. Docker Compose 部署指南

```yaml
version: '3.8'

services:
  888-url2md:
    image: ghcr.io/tbdavid2019/888-url2md:latest
    container_name: 888-url2md
    ports:
      - "8081:8081"
    security_opt:
      - seccomp:unconfined
    restart: always
    environment:
      - PUBLIC_DOMAIN=https://create360.ai
      - PORT=8081
```

### 4. 主要環境變數說明 (Environment Variables)

| 環境變數 | 說明 | 預設值 / 範例 |
| :--- | :--- | :--- |
| `PUBLIC_DOMAIN` | 服務對外公開主機域名（用於產出連結與 SKILL.md 自動代入） | `https://create360.ai` |
| `PORT` | 服務內部監聽 Port | `8081` (或 `8080`) |
| `MAGIKA_ENABLED` | 是否啟用本地 Magika 檔案格式校正（Docker 預設啟用） | `false`（Docker 為 `true`） |
| `MAGIKA_VERIFY_DECLARED_TYPE` | 是否嚴格重新校驗所有已宣告的 `Content-Type`（會增加每個檔案的 inference 成本） | `false` |
| `MAGIKA_MODEL_DIR` | Magika 本地模型目錄 | `/app/assets/magika/standard_v3_3` |
| `SERPER_SEARCH_API_KEY` | (可選) Serper.dev API 搜尋金鑰；若未設定則自動啟用免費 DuckDuckGo / Bing SERP 引擎 | 無 (預設免 Key) |
| `REQUEST_LOG_ENABLED` | (SRE 選填) 是否啟用請求日誌與防濫用 SQLite WAL 記錄 | `false` (設為 `true` 啟用) |
| `LOG_DB_PATH` | (SRE 選填) SQLite 日誌資料庫檔案路徑 | `/app/data/logs.sqlite` |
| `LOG_RETENTION_DAYS` | (SRE 選填) 日誌保留天數（每日定時自動清理過期數據） | `7` (天) |
| `RATE_LIMIT_ENABLED` | (SRE 選填) 是否啟用每分鐘 IP 頻率限制 | `false` |
| `RATE_LIMIT_MAX_PER_MINUTE` | (SRE 選填) 單一 IP 每分鐘最大請求次數（超過回傳 429） | `60` |
| `RATE_LIMIT_EXEMPT_IPS` | (SRE 選填) 白名單 IP（逗號分隔，不限流） | `127.0.0.1,::1` |
| `BLOCKED_IPS` | (SRE 選填) 永久黑名單 IP（逗號分隔，直接拒絕 403） | 範例：`1.2.3.4,5.6.7.8` |
| `BLOCKED_DOMAINS` | (SRE 選填) 禁止抓取的目標網域（逗號分隔，拒絕 403） | 範例：`malicious.com,bad-site.org` |
| `ADMIN_API_KEY` | (SRE 選填) 統計與日誌 API 認證金鑰（透過 `X-Admin-Key` 驗證） | 自訂密碼（未設定則無需認證） |
| `S3_LOG_BACKUP_ENABLED` | (SRE 選填) 是否啟用每日日誌自動上傳備份至 S3 / Cloudflare R2 | `false` (設為 `true` 啟用) |
| `S3_LOG_BUCKET` | (SRE 選填) S3 / Cloudflare R2 儲存桶名稱 | 範例：`my-log-bucket` |
| `S3_LOG_ENDPOINT` | (SRE 選填) S3 / R2 API 端點 | `https://<account_id>.r2.cloudflarestorage.com` |
| `S3_LOG_REGION` | (SRE 選填) S3 區域代碼 | `us-east-1` |
| `S3_LOG_ACCESS_KEY_ID` | (SRE 選填) S3 / R2 Access Key ID | 填入金鑰 |
| `S3_LOG_SECRET_ACCESS_KEY` | (SRE 選填) S3 / R2 Secret Access Key | 填入金鑰 |
| `S3_LOG_PREFIX` | (SRE 選填) 上傳路徑前綴 | `url2md-logs/` |
| `OCR_SERVICE_URLS` | (選填) PaddleOCR 叢集端點（逗號分隔，依序容錯備援） | 範例：`https://ocr.aiurl.tw,https://ocr2.aiurl.tw` |
| `OCR_TIMEOUT_MS` | (選填) 單次 OCR 請求逾時時間（毫秒） | `120000` (120 秒／2 分鐘) |
| `OCR_HEALTH_TIMEOUT_MS` | (選填) 單次健康檢查探測逾時（毫秒） | `2000` (2 秒) |
| `OCR_POLL_INTERVAL_MS` | (選填) 背景探測間隔時間（毫秒） | `30000` (30 秒) |
| `OCR_SECRET_KEY` | (選填) OCR 微服務 API Key（透過 `X-API-Key` 傳遞） | 自訂密鑰 |
| `PAPERPILOT_ENDPOINT` | (選填) PaperPilot Gateway 端點 URL（純 Rust PDF/OCR 引擎） | 範例：`http://localhost:7823` 或 `http://paperpilot:7823` |
| `PAPERPILOT_ENABLED` | (選填) 是否啟用 PaperPilot 優先處理 PDF | `true` / `false`（預設：設定端點時為 `true`） |
| `PAPERPILOT_TIMEOUT_MS` | (選填) PaperPilot 單次請求逾時（毫秒） | `120000` (120 秒／2 分鐘) |
| `PDF_MAX_PAGES` | (選填) PDF 頁面抽取與 OCR 最大處理頁數 | `500` (預設 500 頁，支援 1~1000 頁) |
| `BODY_PARSER_LIMIT` | (選填) 檔案上傳與請求 Body 大小限制 | `256mb` (256MB) |
| `CLEF_PRIMARY_URL` | (選填) 自建 Clef-Flash 主要評估端點 | `https://clef.create360.ai/v1/systemone` |
| `CLEF_FALLBACK_URL` | (選填) 自建 Clef-Flash-Q4 次要備援端點 | `https://clef.aiurl.tw/v1/systemone` |
| `TYPESAFE_API_URL` | (選填) TypeSafe Jev 官方服務端點 | `https://api.typesafe.ai/v1/systemone` |
| `TYPESAFE_API_KEY` | (選填) TypeSafe / Jev API Key（亦可設為 `JEV_API_KEY`） | `your_typesafe_api_key_here` |

---

### 4.1 Moli 優先與 Chrome 備援

Docker 映像檔內建固定版本 Moli v1.1.37（amd64 / arm64），下載時驗證 SHA-256，並保留第三方授權文件。`MOLI_ENABLED=true` 時，需要瀏覽器渲染的網頁先使用 Moli，遇到引擎或協定故障、逾時或缺少可用快照時，再排入 Chrome，最多一次。HTTP／靜態 HTML 和檔案轉換仍走原有快速路徑。SERP 專用瀏覽器操作使用 Chrome，與備援擷取共用 Chrome 容量。

Moli 以自管程序啟動，只監聽容器內 `127.0.0.1`；既有私有網路封鎖政策同步套用到 Moli。Moli 使用原生網路流程與 CDP 事件觀察，透過 transport 封鎖私有地址與限制連線；發現禁止網域或濫用時關閉該頁面。每請求代理、截圖、虛擬捲動、隱形元素幾何處理與自訂 viewport 使用 Chrome。一般 Moli 文字擷取不執行實際 layout/paint，也不產生截圖；圖片和字型資源仍供文字快照使用。這避免深 DOM renderer 崩潰，並避開 mutation 後的過期 geometry。Chrome 採共用啟動程序，避免大量失敗請求同時啟動多個瀏覽器。設定 `MOLI_ENABLED=false` 可切回 Chrome。

| 變數 | 用途 | 預設值 |
| :--- | :--- | :--- |
| `MOLI_ENABLED` | Moli 優先與 Chrome fallback | 獨立執行 `false`；Docker `true` |
| `MOLI_EXECUTABLE_PATH` | Moli 執行檔位置 | `moli`；Docker `/opt/moli/moli` |
| `MOLI_PORT` | 容器內 CDP loopback port | `9222` |
| `MOLI_CONCURRENCY` / `MOLI_QUEUE_SIZE` | Moli 同時頁面數／排隊數 | `4` / `32` |
| `CHROME_CONCURRENCY` / `CHROME_QUEUE_SIZE` | Chrome 同時頁面數／排隊數 | `2` / `16` |
| `CHROME_START_INTERVAL_MS` | Chrome 頁面開始間隔；另加 0–250 ms jitter | `250` |
| `CHROME_STARTUP_TIMEOUT_MS` | Chrome 共用冷啟動上限；逾時關閉啟動程序 | `10000` |
| `BROWSER_QUEUE_TIMEOUT_MS` | 兩個引擎最長排隊時間 | `5000` |
| `MOLI_TIMEOUT_MS` | Moli 單次嘗試上限，亦受共同預算限制 | `15000` |
| `MOLI_FAILURE_THRESHOLD` / `MOLI_COOLDOWN_MS` | 連續引擎失敗熔斷門檻／冷卻時間；冷卻另加 jitter | `3` / `30000` |
| `MOLI_STARTUP_TIMEOUT_MS` / `MOLI_PROTOCOL_TIMEOUT_MS` | Moli 啟動／CDP 指令逾時 | `5000` / `10000` |

瀏覽器階段共用 `X-Timeout`／`timeout` 預算，未指定時為 30 秒。Moli 最多使用剩餘預算的 60%，亦受 `MOLI_TIMEOUT_MS` 上限限制；Chrome 使用剩餘時間，亦包含等待啟動與排隊。首份可用快照送出後，後續錯誤直接回報，保留串流順序。安全／參數錯誤、一般 HTTP 錯誤結果與引擎排隊過載沿原有錯誤路徑處理。

**驚群控制**：Chrome 備援受併發、開始速率、有限佇列及排隊逾時限制；Moli 熔斷後仍依相同 Chrome 配額處理，恢復時只允許一個探測請求。排隊滿載或逾時時，既有快取／side-load 備援可提供結果，否則回傳 HTTP 503（`50303`）資源不足錯誤。這些上限適用每個 Node 程序／容器；三個實例使用預設值時，總 Chrome 上限為 6 頁、Moli 為 12 頁。跨實例共享配額需另設協調服務。

**Moli 版本更新**：先檢查上游 release notes 與已知 issue，再取得 amd64、arm64 發行檔並核對 SHA-256。將版本 URL 與兩個 checksum 一起更新到 `scripts/install-moli.sh`，更新本文件與 ADR/CHANGELOG，並在遠端隔離容器執行建置、單元/API 回歸、HTTPS、Moli 文字擷取、Chrome 視覺路由與冷啟動故障備援 smoke。合併到 `main` 後，GitHub Actions 建置多架構映像並更新 GHCR `latest`；三個主機上的 Watchtower 依序偵測映像並重建服務。部署後核對三台映像 digest、應用版本及公開端點。若新版回歸失敗，將安裝腳本版本與 checksum 還原到上一版後重新建置推送；緊急時可設定 `MOLI_ENABLED=false`，讓瀏覽器工作改走 Chrome。

**每週自動檢查與推送**：GitHub Actions 每週一 11:17（台北時間）透過 [moli-upstream.yml](.github/workflows/moli-upstream.yml) 查詢 Moli 最新 stable release、Node.js 26.x 與相容 npm 套件（`dependencies` / `devDependencies` / `overrides`，自動略過跨主版與固定相依如 `tar`、`typescript`）。發現更新後，工作流程驗證 Moli amd64 / arm64 的 SHA-256 與 ELF 架構，更新相關 pin、CalVer 與 `CHANGELOG.md`，執行 `lint`、建置、單元/API/腳本/OCR 回歸、多架構候選映像建置及瀏覽器 smoke，全部通過後自動 commit 並 push 至 `main`，隨即觸發 `oss-image.yml` 發布 GHCR `latest` 與 Docker Hub 映像；可用 `workflow_dispatch` 手動觸發，失敗時會自動開立告警 Issue。GitHub Actions 的排程在高流量時可能延後。

`node scripts/smoke-browser-https.cjs` 另外驗證正式私有網路政策下的公開 HTTPS 擷取與 Moli 路由。

遠端隔離容器驗證：先執行 `npm run build`、單元測試與 API 回歸測試，再執行 `node scripts/smoke-browser-fallback.cjs`；以 `EXPECTED_BROWSER=chrome MOLI_EXECUTABLE_PATH=/missing/moli node scripts/smoke-browser-fallback.cjs` 驗證 Moli 故障與併發 Chrome fallback。測試腳本只在測試程序允許私有網路，以存取容器內 fixture。

### 5. SRE 防濫用監控、日誌統計與 DuckDB 分析 (Anti-Abuse & Analytics)

當 SRE 啟用 `REQUEST_LOG_ENABLED=true` 時，系統會透過高效能 SQLite WAL (Write-Ahead Logging) 模式非同步寫入請求日誌，零延遲影響 API 回應，並提供完整的防濫用控制、即時統計與資料分析介面：

#### **A. 即時統計彙總端點 (`GET /api/stats`)**
支援 `range` 參數（可指定 `1h`、`24h`、`7d`、`30d` 或秒數）與 `top` 榜單筆數：
```bash
curl -H "X-Admin-Key: <ADMIN_API_KEY>" "https://create360.ai/api/stats?range=24h&top=10"
```
回傳結構範例：
```json
{
  "timeRangeMs": 86400000,
  "since": "2026-09-01T04:00:00.000Z",
  "totalRequests": 15420,
  "uniqueIps": 320,
  "errorCount": 18,
  "errorRatePercent": 0.12,
  "avgDurationMs": 145,
  "totalResponseBytes": 48291040,
  "topIps": [
    { "ip": "114.34.20.15", "count": 2840, "errorCount": 2, "avgDurationMs": 110, "lastSeen": "2026-09-02T03:55:12.000Z" }
  ],
  "topTargetDomains": [
    { "domain": "github.com", "count": 4200 },
    { "domain": "en.wikipedia.org", "count": 1850 }
  ],
  "topEndpoints": [
    { "endpoint": "/https://github.com", "count": 4200 },
    { "endpoint": "/v1/batch", "count": 850 }
  ],
  "statusCodeDistribution": { "200": 15402, "404": 12, "429": 6 }
}
```

#### **B. 最近日誌與異常查詢 (`GET /api/stats/logs`)**
支援分頁與多維度過濾（`limit`、`offset`、`ip`、`domain`、`status`、`errorsOnly`）：
```bash
# 查詢最近 50 筆 4xx / 5xx 錯誤請求
curl -H "X-Admin-Key: <ADMIN_API_KEY>" "https://create360.ai/api/stats/logs?limit=50&errorsOnly=true"

# 依特定 IP 查詢歷史日誌
curl -H "X-Admin-Key: <ADMIN_API_KEY>" "https://create360.ai/api/stats/logs?ip=114.34.20.15&limit=20"
```

#### **C. 匯出日誌與手動 S3 備份觸發**
- **匯出 NDJSON 格式**：`GET /api/stats/export?format=ndjson&limit=5000`
- **手動觸發昨日日誌上傳 S3**：`POST /api/stats/backup`

#### **D. DuckDB 零成本資料湖分析**
日誌儲存於 SQLite（掛載在主機 `./data/logs.sqlite`），SRE 可隨時在終端使用 DuckDB 進行秒級複雜分析，不需額外架設重量級資料庫：
```bash
# 1. 分析今日各小時請求量分佈
duckdb -c "
  INSTALL sqlite; LOAD sqlite;
  SELECT strftime(created_at, '%Y-%m-%d %H:00') as hour, COUNT(*) as reqs, AVG(duration_ms) as avg_ms
  FROM sqlite_scan('data/logs.sqlite', 'request_logs')
  GROUP BY 1 ORDER BY 1 DESC LIMIT 24;
"

# 2. 找出高頻抓取失敗的異常 IP（潛在攻擊者）
duckdb -c "
  INSTALL sqlite; LOAD sqlite;
  SELECT ip, COUNT(*) as total, SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) as errors
  FROM sqlite_scan('data/logs.sqlite', 'request_logs')
  GROUP BY ip HAVING total > 50 AND errors > 10
  ORDER BY errors DESC;
"
```

#### **E. 2md.aiurl.tw Grafana 請求監控**
在既有 Grafana 的 `2md.aiurl.tw` 資料夾提供獨立 dashboard。主機 Telegraf 每分鐘以唯讀方式彙總 SQLite request log，寫入既有 InfluxDB `telegraf` bucket；監控內容包含 HTTP request 數、批次目標數、狀態碼、錯誤率、延遲秒數與網域排行；網域表格逐列顯示網域及其請求數或平均延遲。資料只保留彙總欄位，不匯入原始 IP、完整 URL、User-Agent 或錯誤訊息。SQLite 保留期間目前為 7 天，dashboard 可查詢已回填資料與之後的 Influx 時序資料。批次請求的網域歸屬沿用記錄中的第一個 URL，批次總目標數另行統計。

## 📖 API 使用指南 (Usage)

### 1. 單網址抓取 (Single URL Reading)

**GET 方式**：在網址前加上服務域名（支援隨日期變化的動態網址，如 `/post/YYYY-MM-DD`）

```bash
curl 'https://create360.ai/https://podcast.david888.com/post/2026-08-09'
```

**POST 方式**：傳送 JSON Payload

```bash
curl -X POST 'https://create360.ai/' \
  -H 'Content-Type: application/json' \
  -d '{"url": "https://podcast.david888.com/post/2026-08-09"}'
```

---

### 1.5 結構化資料抽取 (Structured Data Extraction - 零 Token 消耗)

在 Request Body 傳入 `extraction` 定義 CSS 或 XPath 規則，由後端 DOM 直接解析，**無需呼叫外部 LLM，耗時僅數毫秒**：

```bash
curl -X POST 'https://create360.ai/' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -d '{
    "url": "https://example.com/products",
    "extraction": {
      "type": "css",
      "baseSelector": ".product-card",
      "fields": [
        {"name": "title", "selector": "h3.title", "type": "text"},
        {"name": "price", "selector": ".price", "type": "number"},
        {"name": "link", "selector": "a.buy-btn", "type": "attribute", "attribute": "href"}
      ]
    }
  }'
```

- 回應的 `data.extracted` 欄位將直接包含結構化 JSON 物件陣列。

若網站會改版，可明確啟用 adaptive selector。系統會將成功命中的 CSS 元素特徵以網域與識別名稱隔離保存；下次原 selector 找不到時，只有在候選信心度足夠且沒有相近歧義候選時才會重新定位：

```json
{
  "url": "https://example.com/products",
  "adaptive": true,
  "adaptiveId": "product-card",
  "adaptiveThreshold": 0.7,
  "extraction": {
    "type": "css",
    "baseSelector": ".product-card",
    "fields": [{"name": "title", "selector": "h3.title"}]
  }
}
```

- Adaptive extraction 目前只套用於 CSS 結構化抽取，預設關閉；不會自動改寫一般 `X-Target-Selector`。

### 1.6 Fit Markdown 與 BM25 關鍵詞過濾 (Token 成本縮減)

針對巨型網頁、長文檔或 RAG 場景，可傳入 `contentFilter` 或 `contentQuery`（亦可透過 Header `X-Content-Filter: bm25` 與 `X-Content-Query: ...` 啟用）：

```bash
curl -X POST 'https://create360.ai/' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -d '{
    "url": "https://example.com/financial-report",
    "contentFilter": "bm25",
    "contentQuery": "quarterly revenue EBITDA guidance"
  }'
```

- 回應的 `data.fitMarkdown` 將僅包含與查詢詞高度相關的段落，有效降低後續傳給 LLM 時的 Prompt Token 費用。原始全文保留於 `data.rawMarkdown`。

### 1.7 有上限的深度爬取 (Bounded BFS Deep Crawl)

指定網域範圍與最大爬取頁數，依序抓取站內關聯頁面：

```bash
curl -X POST 'https://create360.ai/' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -d '{
    "url": "https://docs.example.com",
    "deepCrawl": {
      "maxDepth": 2,
      "maxPages": 10,
      "allowedDomains": ["docs.example.com"],
      "includePatterns": ["*guide*", "*api*"],
      "concurrency": 3,
      "concurrencyPerDomain": 2,
      "autoThrottle": true
    }
  }'
```

- 服務具備深度與頁數上限保護，避免無限制遞迴爬取整個網站。
- `concurrency` 上限為 20，`concurrencyPerDomain` 上限為 10；未設定時仍以串行模式執行。
- `autoThrottle: true` 會依回應延遲與 403/429 阻擋結果動態調整每網域間隔；可用 `startDelayMs`、`maxDelayMs` 與 `targetConcurrency` 調整。

### 1.8 非同步任務隊列與 Webhook (Async Job & HTTPS Webhook)

處理多頁面深度爬取或耗時較長的任務時，可啟用 `asyncJob: true` 避免 HTTP 連線逾時：

```bash
curl -X POST 'https://create360.ai/' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -d '{
    "url": "https://docs.example.com",
    "asyncJob": true,
    "deepCrawl": {"maxDepth": 2, "maxPages": 20},
    "webhook": {"url": "https://hooks.example.com/crawl-complete"}
  }'
```

- **查詢、取消與恢復**：伺服器立即回傳 `jobId` 與專屬的 `accessToken`。後續以 `X-Job-Token: <accessToken>` Header 搭配 `GET /jobs/{jobId}` 查詢進度，以 `POST /jobs/{jobId}/cancel` 取消任務，或以 `POST /jobs/{jobId}/resume` 從最近 checkpoint 繼續已取消任務。
- **Webhook 回調**：任務完成時自動發送 HTTPS POST 至指定的 Webhook 端點（內建 SSRF 內網安全防護）。

非同步回應的欄位位於 `data` 內：

```json
{"code":200,"status":20000,"data":{"id":"crawl_...","status":"running","accessToken":"...","statusUrl":"/jobs/crawl_..."}}
```

LLM 應每 2–5 秒以 `GET /jobs/{data.id}` 搭配 `X-Job-Token: {data.accessToken}` 輪詢，讀取 `data.status` 與完成後的 `data.result`。`cancel` 和 `resume` 都必須使用 `POST`；不要把 token 放進 URL，也不要在原工作仍執行時重送原始 POST。

### 1.9 隱形元素過濾與 Cookie 延續 (Detach Invisibles & Session Continuity)

- **過濾隱形節點**：傳入 `"detachInvisibles": true`（或帶入 Header `X-Detach-Invisibles: true`）可在產生 Markdown 與 DOM 快照前徹底剔除 `display:none` 及隱藏節點。
- **Session Cookie 延續**：傳入 `"sessionId": "my-session-uuid"`（或 Header `X-Session-Id`）可在同一工作階段的多個請求間自動保留與共享 Cookie。
- **動態虛擬滾動**：傳入 `"virtualScroll": true`（可搭配 `scrollCount` 與 `scrollWait`）自動滾動觸發懶加載或無限滾動網頁。

### 1.10 爬蟲等待時間（Timeout）與 Fallback 階梯防護：避免驚群效應 (Thundering Herd Problem)

在構建 AI Agent、RAG 檢索管線或搜尋系統時，開發者常會串接多層爬蟲備援架構（例如：`888-url2md` ➔ `Jina Reader` ➔ `Crawl4AI`，或反向串接）。

> [!WARNING]
> **切勿將爬蟲等待時間（Client Timeout）設定過短！**
> 若將第一層或中間層爬蟲的等待時間設得太過激進（例如僅等待 3~5 秒）：
> 1. **過早中斷 (Premature Aborts)**：現代動態網頁（SPA、複雜 DOM、Client-side JS 渲染、Cloudflare 驗證挑戰）通常合法需要 8~20 秒才能完整加載。過短的 Timeout 會導致請求在即將完成前被客戶端強行中斷。
> 2. **驚群效應與雪崩式 Fallback (Thundering Herd & Cascading Failover Storm)**：當多個併發請求同時在第一層 Timeout，這些請求會**在同一瞬間全部湧向最後一層 Fallback 爬蟲**。
> 3. **終端爬蟲癱瘓**：最後一層備援爬蟲（如 Crawl4AI 或 888-url2md）將瞬間承受巨大流量尖峰，導致無頭瀏覽器連線池（Browser Pool）耗盡、記憶體衝頂、觸發 Rate Limit 或 Token 預算耗盡，最終造成整個檢索系統全面停擺。
> 4. **運算資源重複浪費**：被中斷的前層爬蟲背景可能仍在消耗 CPU/RAM 進行渲染，而後層爬蟲又重複執行相同任務。

#### **建議設定與最佳實踐**：
- **標準網頁抓取**：客戶端 Timeout 與 Header `X-Timeout` 建議設定 **至少 15 ~ 30 秒**（例如 `X-Timeout: 30`）。
- **動態 SPA / 重度 JavaScript 網站**：建議設定 **30 ~ 45 秒**，確保 DOM 變更與網路空閒（Network Idle）完成。
- **大文件 / 多頁深度爬取 (Deep Crawl)**：建議設定 **45 ~ 60 秒以上**，或啟用非同步任務模式 (`"asyncJob": true`) 搭配 Webhook，避免維持長連線 HTTP。
- **退避與隨機抖動 (Exponential Backoff with Jitter)**：串接多爬蟲 Fallback 時，切勿在失敗時立即同時轉發，應加上隨機延遲（Jitter, 如 200ms ~ 800ms），打散請求洪峰。
- **熔斷機制 (Circuit Breaker)**：若特定目標網站因停機或強烈反爬導致連續 Timeout，應觸發熔斷，避免源源不絕的請求衝垮最後的 Fallback 節點。

### 1.11 圖片與 PDF OCR 文字與表格轉譯 (PaddleOCR PP-OCRv4)

當配置 `OCR_SERVICE_URLS` 且叢集節點在線時，可直接辨識圖片與 PDF 文件並轉譯為乾淨 Markdown：

#### **A. 透過 API 辨識本機圖片與 PDF 文件 (`POST /api/ocr` 或 `POST /v1/ocr`)**
- **支援格式**：支援常見圖片（`.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`, `.tiff`）以及原生多頁 **PDF 文件 (`.pdf`)**。
- **繁體中文直排（豎排）閱讀流向重構**：自動偵測國小考卷、古籍與公文等直排排版（Bounding Box 高度大於寬度佔優勢），依據「文字由上至下、欄位由右至左」重新組配閱讀順序，支援多層上下分欄切片（Multi-Tier Lane Segmentation）與語句跨欄折行黏合，杜絕將直排欄位誤判為假表格。
- **檔案大小限制**：最高支援 **50MB** 上傳（支援視網膜超高解析度 PNG 截圖、多百萬畫素掃描件與多頁 PDF 文件；Nginx 與後端微服務均已配置 50MB 傳輸通道）。
- **純前端直連 (CORS)**：已全域啟用 CORS，前端 SPA（React, Vue, Vite, Next.js, BlockNote 編輯器）可直接在瀏覽器以 `fetch` 呼叫。

```bash
# 上傳本機圖片檔並直接取得乾淨 Markdown (Accept: text/plain 或 Accept: text/markdown)
curl -X POST "https://create360.ai/api/ocr" \
  -H "Accept: text/plain" \
  -F "file=@screenshot.png"

# 取得包含每一行座標 (box)、信心度、來源頁碼 (page，多頁 PDF 或降級解析時提供)、完整 Markdown、純淨表格 (data.tableMarkdown) 與獨立表格陣列 (data.tables) 之 JSON 結果 (Accept: application/json)
curl -X POST "https://create360.ai/api/ocr" \
  -H "Accept: application/json" \
  -F "file=@invoice.jpg"
# 注意：data.markdown 保留完整 OCR；BlockNote 等編輯器請優先使用 data.tableMarkdown，未偵測到表格時為 null。

# 表格專用模式 (mode=table)：僅回傳純淨 GFM 表格；未偵測到表格時回傳空字串，不回退全文 OCR
curl -X POST "https://create360.ai/api/ocr?mode=table" \
  -H "Accept: text/markdown" \
  -F "file=@table-screenshot.png"
```

#### **B. 查詢服務能力、規格限制與節點狀態 (`GET /api/capabilities`)**
```bash
# 查詢伺服器能力、OCR 叢集、PaperPilot 狀態與動態規格限制 (頁數/檔案尺寸)
curl -s "https://create360.ai/api/capabilities" | jq .
# 僅查詢規格限制 (limits: maxPages / maxFileSize)
curl -s "https://create360.ai/api/capabilities" | jq .limits
```

---

### 1.12 個資去識別化、隱私評估與還原 API (PII De-identification & Privacy Shield)

#### **A. 執行個資去識別化 (`POST /api/deid` 或 `POST /v1/deid`)**
支援台灣格式 7 項（中文姓名、台灣身分證字號、手機號碼、市話號碼、台灣地址、公司／組織名稱、統一編號）、國際與通用格式 8 項（電子郵件、國際電話、信用卡號、美國 SSN、IBAN 國際銀行帳號、IPv4/IPv6 位址、出生日期）與自訂 RegExp 規則；支援 5 種標記模式（`code`、`label`、`blank` `○○○`、`asterisk` `***`、`smart` `OO/***`）與 15 類別獨立保留策略：

```bash
# 預設 code 標記模式，啟用部分保留與 AI 隱私完整度評分 (回傳 JSON)
curl -X POST "https://create360.ai/api/deid" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "立契約人：王小明（身分證字號：A123456789），聯絡電話：0912-345-678，公司為宏達實業股份有限公司（統一編號：04595257），電子信箱：user@example.com。",
    "mode": "code",
    "retentionMode": "preview",
    "score": true
  }'

# 使用 smart 智慧遮罩模式 (王OO、A12******9、0912-***-678、台北市信義區***) 或 asterisk 星號遮蔽 (***)
curl -X POST "https://create360.ai/api/deid" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "立契約人：王小明（身分證：A123456789，手機：0912-345-678，地址：台北市信義區市府路45號）",
    "mode": "smart",
    "retentionMode": "preview"
  }'

# 查詢內建 15 條台灣與國際偵測規則清單
curl -s "https://create360.ai/api/deid/rules"
```

#### **B. AI 隱私暴露風險評估 (`POST /api/deid/score`)**
```bash
curl -X POST "https://create360.ai/api/deid/score" \
  -H "Content-Type: application/json" \
  -d '{"text": "這是未脫敏的機密文件，包含客戶身分證 A123456789 與電話 0912-345-678。"}'
```

#### **C. 憑 CSV 編碼對照表還原原始文本 (`POST /api/deid/restore`)**
```bash
curl -X POST "https://create360.ai/api/deid/restore" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "立契約人：[姓名:王8f2a1b]（身分證字號：[身分證:A14c1d2e]）。",
    "csv": "code,category,original,replacement\n8f2a1b,姓名,王小明,[姓名:王8f2a1b]\n4c1d2e,身分證,A123456789,[身分證:A14c1d2e]"
  }'
```

#### **D. 網頁抓取與文檔解析一鍵脫敏 (`?deid=true`)**
在任何單網址、批次網址或 AnyDoc 文檔解析請求中加入 `deid=true` 或 Header `X-Deidentify: true`：
```bash
# 抓取網頁並自動過濾 PII
curl "https://create360.ai/https://example.com/contact?deid=true"

# 上傳文檔並去識別化
curl -X POST "https://create360.ai/?deid=true" \
  -F "file=@customer-agreement.pdf"
```

---

### 2. 即時 Web 搜尋 (Real-time Web Search)

本服務提供兩種靈活的 Web 搜尋呼叫方式，皆會自動進行 Web 搜尋並將最相關結果轉譯為乾淨的 Markdown：

#### **A. 路徑式搜尋 (Path-based Search)**

直接將關鍵字放在 `/s/` 路徑後方（支援 URL 編碼）：

```bash
curl 'https://create360.ai/s/%E5%8F%B0%E7%A9%8D%E9%9B%BB'
# 或搜尋英文
curl 'https://create360.ai/s/NVIDIA'
```

#### **B. Query 參數式搜尋 (Query-based Search)**

使用標準 `?q=` 查詢參數：

```bash
curl 'https://create360.ai/search?q=%E8%98%8B%E6%9E%9C%E5%85%AC%E5%8F%B8'
# 或
curl 'https://create360.ai/search?q=TSMC'
```

---

### 3. 多網址批次抓取 (Multi-URL Batch Reading)

傳送包含 `urls` 陣列的 JSON 至 `/v1/batch` 或 `/` 端點：

#### **Markdown 格式回傳 (`Accept: text/plain`)**

```bash
curl -X POST 'https://create360.ai/v1/batch' \
  -H 'Content-Type: application/json' \
  -H 'Accept: text/plain' \
  -d '{
    "urls": [
      "https://podcast.david888.com/",
      "https://podcast.david888.com/post/2026-08-08",
      "https://podcast.david888.com/post/2026-08-09",
      "https://podcast.david888.com/post/2026-08-06"
    ]
  }'
```

*回傳範例*：多個頁面以 `---` 標籤清晰分隔。

#### **JSON 格式回傳 (`Accept: application/json`)**

```bash
curl -X POST 'https://create360.ai/v1/batch' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -d '{
    "urls": [
      "https://podcast.david888.com/",
      "https://podcast.david888.com/post/2026-08-08",
      "https://podcast.david888.com/post/2026-08-09",
      "https://podcast.david888.com/post/2026-08-06"
    ]
  }'
```

*JSON 回傳範例*：

```json
{
  "code": 200,
  "status": 20000,
  "data": [
    { "url": "https://podcast.david888.com/", "title": "...", "content": "..." },
    { "url": "https://podcast.david888.com/post/2026-08-08", "title": "...", "content": "..." },
    { "url": "https://podcast.david888.com/post/2026-08-09", "title": "...", "content": "..." },
    { "url": "https://podcast.david888.com/post/2026-08-06", "title": "...", "content": "..." }
  ]
}
```

#### **WebMCP Browser Tools**:

在支援 WebMCP 的 Chrome 瀏覽器開啟首頁後，AI Agent 可透過 `document.modelContext` 探索並呼叫：

- `search_web`：`{ "query": "台積電最新消息" }`
- `read_web_page`：`{ "url": "https://example.com/article" }`
- `read_web_pages`：`{ "urls": ["https://example.com/a", "https://example.com/b"] }`

工具回傳 Markdown，並會將結果顯示在首頁。WebMCP 為漸進式增強功能，未支援的瀏覽器仍可使用 REST API 與一般表單。

---

### 4. LLM / Agent 開發者工具標準 (Skill &amp; LLMs.txt)

- `**GET https://create360.ai/**` (Plain/Markdown): LLM 首頁 Skill 說明
- `**GET https://create360.ai/skill.md**`: Agent Skill 規格文檔
- `**GET https://create360.ai/llms.txt**`: 符合 [llmstxt.org](https://llmstxt.org/) 的推理指引
- `**GET https://create360.ai/llms-full.txt**`: 完整 API 與 Skill 規格
- `**GET https://create360.ai/api/capabilities**`: 伺服器動態能力、OCR 叢集、PaperPilot 引擎狀態與動態規格限制（`limits: maxPages / maxFileSize`）
- `**GET https://create360.ai/api/paperpilot/status**`: PaperPilot PDF 引擎健康度與節點狀態
- `**POST https://create360.ai/api/ocr**`: 圖片文字與表格結構辨識（PP-OCRv4 繁簡中英）

#### **JSON Schema (適用於 Tool Call 宣告)**:

```json
{
  "name": "888_url2md",
  "description": "Fetch and convert web pages, search results, or multiple URLs into clean Markdown.",
  "parameters": {
    "type": "object",
    "properties": {
      "urls": {
        "type": "array",
        "items": { "type": "string" },
        "description": "List of web page URLs to scrape in batch."
      },
      "url": {
        "type": "string",
        "description": "Single web page URL to scrape or search query."
      }
    }
  }
}
```

---

## ⚙️ 常用 Header 控制 (HTTP Headers)

可透過 Request Header 控制抓取與解析行為：

- `X-Respond-With`: `markdown` | `html` | `text` | `frontmatter`
- `X-Preset`: 預設模式（`reader`, `index`, `research`, `agent`, `spider`）
- `X-Target-Selector`: 指定 CSS Selector 提取特定 DOM 元素（如 `.article-body`）
- `X-Remove-Selector`: 指定 CSS Selector 剔除不需要的元素（如 `nav, footer, .ads`）
- `X-No-Cache: true`: 強制跳過快取重新抓取
- `X-Timeout`: 指定渲染等待秒數（最大 180 秒，建議 15~30 秒以上，避免過短造成驚群效應）
- `X-Content-Filter`: 內容過濾器（`pruning` 或 `bm25`）
- `X-Content-Query`: 搭配 BM25 評分的關鍵詞搜尋字串
- `X-Session-Id`: 跨請求共用 Cookie 會話 UUID
- `X-Detach-Invisibles: true`: 產生 Markdown 前徹底剔除 `display:none` 隱形元素
- `X-With-Ocr: true` / `X-Ocr: true`: 啟用文件解析的光學字符辨識（OCR）
- `X-Deidentify: true`: 啟用自動個資去識別化 (PII Filtering)
- `X-Deid-Mode`: 指定去識別化標記模式 (`code` | `label` | `blank` | `asterisk` | `smart`，預設 `code`)
- `X-Deid-Partial`: 是否保留統計前綴 (`true` | `false`，預設 `true`)
- `X-Deid-Score`: 是否在去識別化後執行 AI 隱私完整度評分 (`true` | `false`)
- `X-Adaptive: true`: 啟用 CSS 結構化抽取的保守式 adaptive selector
- `X-Adaptive-Id`: adaptive profile 識別名稱，只允許安全識別字元
- `X-Adaptive-Threshold`: adaptive selector 信心門檻，範圍 `0.5`–`0.95`

---

## 🛠️ 本地開發與部署 (Local Development &amp; Deployment)

### 需求條件

- Node.js &gt;= 22.15

### 步驟

1. **安裝依賴套件**：
  ```bash
   npm install
  ```
2. **下載必備外部資產** (GeoIP 與字型檔)：
  ```bash
   npm run assets:download
  ```
3. **（選用）下載本地 Magika 模型**：
  ```bash
   npm run assets:download:magika
  ```
  設定 `MAGIKA_ENABLED=true` 後，服務會從本地模型目錄載入 Magika。
4. **專案編譯**：
  ```bash
   npm run build
  ```
5. **啟動服務**：
  ```bash
   npm start
  ```

### 環境變數設定 (Environment Variables)

- `PUBLIC_DOMAIN`: 設定服務公開域名（如 `https://create360.ai`）。若未設定將自動從 HTTP 請求標頭動態推導。
- `PORT`: 指定伺服器監聽埠號（預設 3000）。
- `MAGIKA_ENABLED`: Docker 映像預設啟用本地 Magika；本地開發若要啟用，先執行 `npm run assets:download:magika`，再設定 `MAGIKA_ENABLED=true`。
- `MAGIKA_MODEL_DIR`: Magika 模型目錄；預設為 `/app/assets/magika/standard_v3_3`（本地執行時可使用專案內的 `assets/magika/standard_v3_3`）。

---

## 📄 開源協議與致謝 (License &amp; Attribution)

- **開源協議**: 本專案基於 **GNU Affero General Public License v3.0 ([AGPL-3.0](LICENSE))** 開源。
- **原創致謝**: 原創核心模組衍生自 [Jina AI](https://jina.ai) 的開源專案 (`jina-ai/reader`)。特別感謝 Jina AI 團隊與原創社群之貢獻！

---

<br/>

# 🌐 English Documentation

> **Acknowledgement**: This project is built upon and enhanced from the renowned [Jina AI Reader (`jina-ai/reader`)](https://github.com/jina-ai/reader) open-source project. Special thanks to the Jina AI team for creating such a powerful web-to-markdown engine!

A high-performance Web Reader, Multi-URL Batch Crawling, Document Parsing, and Web Search API service designed specifically for LLMs, RAG pipelines, and AI Agents. Converts web pages, office documents, and search queries into clean Markdown or structured JSON.

Currently deployed at: [**create360.ai**](https://create360.ai) (or easily self-hosted).

---

## 🚀 Key Features

1. **Single Page & Multi-URL Concurrent Batch Crawling**
   - Supports `GET /<URL>`, `POST /v1/batch`, `POST /batch`, and `POST /` (with `urls` array).
   - **High Concurrency**: Concurrently crawls multiple web pages to significantly reduce round-trip time (RTT) during LLM tool calls.
   - **Fault Isolation**: Failures on single URLs (e.g. 404 or DNS errors) will not disrupt the batch request; successful pages are returned intact.

2. **Real-time Web Search & Live SERP**
   - Supports `GET /s/<query>` and `GET /search?q=<query>`.
   - Built-in keyless DuckDuckGo, Bing, Baidu, GitHub Search API, and Subdomain fallback search engines out-of-the-box.
   - Native support for GCP Google Custom Search API & Serper.dev API for 100% full Google SERP precision.

3. **Agent Skill & Interactive `SKILL.md` Guidance**
   - Visiting `GET /` (via Markdown/Text headers) or `GET /skill.md` automatically provides standard `SKILL.md` specifications to guide LLMs on how to invoke the tool.

4. **Compliant with `/llms.txt` and `/llms-full.txt` Standards (llmstxt.org)**
   - Built-in `/llms.txt` and `/llms-full.txt` endpoints for AI Agents (Cursor, Windsurf, LangChain, LlamaIndex, OpenAI GPTs, Claude, etc.) to discover and navigate site capabilities during inference.

5. **Dynamic Domain Parameterization**
   - Automatically detects environment variables (`PUBLIC_DOMAIN`, `BASE_URL`) or HTTP request headers (`x-forwarded-host`, `Host`) to substitute the deployment domain seamlessly.

6. **High-Speed Multi-Engine Document Parser**
   - Integrated with Firecrawl's open-source Rust document parsing engine `@firecrawl/anydoc` and high-speed layout translation pipeline.
   - Supports 14+ document formats including PDF, Word (.docx/.doc), Excel (.xlsx/.xls), PowerPoint (.pptx/.ppt), EPUB, RTF, OpenDocument (ODT/ODS/ODP), CSV, and TXT.
   - Ultra-fast **< 5ms parsing speed** with unified, clean GitHub-Flavored Markdown output.
7. **Magika Local File-Type Detection**
   - The Docker build embeds a pinned Magika model. At runtime the service loads it once from local storage without downloading model files.
   - By default, corrects missing or generic `Content-Type` values before text/binary routing. Set `MAGIKA_VERIFY_DECLARED_TYPE=true` to verify every declared type, with additional inference cost.
8. **WebMCP Browser Tools**
   - On WebMCP-enabled Chrome browsers, the homepage registers the read-only `search_web`, `read_web_page`, and `read_web_pages` tools through `document.modelContext`.
   - Tool calls return clean Markdown and update the visible result panel. Browsers without WebMCP continue to use the existing forms and REST API.
9. **Advanced Crawling & Structured Extraction**
   - Extract repeated records directly as `extracted` JSON with CSS/XPath schemas.
   - Opt into `contentFilter: "pruning"` or `"bm25"` for compact `fitMarkdown`.
   - Supports bounded BFS deep crawling, prefetch, session cookies, and virtual scrolling.
   - Long-running crawls support `asyncJob`, progress polling, cancellation, and HTTPS webhooks.
10. **PaddleOCR Chinese & English Image and PDF Extraction (PP-OCRv4 Failover Cluster)**
   - High-accuracy OCR engine powered by official flagship `PP-OCRv4` (`ch`) with support for Traditional Chinese (`chinese_cht`), English, numbers, symbols, and table structures via `POST /api/ocr` and the Web UI OCR section. Directly supports images and native multi-page **PDF files (`.pdf`)**.
   - **2D Spatial Markdown Table Reconstruction**: Built-in 2D bounding-box spatial clustering and vertical gutter detection automatically format tabular cells into clean GitHub-Flavored Markdown (GFM) tables rather than naive vertical line dumps.
   - **Traditional Chinese Vertical Layout Reconstruction**: Automatically detects traditional vertical writing mode (top-to-bottom text, right-to-left columns, e.g., exam papers, classic literature), applies multi-tier lane segmentation and intelligent line unwrapping, and suppresses false horizontal tables.
   - **Multi-Engine Document & OCR Opt-in Integration**: The Web UI document conversion section ("Document Converter") includes an explicit `[x] Enable OCR for Images / Scanned Documents` toggle; the backend API supports `X-With-Ocr: true`, `X-Ocr: true`, or query parameter `ocr=true`. For scanned PDFs lacking text layers (extracting < 50 characters), the pipeline automatically renders pages and performs multi-page OCR table extraction with full metadata enrichment.
   - **Multi-Node Failover Pool**: Define fallback endpoints with `OCR_SERVICE_URLS` (e.g. `https://ocr.aiurl.tw,https://ocr2.aiurl.tw`) with seamless in-flight retry.
   - **Anti-Thundering-Herd Architecture**: Single-Flight promise coalescing, jittered background health probes, and 30-second circuit breaker cooldown.
   - **Dynamic Feature Flagging**: The Web UI shows the OCR section and its direct `/#ocr` anchor only when healthy OCR nodes exist.
11. **PII De-identification & Clef Privacy Shield**
   - **Comprehensive Taiwanese & International PII Validation**: Taiwan National ID (TWID checksum), Unified Business Number (8-digit Tax ID 2023 mod-5/10), Taiwan mobile (`09xx`), landline (`02..08`), structured addresses, Chinese surnames/names context analysis & stopword exclusion, company names, emails, IPv4/IPv6, credit cards (Luhn check), US SSN, international phones, IBAN (mod-97), and ROC/ISO dates.
   - **Three Redaction Modes & Statistical Retention**: Random hexadecimal code reversible tokens (`code`, e.g. `[姓名:王8f2a1b]`), category markers (`category`, e.g. `[姓名]`), and circle masks (`mask`, e.g. `○○○`). Supports statistical retention (retaining surname, ID first 2 chars, carrier prefix `0912-`, area code).
   - **RFC 4180 CSV Mapping & Lossless Restoration**: Reversible token mapping table exported as standard CSV; lossless text restoration via `POST /api/deid/restore`.
   - **3-Tier Failover Clef / Jev System One Privacy Evaluator**: Built-in 3-tier failover (Primary Clef-Flash <200ms -> Secondary Clef-Flash-Q4 -> TypeSafe Jev) to score raw privacy risk and de-identification completeness.
   - **Pure Backend APIs & Seamless Crawler Integration**: Full downstream REST endpoints (`POST /api/deid`, `POST /api/deid/score`, `POST /api/deid/restore`) and one-click crawler/document parser integration via `?deid=true` or `X-Deidentify: true`.
12. **PaperPilot Pure-Rust PDF & OCR Sidecar Integration (PaperPilot Rust Engine)**
   - **High-Performance Pure-Rust PDF to Markdown**: Seamlessly communicates over HTTP/REST with [PaperPilot Gateway](https://github.com/KrushnaVardhanReddy/PaperPilot) (built on Axum), supporting Tika 4 compatible `/tika/json/md` and `/tika/text` endpoints for layout-aware Markdown and structured table extraction with Rust-native PaddleOCR (`rten`).
   - **Dual-Track Priority & Graceful Fallback**: Automatically prioritized when `PAPERPILOT_ENDPOINT` is configured. If unreachable or unconfigured, the pipeline gracefully falls back to built-in `AnyDoc`, `pdfjs-dist`, and PaddleOCR microservice clusters with zero downtime.
   - **Capabilities & Health Monitoring**: Discover engine health and latency via `GET /api/paperpilot/status` and dynamic status in `GET /api/capabilities`.

## Web 介面導覽 (Web Interface Navigation)

首頁以單頁呈現網頁搜尋、網址轉換、文件解析與可用時的圖片 OCR。頂部錨點會更新網址片段，可直接開啟 `/#search`、`/#urls`、`/#documents` 或 `/#ocr`，並支援瀏覽器上一頁／下一頁。全頁使用五色基底與明暗階調：Pantone 14-1064 TPG Saffron（#FFB010）滿版頁首與主要按鈕、深海藍（#17324D）導覽列、陶土橘（#A9471D）拖放圖示與狀態細節、暖奶油白（#FFF9E8）面板、深墨色（#2B251A）文字；頁面底色採 Saffron 淡色。品牌圖示與社群分享圖同樣採用 Saffron 底色和深墨色字樣，文字上下排列為「888」與「url2md」。手機版在 700px 以下改用 2×2 工具導覽、16px 表單字級與滿版主要按鈕；區塊標題保持比內文明顯大一級，結果工具列和頁尾會依窄螢幕換行。檔案拖放區支援鍵盤操作，表單狀態會顯示在目前使用的工具旁，OCR 節點在線時才顯示 OCR 工具。

The home page presents web search, URL conversion, document parsing, and image OCR when available on one page. Navigation anchors update the URL fragment, so `/#search`, `/#urls`, `/#documents`, and `/#ocr` open directly and work with browser history. The full page uses five base colors with tonal tints: Pantone 14-1064 TPG Saffron (#FFB010) for the full-bleed masthead and primary actions, deep blue (#17324D) for the navigation bar, clay orange (#A9471D) for dropzone icons and status details, warm cream (#FFF9E8) for tool panels, and deep ink (#2B251A) for text, with a light Saffron canvas. The brand mark and social preview use a Saffron background with deep ink text and “888” stacked above “url2md.” On screens 700px and below, the tools navigation becomes a 2×2 grid, form fields use 16px text, and primary actions span the card; section headings stay clearly larger than body text, and result controls and the footer wrap for narrow screens. File drop areas support keyboard activation, form feedback appears beside the active tool, and OCR controls appear only when an OCR node is healthy.

---

## 🐳 Docker Installation & Deployment

The production Compose configuration uses Watchtower to check the `url2md` image scope every 60 seconds.

### 1. Quickstart via GHCR

```bash
# Pull the latest image from GitHub Container Registry
docker pull ghcr.io/tbdavid2019/888-url2md:latest

# Run container (External port 8081)
docker run -d \
  --name 888-url2md \
  -p 8081:8081 \
  --security-opt seccomp=unconfined \
  --restart always \
  -e PUBLIC_DOMAIN='https://create360.ai' \
  ghcr.io/tbdavid2019/888-url2md:latest
```

### 2. Build from Source

```bash
git clone https://github.com/tbdavid2019/888-url2md.git
cd 888-url2md

docker build -t 888-url2md:latest .
# The Docker build downloads and verifies a pinned Magika model into the image.

docker run -d \
  --name 888-url2md \
  -p 8081:8081 \
  --security-opt seccomp=unconfined \
  --restart always \
  -e PUBLIC_DOMAIN='https://create360.ai' \
  888-url2md:latest
```

### 3. Docker Compose

```yaml
version: '3.8'

services:
  888-url2md:
    image: ghcr.io/tbdavid2019/888-url2md:latest
    container_name: 888-url2md
    ports:
      - "8081:8081"
    security_opt:
      - seccomp:unconfined
    restart: always
    environment:
      - PUBLIC_DOMAIN=https://create360.ai
      - PORT=8081
```

### 4. Key Environment Variables

| Environment Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `PUBLIC_DOMAIN` | Public host domain for auto-generating links and `SKILL.md` instructions | `https://create360.ai` |
| `PORT` | Internal server listening port | `8081` (or `3000`) |
| `MAGIKA_ENABLED` | Enable local Magika file-type correction (enabled by default in Docker) | `false` (Docker: `true`) |
| `MAGIKA_VERIFY_DECLARED_TYPE` | Re-check every declared `Content-Type` (adds inference cost per file) | `false` |
| `MAGIKA_MODEL_DIR` | Local Magika model directory | `/app/assets/magika/standard_v3_3` |
| `SERPER_SEARCH_API_KEY` | (Optional) Serper.dev API Search Key | Optional (Keyless by default) |
| `REQUEST_LOG_ENABLED` | (SRE Optional) Enable request logging and SQLite WAL persistence | `false` (set `true` to enable) |
| `LOG_DB_PATH` | (SRE Optional) SQLite log database file path | `/app/data/logs.sqlite` |
| `LOG_RETENTION_DAYS` | (SRE Optional) Log retention period in days (auto-pruned) | `7` |
| `RATE_LIMIT_ENABLED` | (SRE Optional) Enable per-minute IP sliding window rate limiter | `false` |
| `RATE_LIMIT_MAX_PER_MINUTE` | (SRE Optional) Max requests per minute per IP (exceeding returns 429) | `60` |
| `RATE_LIMIT_EXEMPT_IPS` | (SRE Optional) Comma-separated whitelist IPs (exempt from limits) | `127.0.0.1,::1` |
| `BLOCKED_IPS` | (SRE Optional) Comma-separated blacklist IPs (rejected with 403) | None |
| `BLOCKED_DOMAINS` | (SRE Optional) Comma-separated prohibited target domains (rejected with 403) | None |
| `ADMIN_API_KEY` | (SRE Optional) Secret key for Stats & Export APIs (via `X-Admin-Key`) | None (open if unset) |
| `S3_LOG_BACKUP_ENABLED` | (SRE Optional) Enable automated daily S3/R2 backup sync | `false` |
| `S3_LOG_BUCKET` | (SRE Optional) Target S3 / Cloudflare R2 bucket name | `my-log-bucket` |
| `S3_LOG_ENDPOINT` | (SRE Optional) S3 / Cloudflare R2 API endpoint | `https://<account_id>.r2.cloudflarestorage.com` |
| `S3_LOG_REGION` | (SRE Optional) S3 Region Code | `us-east-1` |
| `S3_LOG_ACCESS_KEY_ID` | (SRE Optional) S3 / R2 Access Key ID | Set credential |
| `S3_LOG_SECRET_ACCESS_KEY` | (SRE Optional) S3 / R2 Secret Access Key | Set credential |
| `S3_LOG_PREFIX` | (SRE Optional) Upload path prefix | `url2md-logs/` |
| `OCR_SERVICE_URLS` | (Optional) Comma-separated list of PaddleOCR endpoints for failover | e.g. `https://ocr.aiurl.tw,https://ocr2.aiurl.tw` |
| `OCR_TIMEOUT_MS` | (Optional) Per-request OCR timeout in milliseconds | `120000` (120 seconds / 2 minutes) |
| `OCR_HEALTH_TIMEOUT_MS` | (Optional) Health check probe timeout in milliseconds | `2000` (2 seconds) |
| `OCR_POLL_INTERVAL_MS` | (Optional) Background probing interval in milliseconds | `30000` (30 seconds) |
| `OCR_SECRET_KEY` | (Optional) API key passed via `X-API-Key` header | Cluster secret |
| `PAPERPILOT_ENDPOINT` | (Optional) PaperPilot Gateway endpoint URL (Pure-Rust PDF/OCR engine) | e.g. `http://localhost:7823` or `http://paperpilot:7823` |
| `PAPERPILOT_ENABLED` | (Optional) Whether to prioritize PaperPilot for PDF processing | `true` / `false` (default: `true` if endpoint is set) |
| `PAPERPILOT_TIMEOUT_MS` | (Optional) Per-request PaperPilot timeout in milliseconds | `120000` (120 seconds / 2 minutes) |
| `PDF_MAX_PAGES` | (Optional) Maximum number of PDF pages to extract and OCR | `500` (default: 500, bounds: 1–1000 pages) |
| `BODY_PARSER_LIMIT` | (Optional) Maximum upload payload and request body size limit | `256mb` (256MB) |
| `CLEF_PRIMARY_URL` | (Optional) Primary self-hosted Clef-Flash System One endpoint | `https://clef.create360.ai/v1/systemone` |
| `CLEF_FALLBACK_URL` | (Optional) Secondary self-hosted Clef-Flash-Q4 fallback endpoint | `https://clef.aiurl.tw/v1/systemone` |
| `TYPESAFE_API_URL` | (Optional) TypeSafe Jev official service endpoint | `https://api.typesafe.ai/v1/systemone` |
| `TYPESAFE_API_KEY` | (Optional) TypeSafe / Jev API Key (or `JEV_API_KEY`) | `your_typesafe_api_key_here` |

### 4.1 Moli Priority and Chrome Fallback

Docker bundles Moli v1.1.37 for amd64 and arm64, verifies release archives with SHA-256, and preserves bundled license notices. With `MOLI_ENABLED=true`, browser rendering tries Moli first and queues a single Chrome attempt after an engine/protocol failure, timeout, or missing usable snapshot. Existing HTTP/static HTML and file conversion paths still run first. Specialized SERP browser operations use Chrome and share its admission budget with fallback rendering.

Moli is an owned process bound to container loopback (`127.0.0.1`), with the existing private-network policy also applied to its transport. Moli uses native networking and CDP request observation, with private-address filtering and connection limits; blocked domains or abuse close the page. Moli text extraction runs without real layout or paint; image and font resources remain enabled. Per-request proxies, screenshots, virtual scrolling, invisible-element geometry, and custom viewports use Chrome for accurate geometry and to avoid Moli deep-DOM paint and layout invalidation issues. Concurrent fallback requests share one Chrome startup. Set `MOLI_ENABLED=false` to select Chrome.

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `MOLI_ENABLED` | Moli priority with Chrome fallback | Standalone `false`; Docker `true` |
| `MOLI_EXECUTABLE_PATH` | Moli binary | `moli`; Docker `/opt/moli/moli` |
| `MOLI_PORT` | Internal loopback CDP port | `9222` |
| `MOLI_CONCURRENCY` / `MOLI_QUEUE_SIZE` | Moli live pages / queued requests | `4` / `32` |
| `CHROME_CONCURRENCY` / `CHROME_QUEUE_SIZE` | Chrome live pages / queued requests | `2` / `16` |
| `CHROME_START_INTERVAL_MS` | Chrome admission interval, plus 0–250 ms jitter | `250` |
| `CHROME_STARTUP_TIMEOUT_MS` | Shared Chrome startup ceiling; expired startup is stopped | `10000` |
| `BROWSER_QUEUE_TIMEOUT_MS` | Maximum queue wait for either engine | `5000` |
| `MOLI_TIMEOUT_MS` | Moli attempt ceiling, also limited by the shared deadline | `15000` |
| `MOLI_FAILURE_THRESHOLD` / `MOLI_COOLDOWN_MS` | Engine failure circuit threshold / cooldown, plus jitter | `3` / `30000` |
| `MOLI_STARTUP_TIMEOUT_MS` / `MOLI_PROTOCOL_TIMEOUT_MS` | Startup / CDP command timeout | `5000` / `10000` |

The browser stage shares the `X-Timeout` / `timeout` budget between engines, defaulting to 30 seconds. Moli gets at most 60% of the remaining budget, capped by `MOLI_TIMEOUT_MS`; Chrome receives the remainder, including startup and queue waits. Once usable snapshots are emitted, later errors propagate without replaying output. Security/parameter errors, ordinary HTTP error results and engine admission overload follow the existing error path.

**Herd containment:** Chrome fallback obeys page concurrency, admission spacing, a bounded FIFO and queue expiry. Opening the Moli circuit keeps the same Chrome budget; recovery permits one probe. Queue overflow/expiry can use existing stale-cache/side-load results or return HTTP 503 (`50303`), the resource-drain error. Limits are per Node process/container: three default replicas permit 6 Chrome pages and 12 Moli pages in total. A shared coordinator is required for a distributed global quota.

**Moli version updates:** Review upstream release notes and open issues, then download and verify the amd64 and arm64 release archives. Update the version URL and both SHA-256 values in `scripts/install-moli.sh`, update this section plus the ADR and changelog, and run the build, unit/API regressions, HTTPS, Moli text extraction, Chrome visual routing, and cold-start failure-fallback smoke checks in a remote isolated container. Merging to `main` triggers a multi-architecture GitHub Actions build and publishes GHCR `latest`; Watchtower on the three hosts detects the image and recreates the service. Verify the image digest, app version, and public endpoints on all hosts. If the release fails regression, restore the prior pinned version and checksums and publish a replacement image. For an urgent rollback, set `MOLI_ENABLED=false` to route browser work through Chrome.

**Weekly automatic check and push:** GitHub Actions checks Moli's latest stable release, Node.js 26.x, and compatible npm packages (`dependencies` / `devDependencies` / `overrides`, skipping major jumps and pinned dependencies such as `tar` and `typescript`) every Monday at 11:17 Asia/Taipei via [moli-upstream.yml](.github/workflows/moli-upstream.yml). When updates exist, it verifies the amd64 and arm64 archives by SHA-256 and ELF architecture, updates pins, CalVer, and `CHANGELOG.md`, runs `lint`, build, unit/API/script/OCR regressions, builds a multi-architecture candidate image, and runs browser smoke checks. Passing runs commit and push directly to `main` and dispatch `oss-image.yml` to publish GHCR `latest` and Docker Hub images; failing runs open or update an alert issue. Use `workflow_dispatch` to check manually. GitHub may delay scheduled runs during periods of high load.

`node scripts/smoke-browser-https.cjs` additionally verifies public HTTPS extraction under the production private-network policy and checks the Moli route.

Verify in an isolated remote container: run `npm run build`, unit tests and API regression tests, then `node scripts/smoke-browser-fallback.cjs`. Run `EXPECTED_BROWSER=chrome MOLI_EXECUTABLE_PATH=/missing/moli node scripts/smoke-browser-fallback.cjs` to exercise a Moli failure and concurrent Chrome fallback. The smoke script enables private-network access only in its test process for the container-local fixture.


---

### 5. SRE Abuse Monitoring, Request Analytics & DuckDB Inspection

When `REQUEST_LOG_ENABLED=true` is set, requests are logged asynchronously into SQLite in WAL mode with negligible latency overhead, providing real-time anti-abuse controls, metrics, and query endpoints:

#### **A. Real-time Summary Statistics (`GET /api/stats`)**
Supports `range` (`1h`, `24h`, `7d`, `30d` or seconds) and `top` ranking count:
```bash
curl -H "X-Admin-Key: <ADMIN_API_KEY>" "https://create360.ai/api/stats?range=24h&top=10"
```
Example JSON Response:
```json
{
  "timeRangeMs": 86400000,
  "since": "2026-09-01T04:00:00.000Z",
  "totalRequests": 15420,
  "uniqueIps": 320,
  "errorCount": 18,
  "errorRatePercent": 0.12,
  "avgDurationMs": 145,
  "totalResponseBytes": 48291040,
  "topIps": [
    { "ip": "114.34.20.15", "count": 2840, "errorCount": 2, "avgDurationMs": 110, "lastSeen": "2026-09-02T03:55:12.000Z" }
  ],
  "topTargetDomains": [
    { "domain": "github.com", "count": 4200 },
    { "domain": "en.wikipedia.org", "count": 1850 }
  ],
  "topEndpoints": [
    { "endpoint": "/https://github.com", "count": 4200 },
    { "endpoint": "/v1/batch", "count": 850 }
  ],
  "statusCodeDistribution": { "200": 15402, "404": 12, "429": 6 }
}
```

#### **B. Query Recent Logs & Errors (`GET /api/stats/logs`)**
Supports pagination and filtering (`limit`, `offset`, `ip`, `domain`, `status`, `errorsOnly`):
```bash
# Query recent 50 failing/error requests
curl -H "X-Admin-Key: <ADMIN_API_KEY>" "https://create360.ai/api/stats/logs?limit=50&errorsOnly=true"

# Query request logs for a specific IP
curl -H "X-Admin-Key: <ADMIN_API_KEY>" "https://create360.ai/api/stats/logs?ip=114.34.20.15&limit=20"
```

#### **C. Export Logs & Trigger S3 Backup**
- **Export NDJSON stream**: `GET /api/stats/export?format=ndjson&limit=5000`
- **Manual S3 Backup Trigger**: `POST /api/stats/backup`

#### **D. Zero-Cost Lakehouse Querying with DuckDB**
Logs are stored locally in SQLite (`./data/logs.sqlite`). SREs can inspect logs on the host using DuckDB in sub-second speed:
```bash
# 1. Hourly request traffic breakdown
duckdb -c "
  INSTALL sqlite; LOAD sqlite;
  SELECT strftime(created_at, '%Y-%m-%d %H:00') as hour, COUNT(*) as reqs, AVG(duration_ms) as avg_ms
  FROM sqlite_scan('data/logs.sqlite', 'request_logs')
  GROUP BY 1 ORDER BY 1 DESC LIMIT 24;
"

# 2. Identify top error-generating IPs
duckdb -c "
  INSTALL sqlite; LOAD sqlite;
  SELECT ip, COUNT(*) as total, SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) as errors
  FROM sqlite_scan('data/logs.sqlite', 'request_logs')
  GROUP BY ip HAVING total > 50 AND errors > 10
  ORDER BY errors DESC;
"
```

#### **E. 2md.aiurl.tw Grafana Request Analytics**
An independent dashboard lives in the existing Grafana instance under the `2md.aiurl.tw` folder. Host Telegraf reads SQLite request logs in read-only mode every minute, aggregates them, and writes to the existing InfluxDB `telegraf` bucket. Panels show HTTP request and batch-target counts, status codes, error rate, latency in seconds, and target-domain rankings; domain tables show one row per domain with its request count or average latency. Only aggregate fields are exported; raw IP addresses, full URLs, user agents, and error messages stay in SQLite. SQLite retention is currently 7 days; Grafana can query the backfilled data and subsequent Influx time series. Batch-domain attribution follows the first URL recorded for each batch, while the batch target total is counted separately.

## 📖 API Usage Guide

### 1. Single URL Scraping

**GET Method**: Prepend the service domain to your target URL:

```bash
curl 'https://create360.ai/https://podcast.david888.com/post/2026-08-09'
```

**POST Method**: Send JSON payload:

```bash
curl -X POST 'https://create360.ai/' \
  -H 'Content-Type: application/json' \
  -d '{"url": "https://podcast.david888.com/post/2026-08-09"}'
```

---

### 1.5 CSS / XPath Structured Data Extraction (Zero-Token Cost)

Pass `extraction` in the JSON request body to extract deterministic structured JSON records directly from the linkedom DOM **without invoking LLMs (sub-millisecond latency)**:

```json
{
  "url": "https://example.com/products",
  "extraction": {
    "type": "css",
    "baseSelector": ".product-card",
    "fields": [
      {"name": "title", "selector": "h3.title", "type": "text"},
      {"name": "price", "selector": ".price", "type": "number"},
      {"name": "link", "selector": "a.buy-btn", "type": "attribute", "attribute": "href"}
    ]
  }
}
```

- The response includes `data.extracted` containing the structured JSON array.

For sites that change their markup, enable adaptive selectors explicitly. The service stores successful CSS element signatures per origin and identifier, then relocates a missing selector only when the candidate confidence is sufficient and unambiguous:

```json
{
  "url": "https://example.com/products",
  "adaptive": true,
  "adaptiveId": "product-card",
  "adaptiveThreshold": 0.7,
  "extraction": {
    "type": "css",
    "baseSelector": ".product-card",
    "fields": [{"name": "title", "selector": "h3.title"}]
  }
}
```

- Adaptive extraction currently applies only to CSS structured extraction and is disabled by default. It does not rewrite ordinary `X-Target-Selector` requests.

### 1.6 Fit Markdown & BM25 Content Filtering (Prompt Token Cost Reduction)

For large web pages, dense documentation, or RAG ingestion, pass `contentFilter` / `contentQuery` (or use headers `X-Content-Filter: bm25` and `X-Content-Query: ...`):

```json
{
  "url": "https://example.com/financial-report",
  "contentFilter": "bm25",
  "contentQuery": "quarterly revenue EBITDA guidance"
}
```

- The response provides `data.fitMarkdown` containing only the sections relevant to the query, saving downstream LLM context window costs. Complete markdown remains available in `data.rawMarkdown`.

### 1.7 Bounded BFS Deep Crawling

Crawl linked pages within the allowed domain with conservative limits:

```json
{
  "url": "https://docs.example.com",
  "deepCrawl": {
    "maxDepth": 2,
    "maxPages": 10,
    "allowedDomains": ["docs.example.com"],
    "includePatterns": ["*guide*", "*api*"],
    "concurrency": 3,
    "concurrencyPerDomain": 2,
    "autoThrottle": true
  }
}
```

- `concurrency` is capped at 20 and `concurrencyPerDomain` at 10; the default remains sequential processing.
- With `autoThrottle: true`, per-domain delays adapt to response latency and 403/429 blocked responses. Tune with `startDelayMs`, `maxDelayMs`, and `targetConcurrency`.

### 1.8 Asynchronous Job Queue & HTTPS Webhooks

For multi-page deep crawls or background tasks, enable `asyncJob: true` to avoid HTTP timeouts:

```json
{
  "url": "https://docs.example.com",
  "asyncJob": true,
  "deepCrawl": {"maxDepth": 2, "maxPages": 20},
  "webhook": {"url": "https://hooks.example.com/crawl-complete"}
}
```

- **Polling, Cancellation & Resume**: The server returns a `jobId` and an `accessToken`. Use the `X-Job-Token: <accessToken>` header with `GET /jobs/{jobId}` to poll progress, `POST /jobs/{jobId}/cancel` to cancel, or `POST /jobs/{jobId}/resume` to resume a cancelled job from its latest checkpoint.
- **Webhook Delivery**: Automated HTTPS POST webhook upon completion with built-in SSRF private-IP blocking.

Async responses place the identifiers inside `data`:

```json
{"code":200,"status":20000,"data":{"id":"crawl_...","status":"running","accessToken":"...","statusUrl":"/jobs/crawl_..."}}
```

LLMs should poll `GET /jobs/{data.id}` every 2–5 seconds with `X-Job-Token: {data.accessToken}`, then read `data.status` and `data.result`. Both `cancel` and `resume` require `POST`; never put the token in the URL or resubmit the original POST while it is running.

### 1.9 Detach Invisible Elements & Session Continuity

- **Invisible Element Detachment**: Pass `"detachInvisibles": true` (or header `X-Detach-Invisibles: true`) to strip `display:none` and hidden CSS subtrees before generating markdown.
- **Session Cookie Continuity**: Pass `"sessionId": "my-session-uuid"` (or header `X-Session-Id`) to share and persist cookies across sequential requests.
- **Virtual Scrolling**: Pass `"virtualScroll": true` (with optional `scrollCount` and `scrollWait`) to trigger lazy-loading and infinite-scroll web pages.

### 1.10 Crawler Timeout Sizing & Multi-Crawler Fallback Architecture: Preventing the Thundering Herd Problem

When architecting AI Agents, RAG ingestion pipelines, or LLM web tools, engineering teams often implement multi-tier crawler fallback cascades (e.g., `888-url2md` ➔ `Jina Reader` ➔ `Crawl4AI`, or vice versa).

> [!WARNING]
> **Never configure client-side timeouts too short!**
> Setting overly aggressive timeouts (e.g. 3–5 seconds) on primary or intermediate scrapers triggers severe systemic instability:
> 1. **Premature Aborts**: Modern dynamic web applications (heavy SPAs, React/Vue hydration, anti-bot verification challenges) legitimately require 8–20 seconds to fully render and extract. A 3–5s timeout prematurely aborts requests that were milliseconds away from completion.
> 2. **The Thundering Herd Problem (驚群效應) & Cascading Failover Storm**: When multiple concurrent requests timeout simultaneously in the primary tier, they all fail over at the exact same millisecond into the next or final fallback crawler.
> 3. **Fallback Collapse**: The final fallback tier suddenly receives an enormous surge of heavy, un-cached requests. This rapidly exhausts headless browser instance pools (Puppeteer/Playwright), spikes host memory/CPU, exhausts API rate limits or token budgets, and leads to cascading failure across the entire pipeline.
> 4. **Duplicated Resource Drain**: The aborted scraper tier may continue background rendering in its browser pool, while the fallback tier begins duplicate rendering, multiplying infrastructure costs and load.

#### **Recommended Budgets & Best Practices**:
- **Standard Web Pages**: Set client HTTP timeout and header `X-Timeout` to **at least 15s – 30s** (e.g., `X-Timeout: 30`).
- **Dynamic SPAs / Heavy JavaScript**: Set timeout to **30s – 45s** to allow DOM mutation and network idle settling.
- **Large Documents / Bounded Deep Crawling**: Set timeout to **45s – 60s+**, or decouple via asynchronous background jobs (`"asyncJob": true`) with HTTPS webhooks.
- **Exponential Backoff with Jitter**: When falling over between scrapers, introduce randomized jitter (e.g., 200ms – 800ms) rather than firing synchronized requests to the next tier.
- **Circuit Breaker**: Implement domain-level circuit breakers when targets are down or rate-limiting to prevent stampeding downstream fallback nodes.

### 1.11 Image & PDF OCR & Table-to-Markdown (PaddleOCR)

When `OCR_SERVICE_URLS` is configured and at least one node is online:

#### **A. OCR via API (`POST /api/ocr` or `POST /v1/ocr`)**
- **Supported Formats**: Common images (`.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`, `.tiff`) and native multi-page **PDF documents (`.pdf`)**.
- **Traditional Chinese Vertical Layout Reconstruction**: Automatically recognizes vertical writing layouts (bounding boxes where height > width), reorganizing reading flow top-to-bottom and right-to-left, with multi-tier lane segmentation and line unwrapping to avoid scrambled horizontal table interpretations.
- **Upload Size Limit**: Up to **50MB** per file (supports ultra-high resolution retina PNG screenshots, multi-megapixel document scans, and multi-page PDF documents; reverse proxy configured for 50MB).
- **Pure Frontend Direct Access (CORS)**: Full CORS enabled (`Access-Control-Allow-Origin: *`, credentials, preflight OPTIONS); browser SPAs (React, Vue, Vite, BlockNote editor) can invoke directly via `fetch`.

```bash
# Upload an image or PDF document and receive clean Markdown
curl -X POST "https://create360.ai/api/ocr" \
  -H "Accept: text/plain" \
  -F "file=@document.pdf"

# Return structured JSON with bounding boxes, confidence scores, source page numbers (page, for multi-page PDF documents), full Markdown, clean isolated table (data.tableMarkdown), and tables array (data.tables)
curl -X POST "https://create360.ai/api/ocr" \
  -H "Accept: application/json" \
  -F "file=@invoice.jpg"
# Note: data.markdown preserves full OCR content. Editors such as BlockNote should use data.tableMarkdown first; it is null when no table is detected.

# Table-only mode (mode=table): Returns ONLY the pure GFM table; no-table input returns an empty body instead of full OCR
curl -X POST "https://create360.ai/api/ocr?mode=table" \
  -H "Accept: text/markdown" \
  -F "file=@table-screenshot.png"
```

#### **B. Cluster Capabilities, Dynamic Limits & Node Health (`GET /api/capabilities`)**
```bash
# Inspect overall server capabilities, OCR cluster, PaperPilot status, and dynamic limits (pages/file size)
curl -s "https://create360.ai/api/capabilities" | jq .
# Probe limits directly (limits: maxPages / maxFileSize)
curl -s "https://create360.ai/api/capabilities" | jq .limits
# Probe PaperPilot Pure-Rust PDF engine status
curl -s "https://create360.ai/api/paperpilot/status" | jq .
```

---

### 1.12 PII De-identification, Risk Scoring & Restoration API

#### **A. De-identify Text (`POST /api/deid` or `POST /v1/deid`)**
Supports 7 Taiwan formats, 8 international formats, custom RegExp patterns, 5 marker modes (`code`, `label`, `blank` `○○○`, `asterisk` `***`, `smart` `OO/***`), and per-category retention rules across 15 categories:

```bash
# JSON response with code tokens, CSV mapping, and AI privacy completeness score
curl -X POST "https://create360.ai/api/deid" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Contract party: John Doe (ID: A123456789), Phone: 0912-345-678, Company: Acme Corp (Tax ID: 04595257), Email: user@example.com.",
    "mode": "code",
    "retentionMode": "preview",
    "score": true
  }'

# Smart category-aware display mask (OO/***) or asterisk mask (***)
curl -X POST "https://create360.ai/api/deid" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Party: 王小明 (ID: A123456789, Phone: 0912-345-678, Address: 台北市信義區市府路45號)",
    "mode": "smart",
    "retentionMode": "preview"
  }'

# Inspect all 15 built-in Taiwan & international detection rules
curl -s "https://create360.ai/api/deid/rules"
```

#### **B. AI Privacy Risk Scoring (`POST /api/deid/score`)**
```bash
curl -X POST "https://create360.ai/api/deid/score" \
  -H "Content-Type: application/json" \
  -d '{"text": "Sensitive document containing ID A123456789 and phone 0912-345-678."}'
```

#### **C. Restore Text from CSV Mapping Table (`POST /api/deid/restore`)**
```bash
curl -X POST "https://create360.ai/api/deid/restore" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Party: [姓名:王8f2a1b] (ID: [身分證:A14c1d2e]).",
    "csv": "code,category,original,replacement\n8f2a1b,姓名,王小明,[姓名:王8f2a1b]\n4c1d2e,身分證,A123456789,[身分證:A14c1d2e]"
  }'
```

#### **D. One-Click Crawler & Document De-identification (`?deid=true`)**
Add `deid=true` or `X-Deidentify: true` to any crawl or document parsing request:
```bash
# Scrape webpage with automatic PII removal
curl "https://create360.ai/https://example.com/contact?deid=true"

# Parse document with PII removal
curl -X POST "https://create360.ai/?deid=true" \
  -F "file=@agreement.pdf"
```

---

### 2. Real-time Web Search

#### **A. Path-based Search**
```bash
curl 'https://create360.ai/s/NVIDIA'
```

#### **B. Query Parameter Search**
```bash
curl 'https://create360.ai/search?q=TSMC'
```

---

### 3. Multi-URL Batch Crawling

**Markdown Response (`Accept: text/plain`)**:
```bash
curl -X POST 'https://create360.ai/v1/batch' \
  -H 'Content-Type: application/json' \
  -H 'Accept: text/plain' \
  -d '{
    "urls": [
      "https://podcast.david888.com/",
      "https://podcast.david888.com/post/2026-08-08",
      "https://podcast.david888.com/post/2026-08-09"
    ]
  }'
```

**JSON Response (`Accept: application/json`)**:
```bash
curl -X POST 'https://create360.ai/v1/batch' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -d '{
    "urls": [
      "https://podcast.david888.com/",
      "https://podcast.david888.com/post/2026-08-08",
      "https://podcast.david888.com/post/2026-08-09"
    ]
  }'
```

---

### 4. Multi-Engine Document & PDF Parsing

Upload documents via `multipart/form-data` to `/v1/upload`, `/upload`, or `/`:

```bash
# Standard document parsing
curl -X POST 'https://create360.ai/upload' \
  -F 'file=@/path/to/document.pdf'

# Parse with OCR enabled for images and scanned pages
curl -X POST 'https://create360.ai/upload' \
  -H 'X-With-Ocr: true' \
  -F 'file=@/path/to/scanned_document.pdf'
```

---

### 5. Image & PDF OCR (PaddleOCR PP-OCRv4 Engine)

Upload images or PDF documents via `multipart/form-data` to `/api/ocr` or `/v1/ocr`:

```bash
# Extract Markdown text from image or PDF
curl -X POST 'https://create360.ai/api/ocr' \
  -H 'Accept: text/plain' \
  -F 'file=@invoice.pdf'

# Return line-level bounding box coordinates, confidence scores, and source page numbers JSON
curl -X POST 'https://create360.ai/api/ocr' \
  -H 'Accept: application/json' \
  -F 'file=@screenshot.png'
```

---

## ⚙️ HTTP Headers & Customization

Control crawler behavior via request headers:

- `X-Respond-With`: `markdown` | `html` | `text` | `frontmatter` (default: `markdown`)
- `X-Preset`: Preset mode (`reader`, `index`, `research`, `agent`, `spider`)
- `X-Target-Selector`: CSS selector to extract specific DOM elements (e.g. `article`, `main`)
- `X-Remove-Selector`: CSS selector to remove unwanted elements (e.g. `nav, footer, .ads`)
- `X-No-Cache: true`: Force bypass of internal cache and re-crawl fresh content
- `X-Timeout`: Browser rendering timeout in seconds (max 180s, recommended 15–30s+ to prevent cascading thundering herd)
- `X-Content-Filter`: Filter noisy content (`pruning` or `bm25`)
- `X-Content-Query`: Query string used for BM25 score ranking
- `X-Session-Id`: Persistent session UUID to share cookies across sequential requests
- `X-Detach-Invisibles: true`: Strip `display:none` and invisible DOM nodes prior to markdown generation
- `X-With-Ocr: true` / `X-Ocr: true`: Enable OCR image and scanned document text/table recognition in document parsing
- `X-Deidentify: true`: Enable automatic PII de-identification on crawled or parsed pages
- `X-Deid-Mode`: Set marker mode (`code` | `label` | `blank` | `asterisk` | `smart`, default: `code`)
- `X-Deid-Partial`: Preserve statistical prefixes (`true` | `false`, default: `true`)
- `X-Deid-Score`: Perform AI privacy completeness evaluation after redaction (`true` | `false`)
- `X-Adaptive: true`: Enable conservative adaptive selectors for CSS structured extraction
- `X-Adaptive-Id`: Adaptive profile identifier; only safe identifier characters are accepted
- `X-Adaptive-Threshold`: Adaptive selector confidence threshold from `0.5` to `0.95`

---

## 📄 License & Attribution

- **License**: Released under the **GNU Affero General Public License v3.0 ([AGPL-3.0](LICENSE))**.
- **Attribution**: Core module derived from [Jina AI](https://jina.ai) (`jina-ai/reader`). Special thanks to the Jina AI team and open-source community!

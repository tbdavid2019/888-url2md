# CHANGELOG

All notable changes, enhancements, and bug fixes for **888 URL to Markdown (`888-url2md`)** will be documented in this file.

## [2026.12.30.3] - 2026-12-30 - tar 8 相容 shim 取代 patch-package (tar 8 Compat Shim)

### Fixed
- **tar 8 相容層改為 `vendor/tar-compat` shim**（`tar` 直接相依 `file:vendor/tar-compat` + `overrides.tar = $tar`，shim 內部相依 `tar-8: npm:tar@8.2.3`）：2026.12.30.1 的 patch-package 作法在 CI 失敗——`@tensorflow/tfjs-node` 的 install script 在 postinstall 之前就以舊串流 API 呼叫 tar 8 而失敗，optional 相依被 npm 移除，patch-package 再因套件不存在而報錯。shim 本身即 `tar` 套件：`extract`/`x` 在有 `file`/`input` 時回傳 Promise（tar 8 原生行為，node-gyp 用法），無則回傳可 pipe 的 Writable（node-pre-gyp／tfjs-node 用法）；`create`/`c` 支援 callback。移除兩個 patch 檔。
- Replace the patch-package shims with a `vendor/tar-compat` package wired in via overrides, so the tar 8 stream/callback compatibility is present during dependency install scripts, not only after postinstall.

## [2026.12.30.2] - 2026-12-30 - minimatch 安全更新 (minimatch Security Update)

### Security
- **`minimatch` `11.0.11` → `11.0.31`**（top-level 與 `civkit`／`test-exclude` overrides 同步）：修復新發布的 Dependabot 警示 GHSA-p9q2-3w37-w9wr（`>= 11.0.0, < 11.0.25`，mergeRows 超線性編譯期 CPU DoS）。
- Raise the `minimatch` overrides to `^11.0.25` for GHSA-p9q2-3w37-w9wr.

## [2026.12.30.1] - 2026-12-30 - tar 8 與 koa 3.3.1 安全更新 (tar 8 & koa Security Update)

### Security
- **`tar` override `7.5.24` → `8.2.3`**：修復 22 個 Dependabot tar 警示（修復版 8.0.0／8.0.2）。tar 8 的 `extract()`／`create()` 改為 Promise API、不再回傳 Writable stream，`@mapbox/node-pre-gyp@1.0.9`（tfjs-node 安裝）與 `@tensorflow/tfjs-node@4.22.0` 的串流式解壓寫法會直接壞掉，因此新增 `patches/@mapbox+node-pre-gyp+1.0.9.patch` 與 `patches/@tensorflow+tfjs-node+4.22.0.patch`（postinstall 由 patch-package 套用）：緩衝 tarball 後以 tar 8 `input` API 解壓、`create` 改 Promise 鏈。已實測兩條解壓路徑與 patch 重新套用。
- **`koa@^2.15.4` override → `^3.3.1`**：civkit 內嵌的 koa `2.16.4` 落在 GHSA-hmmp-q352-cg4j（`<= 3.3.0`，Host header 驗證繞過）範圍，強制與根目錄共用 koa `3.3.1` 單一副本；civkit `KoaRPCRegistry` 於 koa 3.3.1 實測可正常建構。
- Upgrade the `tar` override to `8.2.3` with patch-package shims adapting `@mapbox/node-pre-gyp` and `@tensorflow/tfjs-node` to tar 8's Promise API, and force civkit's nested koa 2.16.4 onto koa `3.3.1`, clearing all 23 Dependabot alerts (tar ×22, koa ×1).

## [2026.12.29.2] - 2026-12-29 - 每週上游套件與執行環境自動更新 (Weekly Upstream Update)

### Updated
- **NPM 正式相依自動更新**：`robots-parser` (`3.1.2` → `3.1.3`)。
- **NPM 開發相依自動更新**：`@typescript-eslint/eslint-plugin` (`8.77.0` → `8.79.0`), `@typescript-eslint/parser` (`8.77.0` → `8.79.0`)。
- Automated weekly upstream update: 3 npm package(s).

## [2026.12.29.1] - 2026-12-29 - 每週上游套件自動檢查與推送流程 (Automated Weekly Upstream Update & Auto-Push)

### Added
- **Node.js 與 NPM 上游自動更新腳本及單元測試 (`scripts/update-upstream-deps.py`, `scripts/test_update_upstream_deps.py`)**：
  - 每週檢查 Node.js 26.x 最新版本（並核對 Docker Hub `library/node` tag 是否已發布）同步更新 `.nvmrc` 與 `Dockerfile`。
  - 自動更新相容的 `dependencies`、`devDependencies` 與 `overrides`（含 `civkit` 預發布追蹤），自動略過跨主版與固定相依（如 `tar` 與 `@typescript-eslint/parser` peer dependency 限制之 `typescript`），並協調更新 CalVer 與 `CHANGELOG.md`。
  - 新增 `unittest` 測試涵蓋 Node.js 主版過濾、semver 與 peer dependency 保護、固定套件略過及 Moli/NPM 合併更新流程。

### Changed
- **自動化每週檢查與直接推送主分支 (`.github/workflows/moli-upstream.yml`, `README.md`, `docs/decisions/ADR-003-moli-chrome-fallback.md`)**：
  - 將原本僅開立 PR 的 Moli 排程工作流程升級為整合檢查 Moli、Node.js 26.x 與 npm 套件，執行 `npm ci`、`lint`、`build`、`test:scripts`、`test:ocr`、`test:coverage`、多架構 Docker 建置與 Moli/Chrome/HTTPS 煙霧測試；全部通過後自動 commit 並 push 至 `main`，隨即以 `gh workflow run oss-image.yml --ref main` 觸發映像建置發布。
- Automate weekly Moli, Node.js 26.x, and compatible npm upstream checks in `.github/workflows/moli-upstream.yml` via `scripts/update-upstream-deps.py`, pushing verified updates directly to `main` and dispatching `oss-image.yml`.

## [2026.12.28.1] - 2026-12-28 - 上游套件與執行環境更新 (Upstream Packages & Runtime Update)

### Updated
- **Moli (`v1.1.34` → `v1.1.37`)**：固定 Moli `1.1.37`；amd64 / arm64 發行檔均通過 ELF 架構檢查與 SHA-256 驗證，並同步更新 `scripts/install-moli.sh`、`README.md` 與 `docs/decisions/ADR-003-moli-chrome-fallback.md`。
- **Node.js 執行環境 (`26.13.1` → `26.15.1`)**：更新 `Dockerfile` 基底映像與 `.nvmrc` 至 `26.15.1`。
- **NPM 正式／開發相依與 overrides**：
  - 升級 `civkit` (`^0.10.6-c771ad5`)、`puppeteer` (`^26.3.0`)、`set-cookie-parser` (`^4.1.1`)、`xpath` (`^0.1.0`)、`@nomagick/node-libcurl-impersonate` (`^5.2.8`)、`google-auth-library` (`^11.4.1`)、`jose` (`^6.3.1`)、`koa` (`^3.3.1`)、`lru-cache` (`^11.6.8`)、`stripe` (`^23.4.0`)。
  - 升級開發相依 `@types/koa`、`@types/node`、`@typescript-eslint/eslint-plugin`、`@typescript-eslint/parser`、`eslint`、`openai`。
  - 升級 `overrides`：`stream-json` (`3.9.1`)、`cron-parser` (`^5.12.1`)、`domutils` (`^4.1.2`)、`qs` (`^6.17.2`)、`basic-ftp` (`^6.2.8`)；`patches/minio+8.0.7.patch` 與 `patches/node-schedule+2.1.1.patch` 均套用通過。
  - 維持 `typescript` 於 `^6.0.3`（受 `@typescript-eslint/parser` peer dependency `<6.1.0` 限制）與 `tar` 於 `7.5.24`（`@mapbox/node-pre-gyp` 尚不相容 `tar@8`）。
- Pin Moli `1.1.37` (amd64 / arm64 verified by ELF & SHA-256), update Node.js runtime (`26.15.1` in `Dockerfile` and `.nvmrc`), and upgrade npm dependencies, devDependencies, and compatible security overrides.

## [2026.12.23.2] - 2026-12-23 - Moli 排程失敗自動開立 Issue 告警與更新腳本單元測試 (Moli Schedule Failure Issue Alert & Updater Unit Tests)

### Added
- **排程失敗可視化告警 (`.github/workflows/moli-upstream.yml`)**：
  - 賦予 `issues: write` 權限並新增 `if: failure()` / `if: success()` 步驟：當 `Check and Build Moli Update` 失敗時自動開立或留言更新 `[Automation] Moli upstream update check failed` Issue（附 Run URL），恢復成功後自動關閉該 Issue。
- **Moli 更新腳本合約單元測試 (`scripts/test_update_moli_release.py`, `package.json`, `.github/workflows/_test.yml`)**：
  - 新增 `unittest` 測試涵蓋 2 格 / 4 格縮排 `extract_old_checksums()` 解析、實檔 `scripts/install-moli.sh` 合約驗證、ELF/SHA-256 模擬更新流程，並加入 `npm run test:scripts` 於 CI 執行。

## [2026.12.23.1] - 2026-12-23 - Moli 上游版本更新與更新腳本修復 (Moli Upstream Update & Updater Fix)

### Fixed
- **修復 `scripts/update-moli-release.py` 排程更新腳本失敗問題**：
  - 修正 `extract_old_checksums()` 硬編碼 4 格縮排（`    {arch})`）比對 `scripts/install-moli.sh`（2 格縮排）導致每週 GitHub Actions 檢查拋出 `ValueError: substring not found` 的錯誤。
  - 在執行 Linux `amd64` 二進位檔 `--version` 檢查前加入主機作業系統與架構判斷（僅在 Linux `x86_64` / `amd64` 環境執行），保留 CI 嚴格驗證並避免於 macOS / arm64 本地執行出現 `Exec format error`。

### Updated
- 固定 Moli `1.1.34`（由 `v1.1.25` 升級）；`amd64` / `arm64` 發行檔均通過 ELF 架構檢查與 SHA-256 驗證，並同步更新 `scripts/install-moli.sh`、`README.md` 與 `docs/decisions/ADR-003-moli-chrome-fallback.md`。
- Pin Moli `1.1.34` (upgraded from `v1.1.25`); both `amd64` / `arm64` release archives passed ELF architecture and SHA-256 verification, with `scripts/install-moli.sh`, `README.md`, and `docs/decisions/ADR-003-moli-chrome-fallback.md` updated accordingly.

## [2026.12.08.6] - 2026-12-08 - Dependabot 安全修補：stream-json 升至 3.7.0 (Dependabot Security Remediation: stream-json 3.7.0)

### Security
- **修補 Dependabot Alert #99 (`package.json`, `package-lock.json`)**：
  - 升至 `3.6.0` 後新浮現的 stream-json 漏洞（FlexAssembler string/RegExp path filter 每容器啟動重組完整 key stack，O(depth²) CPU DoS），於 `3.7.0` 修復；透過 `overrides` 將 `stream-json` 由 `3.6.0` 升至 `3.7.0`（同為 3.x，minio 延遲載入 patch 不受影響，本地 `require('minio')` 仍正常）。

## [2026.12.08.5] - 2026-12-08 - Revert tar 8 升級：node-pre-gyp 不相容 tar 8 串流 API (Revert tar 8 Upgrade: node-pre-gyp Incompatible with tar 8 Streaming API)

### Reverted
- **回退 `tar` 至 `7.5.24`（revert 2026.12.08.4，`package.json`, `package-lock.json`）**：
  - `tar@8` 將 `tar.extract()` 改為 async 函式且必須傳 `file` 或 `input`，移除了串流 API；`@mapbox/node-pre-gyp`（1.0.9 與 2.0.3，最新穩定版；2.0.4-pre.0 亦未支援）安裝時以 `dataStream.pipe(tar.extract(...))` 下載解壓預編譯 binary，導致 Build and Push 在 `npm ci` 失敗（`extract needs input or file` / `dest.on is not a function`，`@nomagick/node-libcurl-impersonate` 安裝失敗，退回原始碼編譯亦失敗）。
  - 曾嘗試以 postinstall 腳本改寫 node-pre-gyp 改用 tar 8 的 `input` 選項，本地 `npm rebuild` 驗證通過，但 `npm ci` 會在 root postinstall 執行前就先跑各套件的 install 腳本，故修補來不及生效，乾淨安裝仍失敗；改寫 Dockerfile / workflow 或自行分叉 tar 的代價過高，故依決策 revert，不硬撐。
  - 22 個 tar 警示維持 open，待上游 node-pre-gyp 支援 tar 8 後再升級。

## [2026.12.08.3] - 2026-12-08 - 修復 stream-json 3.6.0 造成 minio 載入失敗 (Fix minio Load Failure from stream-json 3.6.0)

### Fixed
- **修復 `minio@8.0.7` 載入失敗 (`package.json`, `package-lock.json`, `patches/minio+8.0.7.patch`)**：
  - `stream-json@3.6.0` 升級後，Build and Push Container Image 在 Docker build 的 `npm run dry-run` 失敗（`Cannot find module 'stream-json/jsonl/Parser.js'`），因 `minio` 的 `notification.js` 在頂層 `require('stream-json/jsonl/Parser.js')`，而 `stream-json@3.x` 為 ESM-only 且無此檔案。
  - 新增 `patch-package@8.0.1`（devDependency）與 `postinstall` 掛鉤，將 `minio` 的 `stream-json` 載入改為延遲載入（僅在 bucket-notification 監聽時才 require）。本專案只用 `minio` 的 `putObject` / `getObject` / `statObject`，未使用 notification 監聽，故不影響既有功能；乾淨 `npm ci` 後 `require('minio')` 與 `tsc` 皆通過。

## [2026.12.08.2] - 2026-12-08 - Dependabot 安全修補：stream-json 大版升級 (Dependabot Security Remediation: stream-json Major Upgrade)

### Security
- **修補 Dependabot Alerts #9、#49、#50 (`package.json`, `package-lock.json`)**：
  - 透過 `overrides` 將 `stream-json` 由 `1.9.1` 強制升級至 `3.6.0`（1→3 大版，修補 JSONC parser / verifier 逐 chunk 重掃累積註解的效能型 DoS 漏洞）。
  - 注意：`stream-json@3.x` 為 ESM-only 且不再提供 `jsonl/Parser.js`（CJS），`minio@8.0.7`（最新版，仍要求 `stream-json ^1.8.0`）的 `notification.js` 在載入時 `require('stream-json/jsonl/Parser.js')` 會失敗，本地驗證 `require('minio')` 已確認拋出 `MODULE_NOT_FOUND`。依使用者 2026-12-08 決定仍先推上 main，後續依 Actions 結果評估修復或 revert。

## [2026.12.08.1] - 2026-12-08 - Dependabot 安全修補：glob 傳遞相依升級 (Dependabot Security Remediation: Transitive glob Upgrade)

### Security
- **修補 Dependabot Alert #95 (`package.json`, `package-lock.json`)**：
  - 透過 scoped `overrides` 將 `rimraf@^2.6.2`（`@tensorflow/tfjs-node` 鏈）與 `rimraf@^3.0.0`（`@mapbox/node-pre-gyp` 鏈）的 `glob` 升級至 `^14.0.6`，修補 glob `<= 14.0.5` 的 absolute `ignore` pattern 繞過漏洞。`rimraf` 在此專案僅由 `node-pre-gyp` 以純路徑 `rm.sync()` 呼叫，不會觸發 glob 回呼 API，故與 glob 14 的 Promise 式 API 相容。
  - `stream-json` Alerts #9、#49、#50 本次未升級：`minio@8.0.7` 依賴 `stream-json/jsonl/Parser.js` CJS 介面，而 `stream-json@3.x` 為 ESM-only 且無該檔案，升級會破壞 minio 執行期，需待上游 `minio` 支援後再升級；`tar` 20 個警示（7→8 大版）亦未動。

## [2026.12.07.1] - 2026-12-07 - 移除內建舊版 `containrrr/watchtower` Sidecar

### Changed
- 移除 `docker-compose.yml` 內已停更的 `containrrr/watchtower:latest`（`watchtower-url2md`）服務、`DOCKER_API_VERSION=1.44` 及 `com.centurylinklabs.watchtower.scope=url2md` 標籤，避免新機器部署時自動拉起過時且不相容新版 Docker Engine API 的 sidecar。
- 保留 `com.centurylinklabs.watchtower.enable=true`，統一交由主機級 `ghcr.io/nicholas-fedor/watchtower:latest` 管理自動更新。

## [2026.12.05.2] - 2026-12-05 - 升級同主版相依套件與文件解析安全修補 (Safe Dependency Upgrades & AnyDoc CVE Fix)

### Updated
- **升級同主版相容核心與開發相依套件 (`package.json`, `package-lock.json`)**:
  - **文件解析**：升級 `@firecrawl/anydoc` 至 `0.2.5`（含底層 `zip` 9.5.1 安全修補與 CSV/XLSX/ODS 表頭解析修復）。
  - **執行期相依**：升級 `@napi-rs/canvas` (`1.2.1`)、`@nomagick/node-libcurl-impersonate` (`5.2.5`)、`jose` (`6.2.19`)、`lru-cache` (`11.5.4`)、`maxmind` (`5.1.1`)、`robots-parser` (`3.1.2`)、`stripe` (`23.2.0`)、`undici` (`8.14.1`)。
  - **開發與型別工具鏈**：升級 `@types/koa` (`3.0.4`)、`@types/lodash` (`4.17.28`)、`@types/node` (`26.6.11`)、`@typescript-eslint/eslint-plugin` / `@typescript-eslint/parser` (`8.74.0`)、`eslint` (`10.16.0`)、`openai` (`7.71.0`)。

## [2026.12.05.1] - 2026-12-05 - Dependabot 安全修補與傳遞相依漏洞升級 (Dependabot Security Remediation & Transitive Dependency Updates)

### Security
- **修補 Dependabot 告警、PR #6 與 `npm audit` 安全漏洞 (`package.json`, `package-lock.json`)**:
  - 升級 `fast-xml-parser` 至 `5.12.1`（修補 XMLValidator 屬性掃描 ReDoS 與未終止 stop-node 掃描 CPU 耗損漏洞，涵蓋 PR #6 及 Dependabot Alerts #72, #84）。
  - 升級 `cross-spawn` 至 `7.1.2`（消除 `npm audit` 回報之 Critical Windows 命令注入漏洞）。
  - 透過 `overrides` 升級 `tar` 至 `7.5.24`（修補非有限 PAX size 繞過校驗之 High 嚴重性漏洞，涵蓋 Dependabot Alert #82；因 `@tensorflow/tfjs-node` 與 `node-gyp` 安裝腳本依賴 `tar@7` 串流 `tar.extract` API，維持 `7.x` 分支以避免破壞原生模組建置）。
  - 透過 scoped `overrides` 將 `civkit` 與 `test-exclude` 的 `minimatch` 升級至 `^11.0.10`（同時將 `eslint` 相關鏈結更新至 `11.0.10`），修補 globparts 放大 DoS 等漏洞，涵蓋 Dependabot Alert #71。
  - 透過 scoped `overrides` 將 `test-exclude` 與 `rimraf@^5.0.0` 的 `glob` 升級至 `^15.0.0`，修補 `ignore` 缺乏 `braceExpandMax` 限制漏洞，涵蓋 Dependabot Alert #73。
  - 保留 `minio@8.0.7` 所需之 `stream-json@1.9.1`（因 `minio` 依賴 `stream-json/jsonl/Parser.js` CJS 介面與 `.make()`，與 ESM-only 的 `stream-json@3.x` 不相容，相關 Dependabot Alerts #9, #49, #50 需待上游 `minio` 支援後升級）。

## [2026.11.17.1] - 2026-11-17 - 全面升級上游引擎與核心相依套件並修復安全漏洞 (Upstream Engine & Dependency Upgrades)

### Updated
- **Moli 無頭瀏覽器引擎升級 (`v1.1.14` $\rightarrow$ `v1.1.25`) (`scripts/install-moli.sh`, `README.md`, `docs/decisions/ADR-003-moli-chrome-fallback.md`)**:
  - 固定 Moli `v1.1.25`；`amd64` / `arm64` Linux 發行檔均通過 ELF 架構檢查與 SHA-256 校驗。
  - Pin Moli `v1.1.25`; both `amd64` / `arm64` release archives passed ELF architecture and SHA-256 verification.
- **核心文件與 PDF 解析套件升級 (`@firecrawl/anydoc` `0.2.4`, `pdfjs-dist` `6.5.438`, `@napi-rs/canvas` `1.1.1`)**:
  - 升級 `@firecrawl/anydoc` 至 `^0.2.4`（含自研 Excel 解析、LaTeX 公式與掃描頁偵測），並於 `src/services/binary-extractor.ts` 適配 `NeedsOcrError` (`code === 'needsOcr'` / `need OCR`)，確保掃描型 PDF 可正確轉入 PaddleOCR 流程。
  - 升級 `pdfjs-dist` 至 `^6.5.438`、`@napi-rs/canvas` 至 `^1.1.1`。
- **網路、瀏覽器與框架相依升級 (`package.json`, `package-lock.json`)**:
  - 升級 `@nomagick/node-libcurl-impersonate` 至 `^5.2.3`，並於 `src/services/curl.ts` 以原生 `Curl.setOpt` 實作 Chrome TLS/JA3/HTTP2 指紋設定取代移除的 JS wrapper。
  - 升級 `civkit` 至 `^0.10.5-2ed856a`、`puppeteer` 至 `^25.17.0`、`undici` 至 `^8.12.4`、`set-cookie-parser` 至 `^3.2.3`（移除過時之 `@types/set-cookie-parser`）、`koa` 至 `^3.3.0`、`linkedom` 至 `^0.18.15`、`lru-cache` 至 `^11.5.3`、`tiktoken` 至 `^1.0.22`、`google-auth-library` 至 `^11.3.4`、`jose` 至 `^6.2.17`、`maxmind` 至 `^5.1.0`、`dayjs` 至 `^1.11.23`、`tslib` 至 `^2.9.1`、`xpath` 至 `^0.0.36`、`mathml-to-latex` 至 `^1.8.0`、`stripe` 至 `^23.1.0`。
  - 升級開發與型別工具鏈：`typescript` (`^6.0.3`)、`@types/node` (`^26.6.6`)、`@types/koa` (`^3.0.3`)、`@types/lodash` (`^4.17.27`)、`@types/supertest` (`^7.2.1`)、`eslint` (`^10.15.0`)、`@typescript-eslint/*` (`^8.73.0`)、`c8` (`^12.0.0`)、`openai` (`^7.57.0`)、`replicate` (`^1.4.0`)、`supertest` (`^7.3.2`)、`pino-pretty` (`^13.2.0`)，新增 `eslint.config.mjs` Flat Config 並適配 ESM-only 套件匯入與 OpenAI v7 `ChatCompletionMessageFunctionToolCall` 型別窄化。

### Security
- **修復高風險套件漏洞 (`overrides` 與傳遞依賴升級)**:
  - 透過升級 `puppeteer`、`openai` 及 `overrides`（`tar` `7.5.23`、`qs` `^6.17.1`、`nodemailer` `^10.6.0`），完全消除 `npm audit` 原本檢出的 7 項 High 級別漏洞（`extract-zip`、`zod` 等），總告警數由 20 項降為 10 項（0 Critical / 0 High）。

### Fixed
- 清理 `CHANGELOG.md` 既有殘留合併標記行。

## [2026.11.12.1] - 2026-11-12 - 容器基底全面升級 Node.js 26 (v26.13.1) 與最新 CVE 安全防護加固 (Node.js 26 Runtime & Security Hardening)

### Security
- **容器運行環境升級 Node.js 26 (`v26.13.1`)**:
  - `Dockerfile` 基礎映像檔升級為 `node:26.13.1 AS base`，`.nvmrc` 更新為 `26.13.1`。
  - 完整防護 Node.js 官方 2026-11-11 發布之安全修補（包含多項 High severity 安全漏洞修復）。


## [2026.11.05.6] - 2026-11-05 - 全面去除技術括號贅字與文檔/Skill 多引擎規格同步 (UI Tab Jargon Cleanup & Multi-Engine Documentation Sync)

### Changed
- **前端導覽頁籤全面去除技術代號贅字 (`public/app.html`)**:
  - 徹底移除導覽頁籤上過度暴露內部實作與冗贅的英文技術括號：
    - `網頁搜尋 (Live SERP)` $\rightarrow$ **`網頁搜尋`**（英文介面：`Web Search`）
    - `網址轉換 (URL)` $\rightarrow$ **`網址轉換`**（英文介面：`URL Converter`）
    - `文件轉換 (Document)` $\rightarrow$ **`文件轉換`**（英文介面：`Document Converter`）
    - `圖片辨識 (OCR)` $\rightarrow$ **`圖片辨識`**（英文介面：`Image OCR`）
    - `隱私脫敏 (De-ID)` $\rightarrow$ **`隱私脫敏`**（英文介面：`Privacy De-ID`）
  - 同步清理導覽列靜態預設 HTML、多語系字典 (`translations['zh-Hant']`, `translations['en']`) 與標題宣告，提供使用者直覺俐落的產品介面。
- **專案 Agent 與對外 API 文檔規格同步 (`public/SKILL.md`, `public/llms.txt`, `public/llms-full.txt`, `src/api/crawler.ts`)**:
  - 去除 `AnyDoc Engine` / `Firecrawl AnyDoc` 等特定單一套件內部命名，正名為「**高鐵多引擎文件與 PDF 解析 (High-Speed Multi-Engine Document & PDF Parsing)**」。
  - 明確載明純 Rust 排版引擎與跨格式解析管線架構，以及已擴展之 500 頁與 256MB 動態參數規格。
- **本地 Agent Skill 擴充支援 (`~/.gemini/config/skills/create360-reader/SKILL.md`)**:
  - 擴充 `create360-reader` 技能定義，新增第 3 節「本機文件檔案上傳轉換（PDF、Word、Excel、PPT、EPUB、CSV 至 500 頁 / 256MB）」與第 4 節「圖片與 PDF OCR 辨識（PaddleOCR PP-OCRv4）」，並補充 `X-Deidentify: true` 隱私脫敏調用教學。

## [2026.11.05.5] - 2026-11-05 - 前端文件轉換頁籤去內部代號化與在地化用語優化 (UI Document Converter De-Branding & Terminology Optimization)

### Changed
- **前端導覽頁籤去除底層套件內部代號 (`public/app.html`, `README.md`)**:
  - 將導覽頁籤標籤由「`文檔解析 (AnyDoc)`」全面重構為「**`文件轉換 (Document)`**」（英文介面為 **`Document Converter`**），避免終端使用者誤解為僅能處理 Word 文件（`.doc`）或對底層套件名稱產生困惑。
  - 將前端 HTML Template、Meta 標籤、頁面操作按鈕與多語系字典（`i18n`）中的中國大陸用語「文檔」在地化修訂為台灣正體中文「**文件**」（如「上傳文件並轉成 Markdown」、「啟用 OCR 圖片/掃描文件文字辨識」）。
  - 同步更新繁體中文與英文版 `README.md` 中對應的前端操作區塊說明。


## [2026.11.05.4] - 2026-11-05 - Dependabot 安全修補與核心相依性漏洞升級 (Dependabot Security Vulnerabilities Remediation)

### Security
- **修補 Dependabot 警告與 npm audit 安全漏洞 (`package.json`, `package-lock.json`)**:
  - 升級 `undici` 至 `^7.30.1`（修補 cross-origin redirects 跨域重定向漏洞、TLS certificate bypass 與 DoS 等多項漏洞，涵蓋 PR #1 及 Dependabot Alerts #60-#62, #65-#69）。
  - 透過 `overrides` 升級 `express` 至 `^4.22.3` 與 `qs` 至 `^6.16.2`（修補陣列括號解析 DoS 漏洞與未捕捉之 TypeError DoS，涵蓋 PR #2 及 Dependabot Alert #64）。
  - 升級 `proxy-addr` 至 `^2.0.8`（修補 IPv4-mapped IPv6 trust subnet 偽造之 Critical 嚴重性 IP Spoofing 漏洞，Dependabot Alert #52）。
  - 升級 `body-parser` 至 `^1.20.9`（修補解壓縮 trailing bytes 造成之 High 嚴重性 DoS 漏洞，Dependabot Alert #56）。
  - 升級 `adm-zip` 至 `^0.6.1`（修補解壓縮任意路徑寫入、未限制記憶體分配與符號連結特權提升等 7 項 High 漏洞）。
  - 升級 `nodemailer` 至 `^10.3.1`（修補 SMTP AUTH 正則回溯 DoS、DKIM 標頭折疊 DoS、RFC 5322 註解解析等多項漏洞，涵蓋 Dependabot Alerts #47, #53, #57, #58, #59, #63）。
  - 升級 `decode-uri-component` 至 `^0.5.1` 與 `basic-ftp` 至 `^6.2.6`。
  - 固定 `@nomagick/node-libcurl-impersonate` 於穩定版 `5.0.4`，確保編譯型原生模組 API 一致性與執行期穩定。


## [2026.11.05.3] - 2026-11-05 - 前端動態限制參數化顯示與 OCR/PDF 擴展至 500 頁 (Dynamic Parameterized UI Limits & 500-Page OCR Scaling)

### Added
- **服務能力端點動態限制回傳 (`src/api/crawler.ts`)**:
  - `GET /api/capabilities` 新增 `limits` 欄位，回傳動態可配置的規格上限：`{ maxPages: number, maxFileSize: string, maxFileSizeMb: number }`。
  - 將後端環境變數 `PDF_MAX_PAGES`（預設提高至 `500` 頁）與 `BODY_PARSER_LIMIT`（預設 `256MB`）直接參數化暴露給客戶端與 AI Agent。
- **前端拖曳上傳區動態參數化顯示 (`public/app.html`)**:
  - 在「文件解析」（`#documents`）與「圖片與 PDF 辨識」（`#ocr`）的拖曳區域下方新增動態標籤 `.file-limits-badge`。
  - 根據後端 `/api/capabilities` 回傳之 `limits` 動態渲染「頁數：最多 {maxPages} 頁 / 尺寸：上限 {maxFileSize}」（英文介面為 `Pages: max {maxPages} / Size: max {maxFileSize}`），確保使用者一目了然且未來調整環境變數時自動連動更新。
  - 完整整合中英文雙語切換（`i18n`）即時刷新。

### Changed
- **PDF 與 OCR 頁數上限擴充至 500 頁 (`src/services/binary-extractor.ts`, `src/api/crawler.ts`, `docker-compose.yml`)**:
  - `BinaryExtractorService` 預設 PDF 頁數抽取上限由 100 頁大幅提升至 **500 頁**。
  - `renderAndOcrPdfPages` OCR 逐頁渲染預設上限提升至 **500 頁**，且手動指定 `maxPages` 時最高支援至 **1000 頁**。
  - `docker-compose.yml` 之 `PDF_MAX_PAGES` 預設值同步調整為 `500`。

### Tests
- **規格限制參數化單元測試 (`tests/unit/capabilities.test.ts`)**:
  - 驗證預設值、自訂環境變數覆寫以及無效輸入防禦之限制計算邏輯。
  - 驗證 OCR 逐頁渲染之動態上限（支援至 1000 頁）防禦機制。


## [2026.11.05.2] - 2026-11-05 - 大幅擴展 PDF 解析上限與 PaperPilot OCR 全面提速 (Enlarge PDF Limits & PaperPilot OCR Scaling)

### Changed
- **PaperPilot 逾時與能力全面擴充 (`src/services/paperpilot-client.ts`)**:
  - `PAPERPILOT_TIMEOUT_MS` 預設值由 30 秒提高至 **120 秒**（2 分鐘），支援處理上百頁大型論文、工程圖紙與書籍。
  - `extractMarkdown` 支援動態逾時覆寫，並於發往 PaperPilot Gateway 時主動帶入 `X-With-Ocr` 與 `X-Extract-Tables` 標頭，精準觸發純 Rust 原生 PaddleOCR (`rten`) 與多維表格重構。
- **PDF 頁數上限倍增 (`src/services/binary-extractor.ts`, `src/api/crawler.ts`)**:
  - PDF 頁面抽取與 OCR 渲染上限由 20 頁提高至 **100 頁**，並支援透過環境變數 `PDF_MAX_PAGES`（預設 `100`）彈性調整。
  - `/api/ocr` 端點之 `maxPages` 上限由 50 頁倍增至 **100 頁**，預設自動掃描頁數由 20 頁提高至 50 頁。
  - 在 `/api/ocr` 處理 PDF 時，若 PaperPilot 處於就緒狀態，優先透過純 Rust 引擎直出 Markdown，免除產生數十張 Canvas PNG 圖片之龐大記憶體負擔。
- **HTTP 上傳與 BodyParser 限制大幅放寬 (`src/services/registry.ts`, `docker-compose.yml`)**:
  - 核心請求解析上限 `_BODY_PARSER_LIMIT` 由 102MB 提高至 **256MB**（支援 `BODY_PARSER_LIMIT` 環境變數自訂），可輕鬆上傳 200MB+ 之超大高解析掃描 PDF。

## [2026.11.05.1] - 2026-11-05 - 整合 PaperPilot 快速 PDF 轉 Markdown 與純 Rust OCR 微服務 (PaperPilot Pure-Rust Engine Integration)

### Added
- **PaperPilot Pure-Rust PDF & OCR 側車微服務整合 (`src/services/paperpilot-client.ts`)**:
  - 新增 `PaperPilotClientService` 服務，透過 HTTP/REST 介接 [PaperPilot Gateway](https://github.com/KrushnaVardhanReddy/PaperPilot)（基於 Axum 構建之純 Rust 引擎）。
  - 支援 Tika 相容之 `/tika/json/md` 與 `/tika/text` 端點，以純 Rust 的 `pdf_oxide` / `lopdf` 引擎即時抽取佈局感知（Layout-aware）Markdown 與結構化表格，並可原生利用 Rust 版 PaddleOCR (`rten`)，免除重型 Python 依賴。
  - 具備自動節點探活（`/health`、`/`）、延遲監控（`latencyMs`）以及智慧冷卻降級（Anti-thundering-herd Cooldown）機制。
- **PDF 解析管線優先雙軌策略 (`src/services/binary-extractor.ts`)**:
  - 在 `BinaryExtractorService.localFileToSnapshot` 處理 PDF 時，若 `PaperPilotClientService.isAvailable()`，優先調用 PaperPilot 進行極速抽取並標記 `traits: ['blob', 'paperpilot']`。
  - 若 PaperPilot 未部署、未配置或暫時不可用，自動無縫回退（Fallback）至內建的 `AnyDoc` $\rightarrow$ `PDFExtractor` (`pdfjs-dist`) $\rightarrow$ 啟發式標題演算法與 PaddleOCR 微服務，保證 100% 穩定性與向下相容。
- **微服務能力與狀態監控端點 (`src/api/crawler.ts`)**:
  - 在 `GET /api/capabilities` 中新增 `paperpilot` 狀態欄位 (`data.paperpilot`)。
  - 新增獨立狀態探測端點 `GET /api/paperpilot/status`，供 Prometheus、Agent 或運維監控 PaperPilot 連線與節點健康狀況。
- **Docker Compose 配置 (`docker-compose.yml`)**:
  - 在 `888-url2md` 服務環境變數中新增 `PAPERPILOT_ENDPOINT`、`PAPERPILOT_ENABLED`、`PAPERPILOT_TIMEOUT_MS`。
  - 新增可選的 `paperpilot` 側車容器定義（`profiles: ["paperpilot", "all"]`，映像檔 `ghcr.io/krushnavardhanreddy/paperpilot:latest`，連接埠 `7823:7823`）。
- **完善的單元測試與端到端模擬套件 (`tests/unit/paperpilot-client.test.ts`)**:
  - 涵蓋配置解析、Tika 4 JSON 解析、`/tika/text` 404 降級處理、連線錯誤冷卻以及與 `BinaryExtractorService` 的集成測試。

## [2026.10.25.1] - 2026-10-25 - 容器基底全面升級 Node.js 26 (v26.12.1) 與最新 CVE 安全防護加固 (Node.js 26 Runtime & Security Hardening)

### Changed
- **容器運行環境升級 Node.js 26 (`v26.12.1`)**:
  - `Dockerfile` 基礎映像檔升級為 `node:26.12.1 AS base`，`.nvmrc` 更新為 `26.12.1`。
  - 全面啟用最新 V8 引擎，提升大量網頁爬取、HTML 轉 Markdown 與文字清理之執行效能與垃圾回收（GC）效率。
  - 完整防護 October 2026 官方安全公告 CVE（包含 CVE-2026-111497 Brotli 解碼器越界寫入 RCE 漏洞、CVE-2026-105482/83/69 等）。
  - CI/CD 流程（`.github/workflows/oss-image.yml`、`moli-upstream.yml`）同步升級 Node 26 執行環境。
  - 修復 Debian 13 (Trixie) 套件相容性：使用 `/etc/apt/keyrings/google-chrome.gpg` 替代棄用的 `apt-key`，並移除 Trixie 已下架的 `fonts-kacst`。

## [2026.10.18.7] - 2026-10-18 - 強化台灣身分證與統編前後文語意保護機制 (Context-Aware TWID & Tax ID Protection)

### Fixed
- **台灣身分證字號與統一編號前後文感知遮蔽 (`src/services/deidentification/patterns.ts`, `detector.ts`)**:
  - 原先 `tw-id`（台灣身分證字號）與 `tw-tax-id`（統一編號）僅依賴嚴格的最後一碼檢核碼驗證 (`isValidTwId` / `isValidTaxId`)；當使用者輸入手打之測試證號、OCR 辨識尾碼微偏或尾碼不符標準權重（如 `身分證 A123947473`，其標準檢核尾碼為 `4` 而非 `3`）時會被跳過不遮蔽。
  - 現已擴充 `detector.ts` 前文視窗至 16 字元，並於 `tw-id` 與 `tw-tax-id` 加入前後文語意感知：只要前方明確出現「`身分證` / `身份證` / `統一證號` / `居留證` / `證號` / `ID`」或「`統一編號` / `統編` / `Tax ID`」等標籤，即使尾碼檢核不符亦強制視為敏感證號予以遮蔽保護（例如 `專案經理陳國豪（身分證 A123947473）` 精確遮蔽為 `專案經理陳○○（身分證 A1○○○○○○○○）`），同時在無標籤的一般文本中維持嚴格檢核碼驗證以避免誤殺普通編號。

## [2026.10.18.6] - 2026-10-18 - 完整移植 5 種遮蔽標記、15 類精細保留調整、15+N 規則管理與徹底隱藏內部基礎架構名稱 (Full De-ID Masking & Rules Parity + Zero Internal Tech Exposure)

### Added
- **5 種遮蔽標記模式完整實現 (`src/services/deidentification/mask.ts`, `redactor.ts`, `types.ts`)**:
  - 完整移植 `dean9703111/data-deidentification` 遮蔽引擎並擴充為 5 種標記模式：
    1. `code`（編碼）：可逆標記格式 `[類別:代碼]`（如 `王[姓名:6e679d]`，搭配保留前綴）。
    2. `label` / `category`（類別）：純類別佔位符 `[類別]`（如 `王[姓名]`）。
    3. `blank` / `mask`（空白佔位）：全形圓圈佔位符 `○○○`（如 `王○○`、`A1○○○○○○○○`）。
    4. `asterisk` / `star`（星號遮蔽）：星號遮罩 `***`（如 `王**`、`A1********`、`0912-***-***`）。
    5. `smart`（智慧遮罩 `OO/***`）：依類別智慧格式化遮罩（如姓名 `王OO`、身分證 `A12******9`、手機 `0912-***-678`、市話 `02-****-56`、地址 `台北市信義區***`、信箱 `ma***@mail.example.org`、公司 `築夢**股份有限公司`、統編 `04*****7`）。
- **3 段全域保留與 15 類別獨立保留微調面板 (`public/app.html`, `src/services/deid-service.ts`)**:
  - 前端新增 Segmented Control 切換「保留模式」：`部分保留 (preview)`、`全部隱藏 (none)`、`自訂 (custom)`。
  - 新增可摺疊「**依類別調整 (15 類)**」設定面板：支援 15 個個資類別獨立啟用/停用勾選、彩色類別標籤、各類別專屬保留策略下拉選單（`部分保留（標準）`、`全部隱藏`、`保留姓氏`、`保留到縣市`、`保留到縣市＋鄉鎮市區`、`保留前／後幾碼` [可自訂前 N 碼 / 後 M 碼]、`以分隔字元為界` [可自訂分隔符與保留之前/之後]），並提供即時動態輸出預覽。
- **15 項內建偵測規則檢視器與自訂 RegExp 規則管理器 (`GET /api/deid/rules`, `public/app.html`)**:
  - 後端新增 `GET /api/deid/rules`（相容 `/v1/deid/rules`）端點，回傳台灣格式 7 項與國際通用格式 8 項共 15 條內建規則定義。
  - 前端新增可摺疊「**偵測規則設定（台灣格式 7 項・國際與通用格式 8 項・自訂規則）**」面板：支援分組「全部啟用」切換、單一規則勾選啟用/停用、點擊「`[查看規則]`」展開完整正規表達式與演算法檢核說明（如統編邏輯乘積和、Luhn 檢核、IBAN mod-97），以及「`＋ 新增自訂規則`」表單（支援規則名稱、15 類別歸屬、RegExp 語法即時驗證與「填入範例」一鍵帶入員工編號 `EMP-\d{6}`）。

### Security & Privacy (Zero Internal Tech Exposure)
- **徹底移除前端與公開 API 之內部底層技術名稱揭露 (`public/app.html`, `src/api/crawler.ts`, `public/SKILL.md`, `public/llms.txt`, `public/llms-full.txt`)**:
  - 前端 UI (`public/app.html`)、變數命名與國際化字串全面移除內部評估節點與模型代號，統一呈現為「AI 隱私脫敏完整度評估」與「AI 文本個資風險評估」。
  - 後端 `/api/capabilities`、`/api/deid`、`/api/deid/score` 與爬蟲 `formatted.deid` 響應全面過濾內部節點 URL、模型名稱與原始底層回應（僅保留 `available`, `hasPii`, `piiProbability`, `completenessScore`, `riskScore`, `latencyMs`）。

## [2026.10.18.5] - 2026-10-18 - 修復前端去識別化 RPC 響應解包與異常捕獲 (Fix De-ID RPC Response Unwrap & Hardened Error Handling)

### Fixed
- **前端 RPC 資料解包修正 (`public/app.html`)**:
  - 修正前端 `deidForm`、`deidScoreBtn` 與 `deidRestoreBtn` 直接存取 `data.text`、`data.clefScore` 等欄位之問題。由於 Civkit RPC 返回格式包含標準信封 `{ code: 200, status: 20000, data: { ... } }`，已統一修正為 `const payload = res?.data || res` 進行解包，徹底消除 `data.text` 為 `undefined` 導致 `markdown.length` 拋出 `TypeError: Cannot read properties of undefined (reading 'length')` 的問題。
  - `showResult()` 函數強化防禦性檢查：針對傳入之 `markdown` 預設為空字串並轉型驗證，避免非字串或未定義值引發前端渲染中斷。
  - 改善錯誤提示：去識別化、打分與還原操作之 `catch` 區塊改用專屬的 `deidFailed` 國際化翻譯（中英雙語），向使用者呈現明確的後端錯誤訊息而非模糊的「未知錯誤」。
- **Codex Code Review 驗證**:
  - 通過本機 `codex review --uncommitted` 對前端 JavaScript 與 RPC 互動代碼進行全面代碼審查。

## [2026.10.18.4] - 2026-10-18 - Skill 與 llms.txt 全量同步 De-ID 個資脫敏規格 (Sync De-ID Spec to Skill & LLMs Docs)

### Added
- **AI Agent Skill 規格全量同步 (`public/SKILL.md` 與 `generateSkillMd()`)**:
  - 新增章節 `### 6. PII De-Identification & Privacy Shield (Taiwan & Intl Rules + Clef / Jev Scoring)`。
  - 明確定義獨立呼叫端點：`POST /api/deid` (可逆脫敏與 CSV 輸出)、`POST /api/deid/score` (Clef 隱私風險評估)、`POST /api/deid/restore` (CSV 映射表還原)。
  - 明確定義爬蟲與文檔解析整合：說明任何網頁或文檔轉譯請求均可帶入 `X-Deidentify: true`、`?deid=true` 或 `"deid": true` 於送入 LLM 上下文前預先脫敏。
  - 在 `### 10. Optional Headers` 加入 `X-Deidentify`、`X-Deid-Mode`、`X-Deid-Partial`、`X-Deid-Score` 標頭規範。
- **LLM Discovery 文件全量同步 (`public/llms.txt`, `public/llms-full.txt`, `generateLlmstxt()`)**:
  - 在 Capabilities 區塊加入 PII De-Identification 核心能力說明。
  - 在 Endpoints 清單加入 `/api/deid`、`/api/deid/score`、`/api/deid/restore`。
  - 在 Quick Usage Examples 加入 Section 6 完整的 curl 指令呼叫範例。
  - 在 Optional Customization Headers 清單補齊 De-ID 標頭矩陣。

## [2026.10.18.3] - 2026-10-18 - 補齊 Docker Compose 容器 OCR 與 Clef/Jev 環境變數透傳 (Pass OCR & Clef Env to Container)

### Fixed
- **Docker Compose 環境變數透傳補齊**: 在 `docker-compose.yml` 之 `888-url2md` 服務環境變數清單中補齊 `OCR_SERVICE_URLS`（預設指向 `https://ocr.aiurl.tw`）、`OCR_SECRET_KEY`、`OCR_TIMEOUT_MS`、`OCR_HEALTH_TIMEOUT_MS`、`OCR_POLL_INTERVAL_MS`，以及 Clef/Jev 去識別化打分服務相關變數（`CLEF_PRIMARY_URL`、`CLEF_FALLBACK_URL`、`TYPESAFE_API_URL`、`TYPESAFE_API_KEY`、`JEV_API_KEY`）。
- **前端 OCR 功能頁籤恢復**: 修正因未透傳 `OCR_SERVICE_URLS` 導致 `/api/capabilities` 之 `ocr.available` 被誤判為 `false`，進而使前端動態探測將「圖片辨識 (OCR)」頁籤隱藏的問題。更新後前端首頁完整呈現 5 個功能頁籤（即時搜尋、網址轉換、文檔解析、圖片辨識 OCR、隱私脫敏 De-ID）。

## [2026.10.18.2] - 2026-10-18 - 修正 civkit 多路由 Method 名稱衝突 (Fix Duplicate RPC Names)

### Fixed
- 為 `deidentifyCtrl`、`scorePrivacyCtrl` 與 `restoreDeidCtrl` 的多個 `@Method` 裝飾器賦予唯一 RPC 方法名稱（如 `scorePrivacy`、`scorePrivacyV1`、`scorePrivacyLegacy` 等），消除 Docker build 階段 `npm run dry-run` 拋出之 `Duplicated RPC: scorePrivacyCtrl` 衝突錯誤。

## [2026.10.18.1] - 2026-10-18 - 個資去識別化引擎與 Clef 隱私評估整合 (PII De-identification & Clef Privacy Shield)

### Added
- **繁中與國際規則個資去識別化核心 (`src/services/deidentification/`)**:
  - 支援台灣身分證字號 (TWID) 字母權重模數檢核、統一編號 (統編) 2023 最新 mod-5/10 演算檢核、台灣手機號碼 (`09xx`)、市內電話 (`02..08`)、台灣地址結構（含縣市區鄉鎮路段巷弄號樓）、百家姓與中文姓名上下文評估與停用詞過濾、公司名稱、電子郵件、IPv4/IPv6、國際信用卡 (Luhn 檢核)、美國 SSN、國際電話、IBAN (mod-97) 與出生日期檢驗。
  - 支援三種標記模式：隨機十六進位代碼可逆標記 (`code`, 如 `[姓名:王8f2a1b]`)、類別標記 (`category`, 如 `[姓名]`)、符號遮罩 (`mask`, 如 `○○○`)。
  - 支援統計保留模式（保留姓氏、身分證首兩碼、電信前綴 `0912-`、縣市區域碼，便於統計分析）。
  - 提供標準 RFC 4180 CSV 映射表匯出與無損還原機制 (`restore`)。
- **3 級容錯 Clef / Jev System One 隱私評估客戶端 (`src/services/systemone-client.ts`)**:
  - 三階層自動故障轉移架構：
    1. Primary: 自建 Clef-Flash (`https://clef.create360.ai/v1/systemone`，回應 <200ms)
    2. Fallback 2: 自建備援節點 Clef-Flash-Q4 (`https://clef.aiurl.tw/v1/systemone`)
    3. Fallback 3: TypeSafe 官方 Jev 服務 (`https://api.typesafe.ai/v1/systemone`，透過環境變數注入金鑰)
  - 支援未脫敏文本個資暴露風險評估 (`scoreRawPrivacy`，包含 `has_pii` 及 5 級風險評分) 與去識別化完整度評估 (`scoreDeidCompleteness`，包含 `unmasked_pii_exists` 及 5 級完整度評估)。
- **純後端獨立 API 端點**:
  - `POST /api/deid` (相容 `/v1/deid`): 提供下游應用程式呼叫純文字/Markdown 個資去識別化，支援回傳 JSON 或 text/markdown，並附帶 CSV 映射表與 Clef 評估。
  - `POST /api/deid/score` (相容 `/v1/deid/score`, `/api/privacy/score`): 評估文字的個資暴露風險與機率。
  - `POST /api/deid/restore` (相容 `/v1/deid/restore`): 憑 CSV 或映射資料還原被去識別化的原始文本。
  - `GET /api/capabilities`: 動態提供 `deid` 支援狀態與節點資訊。
- **爬蟲與文檔解析無縫整合**:
  - `CrawlerOptions` 新增 `deid`, `deidMode`, `deidPartial`, `deidScore` 參數。
  - 網頁爬取與文檔轉譯支援 `?deid=true` 與 HTTP 標頭 `X-Deidentify: true`、`X-Deid-Mode`、`X-Deid-Partial`、`X-Deid-Score`，轉譯後輸出自動去除個資並附帶去識別中繼資料。
- **前端 Web 介面整合 (`public/app.html`)**:
  - 新增「隱私脫敏 (De-ID)」獨立導覽頁籤與 `#deid` 操作區塊，提供互動式輸入、標記模式選擇、部分保留切換、Clef 打分開關、一鍵 CSV 下載、僅風險評估與憑表還原功能。
  - 在網址轉換與文檔上傳區新增「啟用個資去識別化」快速勾選選項。


### Changed
- 提高工具區標題字級，讓桌面與手機版標題相對 16px 內文都有明確的尺寸層次；同步更新雙語 README 與 OG 快取版本。

## [2026.10.16.5] - 2026-10-16 - 手機版響應式優化 (Mobile Responsive Polish)

### Changed
- 700px 以下改用 2×2 工具導覽、16px 表單字級與滿版主要按鈕，調整上傳區高度／內距和 OCR 選項字級，並重排結果工具列與頁尾；400px 以下再收緊外側與卡片留白。
- 空白狀態列收合多餘高度但保留即時訊息區域，長檔名／狀態訊息可在窄螢幕換行；工具與結果錨點會避開 sticky 導覽列。

## [2026.10.16.4] - 2026-10-16 - 工具頁標題視覺微調 (Tool Heading Polish)

### Fixed
- 移除工具卡片標題左側的粗色條，保留五色系統在頁首、導覽、按鈕、圖示與狀態中的配置。

## [2026.10.16.3] - 2026-10-16 - Pantone Saffron 全頁配色與表單留白 (Pantone Saffron Page Palette & Form Spacing)

### Changed
- 建立全頁五色基底與明暗階調：Pantone Saffron `#FFB010`、深海藍 `#17324D`、陶土橘 `#A9471D`、暖奶油白 `#FFF9E8`、深墨色 `#2B251A`。將 Saffron 用於滿版頁首與主要按鈕，深海藍用於導覽列，陶土橘用於區塊標題側邊色條、拖放圖示與狀態細節，暖奶油白與深墨色承載工具面板和內容。
- favicon、Apple Touch Icon、PWA icons、OG 分享圖同步採用 Saffron 底色；拉開搜尋／網址輸入框與主要按鈕的間距，更新 OG 快取版本與雙語 README。

### Fixed
- 強化 Saffron 主要按鈕與奶油白導覽文字的可辨識邊界，確保導覽項目在預設、目前選取及鍵盤焦點狀態都有足夠對比；加入滿版色帶的水平溢出 fallback。
- 統一品牌圖示與頁面使用相同的深墨色字樣，並垂直置中 favicon／PWA app icon 的標誌。

## [2026.10.16.2] - 2026-10-16 - 單頁工具導覽與 Pantone 橘色品牌識別 (Single-Page Tools & Pantone Orange Identity)

### Changed
- 將首頁搜尋、網址、文件與 OCR 工具改為單頁區塊，加入可直接連結的 `#search`、`#urls`、`#documents`、`#ocr` 錨點導覽。
- 改以 Pantone Orange 021 C 數位近似色呈現橘底品牌圖示，字樣上下排列為「888／url2md」；同步重繪 favicon、Apple Touch Icon 與 OG 分享圖片，並更新 Web App manifest。
- 精簡雙語首頁欄位提示，補上表單旁即時狀態、拖放區鍵盤操作與中英動態文案，修正 WCAG AA 文字與控制項對比。
- 更新 OG 分享卡片快取版本、社群圖片中繼資料與 Web App 192px／512px 圖示。同步更新雙語 README。

## [2026.10.16.1] - 2026-10-16 - OCR 預設逾時延長至兩分鐘 (Two-Minute OCR Timeout)

### Fixed
- 將 OCR client 單次節點請求的預設逾時由 30 秒延長至 120 秒，讓純 CPU OCR 有更充足的處理時間；仍可透過 `OCR_TIMEOUT_MS` 覆寫。
- 同步更新中英文 README 與 OCR 部署設定範例。

## [2026.10.08.1] - 2026-10-08 - Grafana 網域表格欄位修正 (Grafana Domain Table Columns)

### Fixed
- 修正 Top target domains 與 Average request latency by target domain 的 Flux 分組，讓 Grafana 表格以每個網域一列顯示網域名稱和對應數值，並套用全域排序與前 20 名限制。

## [2026.10.07.5] - 2026-10-07 - 2md Grafana 請求監控 (2md Grafana Request Analytics)

### Added
- 新增 SQLite request log 的唯讀分鐘彙總，經 Telegraf 寫入既有 InfluxDB，並建立獨立的 `2md.aiurl.tw` Grafana dashboard。
- Dashboard 顯示 API request/target 數量、狀態碼、錯誤率、耗時、網域排行與批次流量；原始 IP、URL、User-Agent 和錯誤訊息不匯入 InfluxDB。

## [2026.10.07.4] - 2026-10-07 - Moli 每週版本檢查與候選建置 (Weekly Moli Release Check & Candidate Build)

### Added
- 新增每週 Moli stable release 檢查；新版本會驗證 amd64 / arm64 官方檔案、SHA-256 與 ELF 架構，執行遠端回歸和多架構候選映像建置，通過後自動建立或更新 PR。
- PR 合併後沿用現有 GHCR `latest` 發布及三台 Watchtower 更新流程。

## [2026.10.07.3] - 2026-10-07 - Moli 截圖風險隔離與視覺路由 (Moli Screenshot Risk Isolation & Visual Routing)

### Fixed & Hardened
- Moli 一般文字擷取改在沒有實際 layout/paint 的模式執行，也不拍 viewport 或 full-page 截圖；截圖、虛擬捲動、隱形元素幾何處理與自訂 viewport 請求改由 Chrome 執行。
- 新增視覺與幾何路由測試及深 DOM 截圖走 Chrome 的整合驗證。正式 Moli v1.1.14 遠端重現深 DOM renderer stack overflow 與 DOM mutation 後 geometry 過期；遠端回歸通過 498 項單元測試、405 項 API 測試、公開 HTTPS、Moli 文字路徑及冷啟動 Chrome fallback。

## [2026.10.07.2] - 2026-10-07 - 瀏覽器啟動預算與收尾等待修正 (Browser Startup Budget & Finalization Wait)

### Fixed
- Moli 採原生 HTTPS 網路流程與 CDP 事件觀察，使用 native private-network 過濾與連線上限，避開 Fetch 暫停／繼續造成 HTTPS 卡住；每請求代理使用 Chrome，額外 headers 透過原生介面設定。
- Chrome 冷啟動預設限制為 10 秒，使用可取消的啟動控制器關閉逾時程序；個別請求的剩餘時間限制亦適用等待共用啟動，避免超出瀏覽器總預算。
- 快照迴圈等待最終擷取流程完成，補上頁面關閉與絕對逾時檢查，避免已結束的導覽 Promise 造成反覆等待。
- 新增共用啟動的請求取消測試及公開 HTTPS 回歸腳本；遠端 497 項單元與 405 項 API 測試通過，正式私有網路政策下的 HTTPS 擷取由 Moli 完成（889 ms、Chrome 使用量 0），洪峰仍受 2 個 Chrome 頁面與排隊逾時上限保護。

## [2026.10.07.1] - 2026-10-07 - Moli 優先與受控 Chrome 備援 (Moli Priority & Bounded Chrome Fallback)

### Added & Changed
- Docker 內建 SHA-256 驗證的 Moli v1.1.14（amd64 / arm64），預設啟用 `MOLI_ENABLED=true`；網頁瀏覽器渲染採 Moli 優先，可用 `MOLI_ENABLED=false` 切回 Chrome。
- 透過 Puppeteer CDP 共用既有擷取、請求攔截與安全檢查；Moli 採 loopback-only 自管程序與共用啟動流程。SERP 專用操作沿用 Chrome 並共用容量限制。
- Moli 與 Chrome 分別設有頁面併發、有限 FIFO 與排隊逾時；Chrome 預設 2 個頁面、16 個排隊請求，透過啟動間隔與 jitter 控制 fallback 洪峰。
- Moli 引擎失敗加入熔斷、冷卻及單一恢復探測；fallback 在首份可用快照送出前最多一次，先關閉主引擎頁面，再使用共同剩餘時間預算執行 Chrome。
- 新增容量／熔斷／串流重試測試、遠端容器整合測試腳本、雙語設定文件與 ADR-003。容量限制範圍為每個程序／容器；叢集總上限需依實例數加總。
- **遠端驗證**：完整 amd64 Docker 映像編譯成功，496 項單元測試與 405 項 API 測試通過；Moli 動態內容與實際截圖成功，Chrome 冷啟動洪峰受併發上限與 `50303` 排隊逾時保護。

## [2026.09.28.7] - 2026-09-28 - 阿拉伯數字題目大題誤判隔離與邊緣橫幅佔用防禦 (Arabic Question Header Isolation & Robust Banner Exclusion)

### Fixed & Hardened
- **阿拉伯數字試題大題標題誤判隔離（Arabic Question Header Isolation）**：
  - 根據 Codex 審查意見，修正 `SECTION_HEADER` 正則表達式將包含阿拉伯數字（如 `1. 太陽對我微笑`、`2. 做事要持之以恆`）誤判為 `###` 大題標題的缺陷。
  - 將阿拉伯數字序號嚴格限定於 `ITEM_START`，確保題目項目以普通內文換行輸出，僅保留國字大題（如 `一、`、`二丶`、`三、`、`丶國字注音`、`、成語測驗`）作為 `###` 二級大題標題。
- **少數短欄位下長橫幅佔用無條件排除（Unconditional Tall Banner Exclusion）**：
  - 修正原先 `if len(tier_items) < 5: tier_items = items` 在短欄位少於 5 個時會將跨層長橫幅加回 `occupancy` 計算，導致上下分層分隔線被橫幅填滿而錯失分割的問題。
  - 即使短欄位數量稀少，高度 > 55% 頁高之長橫幅亦一律排除於水平空隙計算之外；若所有欄位皆為長欄位則判定為單層文件，徹底根絕分層失效邊界條件。
- **單元測試強化**：在 `deploy/ocr/test_ocr_markdown.py` 新增 `test_vertical_arabic_numbered_items_remain_body_text` 與 `test_vertical_tall_banner_with_few_short_items_splits_lanes`，全量單元測試 100% 通過。
- **`package.json`**：版本號更新至 `2026.09.28.7`。

## [2026.09.28.6] - 2026-09-28 - 繁體中文直排（豎排）閱讀流向與非零原點邊界硬化 (Vertical Layout Natural Flow & Nonzero Origin Boundary Hardening)

### Fixed & Hardened
- **邊緣欄位自然閱讀流向維護（Natural Right-to-Left Reading Flow for Outer Columns）**：
  - 根據 Codex 代碼審查反饋，徹底移除將外側邊緣欄位誤判為 Margin Header 並強行抽離本文的截斷邏輯。
  - 直排（豎排）排版天然由右至左讀取，右側邊緣抬頭欄位自然排列在首位，而左側邊界尾段落款（如文章結尾、註腳）得以嚴格保留在最後讀取位置，防止左側結尾被誤升為頂部 `#` 標題。
- **非零 Y 原點佔用掃描位移修復（Nonzero Y Origin Offset in Lane Divider Detection）**：
  - 修正多層試卷上下分欄（Lane Dividers）的空隙掃描邏輯。原先以 `page_h` 計算之相對索引直接查詢 `occupancy`，當 OCR 幾何座標具有非零原點（`min_y > 0`）時會造成掃描區間偏移而遺漏水平隔線。
  - 改以絕對座標 `y_abs`（`min_y + 0.15 * page_h` 至 `min_y + 0.85 * page_h`）為基準，精確映射至 `idx = y_abs - y_floor` 陣列索引，並直接產出絕對 Y 軸分割點。
- **跨層長方框幾何過濾（Multi-Tier Gap Filtering for Tall Banners）**：
  - 針對高度超過 55% 頁高之貫穿型邊緣橫幅（如考卷滿版校名抬頭），在計算水平空隙時予以排除，杜絕邊緣縱向橫幅阻礙中央水平分割線識別的問題。
- **OCR 筆畫殘缺容錯強化（Stroke-Degraded Section Header Detection）**：
  - 擴充大題與題目序號正規表達式（`SECTION_HEADER` / `ITEM_START`），支援注音或筆畫殘缺（如 `一、` 被誤辨識為單一符號 `丶`、`丨`、`—`）時依然能精確識別為大題標題，保障標題獨立成行與折行黏合機制順暢運作。
- **單元測試強化**：在 `deploy/ocr/test_ocr_markdown.py` 新增左側高欄位自然流向測試（`test_vertical_tall_outer_edge_columns_remain_in_flow`）與非零 Y 原點分層測試（`test_vertical_nonzero_y_origin_lane_detection`）。
- **`package.json`**：版本號更新至 `2026.09.28.6`。

## [2026.09.28.5] - 2026-09-28 - 繁體中文直排（豎排）考卷與文檔幾何重構 (Traditional Chinese Vertical Layout OCR Reconstruction)

### Fixed & Hardened
- **繁體中文直排（豎排）排版自動識別與閱讀順序重構（Traditional Vertical Layout Reconstruction）**：
  - 徹底解決台灣國小考卷、古籍與公文等直排排版文件（文字由上至下、欄位由右至左）被誤當作橫排處理，導致水平跨欄橫向切片串接、語句顛倒錯亂的根本問題。
  - 在 `deploy/ocr/ocr_markdown.py` 中引入垂直文本特徵偵測（`v_boxes > h_boxes and v_boxes >= 5`），自動切換至直排幾何重構管線：
    1. **由右至左欄位流向（Right-to-Left Column Ordering）**：以 X 軸降冪排列欄位，每欄內部依 Y 軸升冪（由上至下）串接字符。
    2. **多層橫向分欄切片（Multi-Tier Lane Segmentation）**：透過 Y 軸佔用長方圖空隙分析，自動偵測試卷上下分層分隔線（如考卷上半部與下半部），依序分層重構。
    3. **側邊滿版標題抽取（Margin Header Extraction）**：自動將貫穿整頁的考卷抬頭（如校名、考試名稱）提升至文件首行作為主標題。
    4. **語句跨行自動折行黏合（Intelligent Line Unwrapping）**：以題目序號、標點與項目起始標記作為邊界，自動將跨欄折行的長句子無縫拼接，消除破碎換行。
    5. **杜絕誤判假表格**：直排模式下抑制橫向 GFM 表格生成，防止試卷欄位被粗暴轉譯成破裂的 Markdown 數據表格。
- **單元測試擴充**：在 `deploy/ocr/test_ocr_markdown.py` 新增直排由右至左閱讀順序、換行黏合與無假表格驗證。
- **`package.json`**：版本號更新至 `2026.09.28.5`。

## [2026.09.28.4] - 2026-09-28 - PDF 分頁子框架 OCR 深度映射與頁碼錨點支援 (PDF Page Sub-Frames OCR Mapping & Hash Fragment Support)

### Fixed & Hardened
- **PDF 分頁子框架 OCR 深度映射（Propagate OCR to PDF Child Frames）**：
  - 根據 Codex 審查反饋，解決純圖掃描 PDF 在直接 OCR 模式下未將各頁文字回填至分頁子框架（`snapshot.childFrames`）的問題。
  - 在 `src/services/binary-extractor.ts` 中新增 `parseOcrPages()` 解析器，將微服務原生直接 OCR 的多頁 Markdown（含 `<!-- Page N -->` 標籤與分界）精準映射至對應的子頁面框架中。
  - 同時在 AnyDoc 與傳統 PDF 解析器中全面支援在分頁框架為空時自動合成 `childFrames`，確保使用者透過 URL 錨點（如 `#page`、`#2`）請求個別分頁時，能直接取得該分頁的完整 OCR 辨識文字與表格 Markdown，杜絕分頁回傳空白。
- **`package.json`**：版本號更新至 `2026.09.28.4`。

## [2026.09.28.3] - 2026-09-28 - 修正 AnyDoc 掃描版 PDF 空白快取與深度 OCR 管線直通 (Fix AnyDoc Scanned PDF Empty Cache & Seamless OCR Pipeline)

### Fixed & Hardened
- **快取穿透防禦與實質內容檢驗（Cache Invalidation on Empty Content & Forced OCR）**：
  - 修正 `src/api/crawler.ts` 中 `cachedScrap()` 在要求 OCR 時未校驗快照是否包含實質內容或是否曾經執行過 OCR 的缺陷。當請求指定 `ocr=true`、`withOcr=true` 或前次快照內容為空/過度稀疏（< 50 字元）時，主動繞過本機記憶體快取與資料庫快取，避免先前未開 OCR 或失敗留下的空白快取被直接命中回傳。
- **AnyDoc 掃描版 PDF 異常防禦與容錯分流（AnyDoc Scanned PDF OCR Fallback）**：
  - 修正 `src/services/binary-extractor.ts` 中 `@firecrawl/anydoc` 在處理純圖片掃描型 PDF 時拋出 `PDF has no extractable text: OCR is required` 導致流程直接進入 `catch` 跳過 OCR 的致命問題。
  - 將 OCR 辨識邏輯整合至容錯處理中，優先調用 PaddleOCR 高效原生的直接 PDF 辨識（直傳微服務 PyMuPDF 解析），失敗時無縫降級至本地多頁渲染（擴大至前 20 頁）逐頁辨識，確保純圖掃描 PDF 100% 擷取完整文字與表格。
- **爬蟲配置參數完整對齊（Crawler Options Mapping for OCR）**：
  - 在 `src/api/crawler.ts` 的 `this.configure()` 補齊 `opts.withOcr` 與 `opts.ocr` 向 `threadLocal` 與 `crawlOpts` 的參數傳遞，確保上游 HTTP 請求之 OCR 旗標能穩定穿透至底層二進位解析器。
- **前端文檔與 OCR 上傳強制刷新（Front-end Cache-Busting Headers）**：
  - 在 `public/app.html` 的文檔上傳與 OCR 上傳請求中加入 `X-No-Cache: true` 請求標頭與 `noCache=true` 查詢參數，防止瀏覽器與代理伺服器快取影響上傳辨識結果。
- **`package.json`**：版本號更新至 `2026.09.28.3`。

## [2026.09.28.2] - 2026-09-28 - PaddleOCR Predictor 並發互斥鎖與 PDF 來源頁碼精準映射 (PaddleOCR Thread-Safe Mutex & PDF Source Page Numbering)

### Fixed & Hardened
- **PaddleOCR Predictor 並發互斥鎖（Thread-Safe Engine Mutex）**：
  - 在 `deploy/ocr/main.py` 引入語言層級互斥鎖 `engine_lock`，序列化調用底層 PaddlePaddle C++ Predictor，徹底杜絕多執行緒環境下並行請求對相同引擎實例的推論競爭。
- **本機 PDF 分頁降級來源真實頁碼精準映射（Accurate PDF Source Page Numbering & Line Tagging）**：
  - 在 `src/api/crawler.ts` 的本機 PDF 分頁渲染降級流程中，改用物件結構精準保留來源真實頁碼，解決個別頁面推論失敗被略過時導致後續頁面標籤錯置（Off-by-one）的問題。
  - 在結構化 JSON 回應的 `lines` 陣列中，為每行識別文字附加來源頁碼屬性（`line.page`），方便下游解析器精準定位。
- **`package.json`**：版本號更新至 `2026.09.28.2`。

## [2026.09.28.1] - 2026-09-28 - OCR 支援 PDF 解析與 AnyDoc OCR 選項整合 (OCR PDF Parsing Support & AnyDoc OCR Option Integration)

### Added
- **OCR 完整支援 PDF 文件解析（Native PDF Document OCR & Multi-page Aggregation）**：
  - `/api/ocr` API 端點與前端 Tab 4（「圖片與 PDF 文件辨識」）現在原生支援上傳 `.pdf` 文件（MIME `application/pdf`）。
  - 後端 PaddleOCR 微服務整合 `pymupdf` 高效能 PDF 渲染引擎，支援高解析度（150~200 DPI）逐頁轉譯、文字與二維表格辨識，並將多頁內容串接為結構化 Markdown（`<!-- Page N -->`、`\n\n---\n\n` 與表格清單）。
  - `888-url2md` 增加 PDF 自動檢測與雙層容錯（優先由微服務高效渲染，若異常自動轉由本地 `PDFExtractor` 逐頁分流推論）。
- **AnyDoc 前端新增 OCR 辨識選項（AnyDoc Scanned PDF OCR Option & Toggle）**：
  - 前端 Tab 3「文檔解析 (AnyDoc)」表單新增「`[x] 啟用 OCR 圖片/掃描文檔文字辨識 (強制調用 PaddleOCR 繁中 & 表格模型)`」選項。
  - 勾選時自動傳送 `X-With-Ocr: true` 請求標頭與 `?ocr=true` 參數，讓掃描型 PDF 或包含圖表的文檔能由使用者強制啟動 PaddleOCR 繁中與表格模型進行深層辨識。

### Fixed & Performance
- **解除 FastAPI Event Loop 阻塞（Non-blocking Threadpool Offloading）**：
  - 將 PaddleOCR 微服務（`deploy/ocr/main.py`）之 CPU 密集型推論操作透過 Starlette `run_in_threadpool` 移至獨立背景工作執行緒，徹底防止同步 CPU 計算阻斷 asyncio 事件迴圈。
  - `/health` 健康檢查探針在滿載推論時依然能保持 < 2ms 瞬時回應，不再因推論耗時觸發 888-url2md 客戶端探測超時或熔斷。
- **容器記憶體擴展與 OpenMP 資源配置最佳化**：
  - `paddleocr-server` 容器記憶體限制由 4GB 調升至 8GB，消除處理高解析度大圖時因 Linux cgroup 記憶體上限觸發頻繁 swap 抖動與 I/O 阻塞問題。
  - 調整 `OMP_NUM_THREADS=1`，防止 OpenBlas 多執行緒資源競爭與日誌警告。
- **`package.json`**：版本號更新至 `2026.09.28.1`。

## [2026.09.14.16] - 2026-09-14 - 建立 OCR 自動重試、自我修復與 30 秒彈性逾時機制 (OCR Automatic Retry, Self-Healing Resilience & 30s Timeout)

### Fixed & Hardened
- **引進節點內自動重試機制（Auto-Retry with Jittered Backoff）**：
  - 針對瞬態網路抖動、連線重置（ECONNRESET/fetch failed）、逾時（TimeoutError）或上游 502/503/504 暫時性錯誤，自動在同一節點執行最多 2 次平滑重試（包含 400~600ms 指數隨機退避），不再因單次瞬態延遲直接失敗。
- **漸進式熔斷冷卻（Progressive Circuit Breaker）**：
  - 首次異常時僅設定 5 秒短暫觀察冷卻（5000ms），連續 2 次以上失敗才升級至 30 秒冷卻；推論成功立即重置失敗次數與冷卻狀態，徹底消除單一偶發毛刺引發長時間服務中斷的問題。
- **提升推論逾時上限至 30 秒 (`timeoutMs: 30000`)**：
  - 先前預設的 10 秒（`10000ms`）超時在伺服器高負載（如並行執行爬蟲渲染）時，會導致大型高解析度圖片因超過 10 秒而被客戶端強行中止並拋出 `AssertionFailureError`。
  - 將預設超時調整為 30 秒，並支援以環境變數 `OCR_TIMEOUT_MS` 覆寫。
- **提升健康檢查超時至 6 秒 (`healthTimeoutMs: 6000`)**：
  - 避免在短暫 CPU 峰值期間健康探測過早超時判定節點離線。
- **`package.json`**：版本號遞增至 `2026.09.14.16`。

## [2026.09.14.15] - 2026-09-14 - 修正 Gateway 表格專用模式全文回退 (Prevent Gateway Fallback to Full OCR in Strict Table Mode)

### Fixed
- 修正 TypeScript gateway 在 `mode=table` 且 `tableMarkdown` 為空時，錯誤退回 `result.markdown` 的問題。
- `/api/ocr` 與 `/v1/ocr` 的純文字表格專用回應現在會在無表格時回傳空字串，完整 OCR 只保留在標準模式。
- 新增 gateway 層回歸測試，防止 Python OCR 層修正後又被上層 fallback 覆蓋。
- `package.json` version updated to `2026.09.14.15`.

## [2026.09.14.14] - 2026-09-14 - OCR 純表格模式嚴格回傳與重構器回歸測試 (Strict OCR Table-Only Output and Reconstruction Regression Tests)

### Fixed
- `mode=table` / `table_only=true` 在未偵測到表格時不再退回包含圖片網址與 Footer 的全文 OCR，改回傳空字串與空的 `tables` 陣列。
- 將 OCR Markdown 重構器抽出為可獨立測試的模組，確保 `tableMarkdown` 不包含表格外的 OCR 文字。
- OCR Docker image build now runs the Markdown reconstruction regression tests before publishing.

### Contract Clarification
- Standard JSON responses keep `data.markdown` as full OCR content.
- Consumers that need an isolated table must use `data.tableMarkdown` or `data.tables[0]`; `tableMarkdown` is `null` when no table is detected.
- `package.json` version updated to `2026.09.14.14`.

## [2026.09.14.13] - 2026-09-14 - OCR 回應結構新增 tableMarkdown 欄位直通純淨 Markdown 表格 (OCR JSON Response tableMarkdown Field for Seamless Editor Direct Consumption)

### 🚀 Features & Frontend Integration Enhancements
- **新增 `data.tableMarkdown` 欄位**：
  - 在 `POST /api/ocr` 與 `POST /v1/ocr` 的 JSON 回應頂層新增 `data.tableMarkdown: string | null` 欄位。
  - 當圖片中含有表格時，`tableMarkdown` 直接提供最純淨的 GFM Markdown 表格字串（例如 `| 國衛院 |  | 國健署 |\n...`），完全不含前後文的標題、圖片連結或狀態列雜訊。
  - 前端筆記編輯器（如 `cf-notepad`、BlockNote、Milkdown、TipTap）可直接以 `res.data.tableMarkdown` 直通取用，無須前端猜測或正則擷取：
    ```json
    {
      "markdown": "...完整全文 OCR（含外圍文字）...",
      "tableMarkdown": "| 國衛院 |  | 國健署 |\n| :--- | :--- | :--- |\n..."
    }
    ```
- **同步支援 `data.tables: string[]`**：
  - 保留 `data.tables` 陣列，若單圖中存在多個表格，可依序讀取各表格字串。
- **`package.json`**：版本號遞增至 `2026.09.14.13`。

## [2026.09.14.12] - 2026-09-14 - OCR 表格專用模式 (mode=table) 與獨立表格陣列 (data.tables) 徹底隔離截圖雜訊 (OCR Dedicated Table Mode and Clean Tables Array for Editor Integration)

### 🚀 Features & Quality Enhancements
- **新增 OCR 表格專用模式 (`mode=table` / `table_only=true`)**：
  - 支援透過 Query 參數 `?mode=table`、`?table_only=true` 或 Header `X-Ocr-Mode: table`、`X-Table-Only: true` 啟動純表格抽取。
  - 當啟用表格專用模式時，`data.markdown`（以及 `Accept: text/markdown`、`Accept: text/plain`）僅回傳 100% 純淨的 GFM Markdown 表格，自動剝離所有外圍截圖雜訊（如側邊欄圖片網址、未發布提示文字、長度計數器、底部工具按鈕等）。
- **新增結構化獨立表格陣列 (`data.tables`)**：
  - 在所有 OCR JSON 回應中永久提供 `data.tables: string[]`。
  - 即使在預設全頁模式下，前端富文本編輯器（如 `cf-notepad` / BlockNote）亦可直接讀取 `res.data.tables[0]`，免除前端任何二次正則過濾或雜訊修剪。
- **`package.json`**：版本號遞增至 `2026.09.14.12`。

## [2026.09.14.11] - 2026-09-14 - OCR 表格連通空間聚類品質重構、CORS 安全憑證隔離與內部節點防洩漏 (OCR Table Spatial Clustering Quality Upgrade, Secure CORS Credentials Isolation & Node URL Masking)

### 🚀 Features & Quality Enhancements
- **PaddleOCR 表格二維幾何連通分量（Connected Components）聚類算法升級**：
  - 在 `deploy/ocr/main.py` 引進圖論空間連通分量分析（距離門檻水平 160px、垂直 80px），徹底將表格區域與外圍編輯器外框、側邊欄預覽、頁面標題（如 `許厝學童尿液研究比较`）及底部狀態列（如 `尚未發布`、`總長度`）物理隔離。
  - 欄位邊界精準投影：僅針對多欄表格區塊進行橫向 Gutters 計算，消除了外圍長文字或底部按鈕對投影通道的污染，精準切分 3 欄式比較表。
  - 儲存格文字純淨化：移除儲存格內多行文字生硬拼接的 `" / "` 分隔符，改以乾淨空格銜接，避免欄位錯位與文字污染。

### 🔒 Security & Privacy Hardening
- **CORS 憑證安全隔離 (Credentials Isolation)**：
  - 改寫 `RPCRegistry.__CORSAllowAllMiddleware`，對任意第三方來源（如 `https://evil.example`）不再反射回傳 `Access-Control-Allow-Credentials: true`。
  - 僅對可信的第一方網域（`david888.com`、`aiurl.tw`、`create360.ai`、`glsoft.ai` 及 `localhost` / `127.0.0.1`）授予憑證存取權限。
- **後端節點資訊與錯誤防洩漏 (Node URL & Error Masking)**：
  - 在 `src/services/ocr-client.ts` 與 `src/api/crawler.ts` 移除公開 API 回應中的 `nodeUrl` 內部微服務位址。
  - 遮蔽內部上游連線失敗訊息與 Python 堆疊資訊，客戶端僅回傳通用的安全錯誤提示，內部異常僅記錄於 Winston 伺服器日誌中。
- **`package.json`**：版本號遞增至 `2026.09.14.11`。

## [2026.09.14.10] - 2026-09-14 - 修復 Nginx 反向代理上傳限制 (HTTP 413) 擴充至 50MB 並同步全量文件規格 (Fix Nginx 413 Upload Limit to 50MB and Sync Documentation Across All Endpoints)

### 🐛 Bug Fixes & Infrastructure
- **修復 Nginx 反向代理 413 Request Entity Too Large 限制**：
  - 診斷出線上反向代理（Nginx）預設 `client_max_body_size` 僅 1MB，導致高解析度截圖（如 1.83 MB PNG 表格圖片）在入口層被 Nginx 攔截並回傳 413 錯誤。
  - 三台生產主機（`2md.aiurl.tw`、`create360.ai`、`2md.glsoft.ai`）之 Nginx 設定全量擴充 `client_max_body_size 50M;` 並重載生效。
  - 成功以 1.7 MB (1.83 MB uncompressed) 原始 PNG 表格截圖實測三台主機，全數正確通過入口層並產出完整 GFM 表格 Markdown。

### 📚 Documentation & Developer Experience
- **全量同步 50MB 上傳大小規格與文件更新**：
  - 於 `README.md`（中英文雙區塊）、`public/SKILL.md`、`public/llms.txt`、`public/llms-full.txt` 及 `src/api/crawler.ts` 動態端點明確註明單檔上傳上限為 50MB（支援超高解析度截圖與多頁掃描 PDF）。
- **`package.json`**：版本號遞增至 `2026.09.14.10`。

## [2026.09.14.9] - 2026-09-14 - 全面同步純前端 CORS 支援、2D 表格重構與 BlockNote 編輯器整合規格至 SKILL.md 與 llms.txt (Pure Frontend CORS, 2D Table Reconstruction & BlockNote Integration Documentation Sync)

### 📚 Documentation & Developer Experience
- **純前端 SPA 與 BlockNote 編輯器整合指引**：
  - 在 `src/api/crawler.ts`、`public/SKILL.md`、`public/llms.txt` 與 `public/llms-full.txt` 完整增補純前端（Pure Frontend SPA，如 React, Vue, Vite, Next.js client components）直接透過瀏覽器 `fetch` 調用 `POST /api/ocr` 之說明。
  - 明確記載 CORS 支援狀態（全域已啟用 `Access-Control-Allow-Origin: *`、`Access-Control-Allow-Credentials: true` 及 OPTIONS Preflight 回應），前端無需自建後端代理轉發。
  - 增補 BlockNote 富文本編輯器即插即用 TypeScript 範例：利用 `editor.tryParseMarkdownToBlocks(data.markdown)` 將後端 2D 空間邊界聚類重構後的 GFM 表格無縫插入編輯器。
- **2D 幾何邊界表格重構說明與 AnyDoc `X-With-Ocr` 標頭同步**：
  - 在 `SKILL.md` 與 `llms.txt` 標頭清單正式納入 `X-With-Ocr: true` 參數，說明 AnyDoc 對純掃描 PDF（< 50 字元）自動調用 OCR 降級的機制。
- **`package.json`**：版本號遞增至 `2026.09.14.9`。

## [2026.09.14.8] - 2026-09-14 - PaddleOCR 微服務新主機部署指南與架構文件完善 (PaddleOCR New Host Deployment Guide & Architecture Documentation)

### 📚 Documentation & Developer Experience
- **完善 `deploy/ocr/README.md`**：
  - 詳細記錄二維幾何邊界聚類（`reconstruct_markdown`）、PP-OCRv4 旗艦推論模型（`ch`）與 CPU AVX 相容性補丁之程式碼存放位置與角色分工。
  - 提供全新主機（如 Host 4 或 Staging 環境）的兩種標準化部署路徑：
    1. **極速部署（GHCR 預建映像檔）**：只需下載 `docker-compose.yml` 即可直接啟動 `ghcr.io/tbdavid2019/888-ocr:latest`。
    2. **原始碼本地構建**：`git clone` 後執行 `docker compose up -d --build`。
  - 記錄如何在 `888-url2md` 的 `OCR_SERVICE_URLS` 登記新節點，以實現自動探測與跨主機故障轉移（Failover）。
- **`package.json`**：版本號遞增至 `2026.09.14.8`。

## [2026.09.14.7] - 2026-09-14 - OCR 二維空間表格重構與 AnyDoc 掃描文件 Opt-in 協同整合 (2D Spatial Table Reconstruction & AnyDoc OCR Opt-in Integration)

### 🚀 Features & Enhancements
- **PaddleOCR 微服務智慧二維表格重構 (`reconstruct_markdown`)**：
  - 在 `deploy/ocr/main.py` 實作幾何空間邊界聚類（Bounding-Box Clustering）與一維 X 軸投影通道（Gutters）偵測算法。
  - 自動判斷多欄多列的表格區塊，將原本逐行平鋪的離散文字轉換為結構化的 GitHub Flavored Markdown (GFM) 表格（`| ... | ... |\n| :--- | :--- |`）。
  - 對斜線表頭與多行儲存格（如 `貿易對象 / 年分`）自動進行單一儲存格融合與管道符號（`\|`）安全轉義。
  - 對頁面中的標題、段落與附註保持乾淨的 Markdown 段落格式，不產生誤判。
- **AnyDoc + OCR 協同整合與 Opt-in 彈性機制**：
  - **顯式 Opt-in 參數**：在 `CrawlerOptions` 與 OpenAPI 文件中註冊 `X-With-Ocr: true`、`X-Ocr: true` 與 query 參數 `withOcr=true` / `ocr=true`。
  - **無文字圖層掃描 PDF 自動平滑降級**：當 AnyDoc 解析純圖片掃描 PDF 產出空字串或少於 50 字元時，若 OCR 叢集可用，系統自動調用 `pdfExtractor.extractRendered` 逐頁渲染並調用 `ocrClientService` 辨識，自動補齊多頁 Markdown 與表格，並於 `traits` 標註 `ocr`。
  - **零額外負載保證**：一般包含文字圖層的 PDF 預設仍走 AnyDoc 毫秒級極速 Rust 解析，完全不增加 OCR 算力負擔。

### 📚 Documentation & Compatibility
- **`README.md`**：同步更新 Traditional Chinese 與 English 區塊之 Feature 10 與 AnyDoc 整合說明。
- **`package.json`**：版本號遞增至 `2026.09.14.7`。

## [2026.09.14.6] - 2026-09-14 - 全量同步 AI Agent / LLM 規格文件包含 PaddleOCR 端點 (Comprehensive OCR Documentation Sync across llms.txt, SKILL.md & README)

### 📚 Documentation & Developer Experience
- **全量補齊 LLM 與 AI Agent 推理導覽文件中的 OCR 規格**：
  - **`src/api/crawler.ts` (`generateSkillMd`, `generateLlmstxt`, `getIndex`)**：加入 Image OCR 模式說明、`POST /api/ocr` 與 `POST /v1/ocr` 端點規範、multipart/form-data 與 Base64 JSON 傳參方式、支援圖片格式（PNG/JPG/WEBP/BMP/GIF）、動態探測端點（`/api/capabilities` 與 `/api/ocr/status`），並動態感知請求主機域名。
  - **`public/SKILL.md`**：補齊完整的 Agent Installation 流程指引與 `POST /api/ocr` 端點範例。
  - **`public/llms.txt`**：在 Capabilities、Endpoints & Documentation 與 Quick Usage Examples 中完整加入 PaddleOCR PP-OCRv4 圖片辨識說明與 curl 指令範例。
  - **`public/llms-full.txt`**：新增 `### 2.5 Image OCR & Text Extraction (PaddleOCR PP-OCRv4 Engine)` 詳細規格章節。
  - **`README.md`**：在中英文雙語總覽及 LLM 開發者工具標準清單中全數同步加入 PaddleOCR PP-OCRv4 與動態能力探測端點。
- **三台節點實機即時生效**：已透過編譯與熱替換同步更新 Host 1 (`2md.aiurl.tw`)、Host 2 (`create360.ai`)、Host 3 (`2md.glsoft.ai`)，端點實測均已成功回傳最新 OCR 規格。

## [2026.09.14.5] - 2026-09-14 - 前端介面現代化向量圖示重構 (Modernize Web UI with Cohesive Lucide Vector Icons)

### 🎨 UI & Design Enhancements
- **替換傳統 Emoji 圖示為現代化 Lucide 向量 SVG**：
  - **功能頁籤（Tabs Nav）**：全數更換為俐落一致的向量圖示（`Live SERP` 搜尋、`URL` 全球網址、`AnyDoc` 文件結構、`OCR` 觀景窗文字掃描）。
  - **拖曳上傳區（Dropzones）**：文檔解析與圖片 OCR 區塊統一升級為高解析向量圖示，加入懸浮（Hover/Dragover）流暢縮放微互動效果。
  - **動作按鈕（Actions）**：送出按鈕、複製 Markdown（`Copy`）及下載檔案（`Download`）更換為現代化向量圖示，提升介面精緻度與專業視覺體驗。
- **三台生產環境節點即時熱更新**：已透過 `docker cp` 即時同步更新至 Host 1 (`2md.aiurl.tw`)、Host 2 (`create360.ai`)、Host 3 (`2md.glsoft.ai`)。

## [2026.09.14.4] - 2026-09-14 - PaddleOCR 升級 PP-OCRv4 旗艦中英文雙向模型與 CPU AVX 相容性修補 (PaddleOCR PP-OCRv4 Chinese/English Upgrade & CPU AVX Compatibility Patch)

### 🚀 Enhancements & Operations
- **模型升級至 PP-OCRv4 (`ch`)**：將預設推論模型由字典狹窄的舊版 `chinese_cht` 升級為官方旗艦 `ch`（PP-OCRv4 繁簡中文、英文、數字、符號全字典模型）。解決英文單字與混排文字被誤判為形近繁體字（如 `Word` 誤判為 `Wo士d`、`Markdown` 誤判為 `Harkdown`、`URLBatch` 誤判等問題），中英文及網址識別率由約 60% 大幅提升至 95%~100%。
- **非 AVX-512 CPU 崩潰問題修復（`SIGILL Illegal instruction`）**：在 `deploy/ocr/main.py` 注入 `paddle.inference.Config` 猴子補丁，在建立推理引擎前自動剔除觸發未定義指令集的 `self_attention_fuse_pass`，使 PP-OCRv4 能在 Intel KVM 虛擬化實體機及各類雲端 VM 上以 Intel MKL 滿速穩定運行。
- **多語系引擎動態緩存**：實作 `get_engine(lang)` 緩存機制，預設加載 `ch`（PP-OCRv4），並支援隨選快取 `chinese_cht` 等其他語系。
- **Docker 配置與即時熱部署**：更新 `deploy/ocr/Dockerfile`、`docker-compose.yml`（掛載 `main.py` 與 `OCR_LANG=ch`），並已於 `10.9.0.9` 實機重啟驗證通過。

## [2026.09.14.3] - 2026-09-14 - 修復動態能力探測 API 回應解包與前端 OCR 頁籤即時顯示 (Fix Dynamic Capability Envelope Unpacking & Immediate OCR Tab Activation)

### 🐛 Bug Fixes
- **動態能力探測回應解包修正**：修正 `public/app.html` 前端在解析 `/api/capabilities` 時未解封 FoalTS 標準包裹物件（`{ code: 200, status: 20000, data: { ... } }`）的問題。相容 `payload = res?.data || res`，使 `ocr.available` 能即時正確命中布林狀態。
- **三台節點即時熱更新**：已直接熱部署修正後的 `app.html` 至 Host 1 (`2md.aiurl.tw`)、Host 2 (`create360.ai`)、Host 3 (`2md.glsoft.ai`)。使用者重新整理頁面後，第四個頁籤 `[ 🖼️ 圖片辨識 (OCR) ]` 即可正常點亮顯示。

## [2026.09.14.2] - 2026-09-14 - PaddleOCR 官方映像檔對標、CI/CD 自動打包與端口衝突收斂 (PaddleOCR Official Image Alignment, CI/CD Packaging & Port Convergence)

### 🚀 Enhancements & Operations
- **官方映像檔對標與推論穩定化**：將 `deploy/ocr/Dockerfile` 升級對標官方 `paddlepaddle/paddle:2.6.2` 基礎映像檔，內建最佳化 C++ runtime 與 Intel MKL 支援，徹底消除 Debian 13 (Trixie) 函式庫衝突與 `inflateReset2` 記憶體區段錯誤（Segmentation fault）。
- **依賴套件精簡與零回溯解析**：移除與單純推論無關之冗餘依賴（如訓練用 `albumentations`、PyTorch 綁定之 `albucore` 等），以 `--no-deps` 載入 `paddleocr==2.8.1`，實現秒級套件下載與確定性構建。
- **端口衝突收斂與 Watchtower 自動化標籤**：將 `deploy/ocr/docker-compose.yml` 容器對外端口調整為 `8089:8088`，避免與 Host 1 (`10.9.0.9`) 現有 `open-webui` (8088) 發生端口衝突；加入 `com.centurylinklabs.watchtower.enable=true` 標籤，納入既有 Watchtower 零停機滾動更新體系。
- **持續對標官方更新工作流**：
  - 新增 GitHub Actions 工作流 `.github/workflows/ocr-image.yml`，排程每週日 03:00 UTC（或變更時）自動建置並發布至 `ghcr.io/tbdavid2019/888-ocr:latest`。
  - 新增本機自動維護腳本 `deploy/ocr/update.sh`，支援一鍵拉取更新、重建與自我健康檢查。
- **實機 Live 驗證成功**：`10.9.0.9` 成功啟動 `paddleocr-server` 容器，`/health` 端點回傳 200，單張繁體中文圖片推論耗時 107ms，順利完成端到端驗證。

## [2026.09.14.1] - 2026-09-14 - PaddleOCR 繁體中文圖片辨識與高可用容錯叢集 (PaddleOCR Traditional Chinese Image-to-Markdown & Resilient Cluster)

### 🚀 Enhancements
- **OcrClientService 高可用叢集支援**：新增 `OcrClientService`，支援多節點容錯備援池（`OCR_SERVICE_URLS`，如 `https://ocr.aiurl.tw,https://ocr2.aiurl.tw`）。當主節點發生連線中斷或 5xx 錯誤時，系統自動無縫重試下一個備援節點。
- **防驚群效應設計（Anti-Thundering Herd）**：
  - **Single-Flight 請求合併**：多個並發探測或請求共用同一個 Promise 鎖，避免同時擊穿後端 OCR 節點。
  - **隨機抖動背景輪詢（Jittered Probing）**：以配置的間隔（預設 30s ± 3s Jitter）背景探測 `/health` 端點，完全錯開多台主機的輪詢週期。
  - **熔斷冷卻期（Circuit Breaker Cooldown）**：失敗節點自動進入 30 秒冷卻期，防止備援節點遭遇突發流量壓垮。
- **圖片抽取優先整合**：於 `BinaryExtractorService` 整合 `OcrClientService`。當 OCR 節點在線時，圖片文件優先使用 PaddleOCR 進行文字與表格結構抽取；離線或無文字時自動優雅降級至 VLM。
- **專屬 API 端點**：
  - `GET /api/capabilities` 與 `GET /api/ocr/status`：查詢即時服務能力與節點池健康延遲。
  - `POST /api/ocr` 與 `POST /v1/ocr`：支援圖片檔案（`multipart/form-data`）或 Base64 提交，直接回傳乾淨 Markdown 或結構化 JSON。
- **前端動態第四功能頁籤（UI Tab 4）**：
  - 首頁新增 `[ 🖼️ 圖片辨識 (OCR) ]` 功能，支援檔案拖曳、點擊選擇、以及全域截圖貼上（Ctrl+V / Cmd+V）。
  - 動態特性探測：若檢測到 OCR 節點在線則自動顯示該頁籤；所有節點離線時乾淨隱藏，不干擾使用者。
  - 完整繁體中文（Traditional Chinese）與英文雙語 i18n 介面。
- **獨立 PaddleOCR 微服務範本（`deploy/ocr/`）**：
  - 提供專為 `10.9.0.9`（Intel i9-10900）設計的 FastAPI + PaddleOCR（`chinese_cht` 繁體中文與方向角校正）容器化部署檔案（`Dockerfile`, `docker-compose.yml`, `main.py`, `README.md`）。

## [2026.09.12.1] - 2026-09-12 - Docker CI/CD Smoke Deployment Note (Docker CI/CD Smoke Deployment Note)

### 📝 Documentation
- Added the expected GHCR digest and three-host Watchtower convergence checks for CI/CD smoke deployments.

## [2026.09.11.3] - 2026-09-11 - LLM 非同步任務契約與路由修正 (Clarify LLM Async Job Contract & Routes)

### 🐛 Fixes & Documentation
- Fixed job route matching for `GET /jobs/{id}`, `POST /jobs/{id}/cancel`, and `POST /jobs/{id}/resume`.
- Documented the response envelope paths (`data.id`, `data.accessToken`, `data.status`, and `data.result`) and the required polling step after cancellation.
- Synchronized the LLM skill and discovery documents with exact wait, polling, retry, and HTTP method rules.

## [2026.09.11.2] - 2026-09-11 - Watchtower 自動更新可靠性修正 (Harden Watchtower Auto-Update Reliability)

### 🛠️ Deployment & Operations
- Switched the production Watchtower target to explicit `url2md` labels and scope instead of a container-name-only command.
- Reduced the production polling interval from 300 seconds to 60 seconds.
- Enabled warnings when registry HEAD checks fail, making GHCR update detection failures observable.
- Added a daily scoped Docker image cleanup schedule for unused 888-url2md images older than 7 days.
- Applied the configuration to the `2md.aiurl.tw` production host and verified the Watchtower container health.

## [2026.09.11.1] - 2026-09-11 - Scrapling 自適應抽取與可恢復深度爬取 (Scrapling-Inspired Adaptive Extraction & Resumable Deep Crawling)

### 🚀 Enhancements
- Added opt-in adaptive CSS structured extraction with bounded, origin-scoped selector profiles and ambiguity rejection.
- Added bounded global/per-domain deep-crawl concurrency and optional per-domain AutoThrottle using response latency and blocked responses.
- Added JSON checkpoint persistence for asynchronous deep crawls; cancelled jobs can resume through `POST /jobs/{jobId}/resume` with the existing job token.
- Added `X-Adaptive`, `X-Adaptive-Id`, and `X-Adaptive-Threshold` controls and documented the new deep-crawl options in Traditional Chinese and English.

### 🛡️ Security
- Validated and size-limited adaptive profiles and crawl checkpoints before loading them.
- Kept adaptive matching disabled by default and rejected ambiguous element candidates instead of silently selecting one.

## [2026.09.08.5] - 2026-09-08 - ARM64 純 JavaScript 推論與成本閘門 (ARM64 Pure-JS Inference and Cost Guard)

### 🐛 Fixes & Runtime
- Replaced the ARM64-incompatible native Magika path with the pure JavaScript binding and a loopback-only local model server.
- Added conservative MIME inspection defaults and `MAGIKA_VERIFY_DECLARED_TYPE` for opt-in strict validation.

## [2026.09.08.4] - 2026-09-08 - Docker Build 階段模型載入驗證 (Validate Model Loading During Docker Build)

### 🐳 Docker & Runtime
- Moved Magika runtime environment variables before the Docker build dry-run so image construction verifies local model loading.

## [2026.09.08.3] - 2026-09-08 - Docker 內建 Magika 本地模型 (Embed Magika Model in Docker Images)

### 🐳 Docker & Runtime
- Added a pinned `standard_v3_3` Magika model download with SHA-256 verification during Docker build.
- Enabled local Magika model loading in Docker by default through `MAGIKA_ENABLED` and `MAGIKA_MODEL_DIR`.
- Added Node 24 compatibility for the current `@tensorflow/tfjs-node` runtime and npm overrides for its vulnerable archive dependencies.
- Added bilingual deployment and local-development documentation for the model assets and environment variables.

## [2026.09.08.2] - 2026-09-08 - Magika 接入檔案辨識流程 (Wire Magika into File Detection Flow)

### 🚀 Enhancements
- Run the local Magika model before text and binary content routing when enabled.
- Correct supported mislabeled document and text files while preserving the existing fallback for unknown labels.
- Load the Magika model once through the DI singleton during service initialization.

## [2026.09.08.1] - 2026-09-08 - Magika 本地模型整合基礎 (Magika Local Model Integration Foundation)

### 🚀 Enhancements
- Added the pinned `magika` JavaScript dependency and content-type routing helpers for supported document and text labels.
- Preserved the existing extractor path for unknown or unsupported Magika labels.

## [2026.09.04.1] - 2026-09-04 - 爬蟲等待時間指引與驚群效應防護規範 (Crawler Timeout Sizing & Thundering Herd Prevention Guidelines)

### 📚 Documentation & Architecture Best Practices
- **爬蟲等待時間與防驚群效應指引 (Timeout Sizing & Thundering Herd Warning)**:
  - Added explicit warnings and architectural guidelines across [`public/llms.txt`](file:///Users/david/Documents/git/tbdavid2019/888-url2md/public/llms.txt), [`public/llms-full.txt`](file:///Users/david/Documents/git/tbdavid2019/888-url2md/public/llms-full.txt), [`src/api/crawler.ts`](file:///Users/david/Documents/git/tbdavid2019/888-url2md/src/api/crawler.ts) (`generateLlmstxt`, `generateSkillMd`), and [`README.md`](file:///Users/david/Documents/git/tbdavid2019/888-url2md/README.md) (both Traditional Chinese and English sections).
  - Addressed multi-crawler fallback cascades (e.g. `888-url2md` ➔ `Jina Reader` ➔ `Crawl4AI` or vice versa): explicitly warned against setting client timeouts too aggressively short (e.g. 3–5 seconds), which causes premature aborts on dynamic SPAs and triggers a cascading failover storm (Thundering Herd Problem / 驚群效應) collapsing the final fallback scraper.
  - Specified recommended timeout budgets: standard web pages (15s–30s), dynamic SPAs/heavy JavaScript (30s–45s), and deep crawls/large documents (45s–60s+ or `asyncJob: true`).
  - Documented resilience strategies: exponential backoff with randomized jitter (200ms–800ms) between failover tiers and domain-level circuit breakers.
- **HTTP 標頭控制規格更新 (HTTP Headers Specification)**:
  - Documented `X-Timeout` (max 180s) and advanced extraction headers (`X-Content-Filter`, `X-Content-Query`, `X-Session-Id`, `X-Detach-Invisibles`) in `README.md` and LLM discovery documents.

---

## [2026.09.02.10] - 2026-09-02 - 全面安全審計漏洞修復與防護加固 (Comprehensive Security Audit Remediation & Hardening)

### 🛡️ Security Hardening & Remediation
- **SSRF 跨環境多層防禦 (Multi-layer SSRF Defense)**:
  - Fixed private IP blocking in [`src/services/misc.ts`](file:///Users/david/git/tbdavid2019/888-url2md/src/services/misc.ts) (`isPrivateIpForbidden()`) to protect Docker, VPS, and cloud deployments beyond GCP.
  - Corrected operator precedence bug in `assertNormalizedUrl` IPv6 hostname validation.
  - Added redirect hop target SSRF validation in [`src/services/curl.ts`](file:///Users/david/git/tbdavid2019/888-url2md/src/services/curl.ts) (`urlToFile`) ensuring HTTP 301/302 redirects cannot pivot into AWS metadata (`169.254.169.254`) or private subnets.
  - Enforced SSRF URL normalization checks before fetching remote injection scripts (`injectFrameScript` & `injectPageScript`) in [`src/api/crawler.ts`](file:///Users/david/git/tbdavid2019/888-url2md/src/api/crawler.ts).
  - Enhanced Puppeteer request interception in [`src/services/puppeteer.ts`](file:///Users/david/git/tbdavid2019/888-url2md/src/services/puppeteer.ts) to drop sub-resource requests to non-public CIDR ranges.
- **DOM XSS 防禦 (DOM XSS Elimination)**:
  - Replaced unsafe `innerHTML` interpolation in [`public/app.html`](file:///Users/david/git/tbdavid2019/888-url2md/public/app.html) `setStatus()` with safe `document.createElement()` and `textContent` assignment to prevent script execution via crafted file names.
- **機敏端點訪問控制 (Sensitive Endpoint Protection)**:
  - Enforced strict 403 Forbidden checks on sensitive monitoring endpoints (`/api/stats/logs`, `/api/abuse/logs`, `/api/stats/export`, `/api/stats/backup`) in [`src/services/abuse-monitor.ts`](file:///Users/david/git/tbdavid2019/888-url2md/src/services/abuse-monitor.ts) when running in production without `ADMIN_API_KEY`.
- **HTTP 安全標頭防護 (HTTP Security Headers Middleware)**:
  - Injected `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`, and `Strict-Transport-Security` headers into the Koa response pipeline in [`src/stand-alone/crawl.ts`](file:///Users/david/git/tbdavid2019/888-url2md/src/stand-alone/crawl.ts).
- **Prompt 注入隔離 (LLM Prompt Injection Isolation)**:
  - Wrapped untrusted HTML payloads inside explicit `<untrusted_web_content>` boundary delimiters with defensive system instructions in [`src/services/lm.ts`](file:///Users/david/git/tbdavid2019/888-url2md/src/services/lm.ts).
- **供應鏈相依性修復 (Supply Chain CVE Remediation)**:
  - Ran `npm audit fix` updating vulnerable dependencies (`tar`, `undici`, `ws`, `ip-address`, `form-data`, `js-yaml`).
- **單元測試套件 (Automated Test Suite)**:
  - Added [`tests/unit/security-remediations.test.ts`](file:///Users/david/git/tbdavid2019/888-url2md/tests/unit/security-remediations.test.ts) verifying all 460 unit tests pass with 0 failures.

---

## [2026.09.02.9] - 2026-09-02 - 本地運維日誌規範與 Git 排除規則 (Local Operations Log Standard & Git Ignore Rules)

### 📝 Documentation & Repository Standards
- **Local Operational Standard (`local.md`)**: Added strict guidelines in [`AGENTS.md`](file:///Users/david/Documents/git/tbdavid2019/888-url2md/AGENTS.md) detailing when to record host infrastructure, AWS resources, and production evidence into local operational files.
- **Git Ignore Security**: Added `local.md` and `local*.md` patterns to [`.gitignore`](file:///Users/david/Documents/git/tbdavid2019/888-url2md/.gitignore) to guarantee private infrastructure operational details are not exposed to public Git repositories.

---

## [2026.09.02.8] - 2026-09-02 - 強化即時 S3 備份參數解析 (Robust Query Parsing for S3 Backup Trigger)

### 🐛 Bug Fixes & Improvements
- **Coercion-Resistant Query Parsing**: Supported boolean and string variations (`today=true`, `today=1`, `now=true`) when invoking `POST /api/stats/backup`.

---

## [2026.09.02.7] - 2026-09-02 - 修復 Docker 構建 Dry-Run 與初始化時序 (Fix Docker Build Dry-Run & Dependency Resolution)

### 🐛 Bug Fixes & Improvements
- **Fixed Subclass Property Initialization Timing**: Removed redundant manual `this.abuseMonitor.serviceReady()` calls inside `init()` which were invoked before subclass constructor fields were assigned during `super()` execution.
- **Docker Dry-Run Success**: Verified `NODE_ENV=dry-run node ./build/stand-alone/search.js` passes without exceptions during Docker Buildx.

---

## [2026.09.02.6] - 2026-09-02 - 支援指定日期與即時 S3 日誌備份 (On-demand Date Parameter for S3 Log Backup)

### 🚀 Enhancements
- **On-Demand S3 Backup Query Parameter**: Added `POST /api/stats/backup?today=true` or `?date=YYYY-MM-DD` allowing SREs to back up today's logs or specific dates on demand in addition to the automated daily midnight cron.

---

## [2026.09.02.5] - 2026-09-02 - 修復 AbuseMonitor 服務初始化與日誌持久化機制 (Fix AbuseMonitor Service Initialization & Lazy Table Sync)

### 🐛 Bug Fixes & Improvements
- **AbuseMonitor Lifecycle Synchronization**: Added `await this.abuseMonitor.serviceReady()` to standalone server initializers (`crawl.ts`, `search.ts`, `serp.ts`).
- **Lazy Database Initialization Safeguard**: Added `ensureDatabase()` lazy fallback in `recordLog()`, `getSummaryStats()`, `getRecentLogs()`, and `exportLogs()` to ensure the SQLite schema and WAL mode are initialized immediately even before asynchronous DI initialization finishes.
- **SQL Schema Alignment**: Aligned column definitions in `initDatabase()` and `flush()` statements across 15 fields including `target_url`, `is_batch`, and `batch_count`.

---

## [2026.09.02.4] - 2026-09-02 - DuckDB 終端日誌分析腳本 (DuckDB SRE Analysis Script)

### 🛠️ Tooling & SRE Utilities
- **Added `scripts/analyze-logs.sh` & `npm run logs:analyze`**: CLI utility that queries `./data/logs.sqlite` with DuckDB to print 24-hour summary metrics, top active requesting IPs, top target domains, and HTTP status distributions.

---

## [2026.09.02.3] - 2026-09-02 - 完整 SRE 防濫用與日誌備援說明文檔 (Comprehensive SRE Anti-Abuse & Logging Docs)

### 📖 Documentation & SRE Guidelines
- **Detailed README Updates (Bilingual)**: Fully documented all 16 SRE environment variables (`REQUEST_LOG_ENABLED`, `LOG_DB_PATH`, `LOG_RETENTION_DAYS`, `RATE_LIMIT_ENABLED`, `RATE_LIMIT_MAX_PER_MINUTE`, `RATE_LIMIT_EXEMPT_IPS`, `BLOCKED_IPS`, `BLOCKED_DOMAINS`, `ADMIN_API_KEY`, `S3_LOG_BACKUP_ENABLED`, `S3_LOG_BUCKET`, `S3_LOG_ENDPOINT`, `S3_LOG_REGION`, `S3_LOG_ACCESS_KEY_ID`, `S3_LOG_SECRET_ACCESS_KEY`, `S3_LOG_PREFIX`) in both Traditional Chinese and English sections of `README.md`.
- **API & Analytics Examples**: Added comprehensive documentation for `GET /api/stats` (with full JSON response schema), `GET /api/stats/logs` (filtering & pagination), `GET /api/stats/export`, and `POST /api/stats/backup`.
- **DuckDB SQL Query Recipes**: Included copy-pasteable DuckDB queries for hourly request traffic breakdown and malicious error IP identification directly against `./data/logs.sqlite`.

---

## [2026.09.02.2] - 2026-09-02 - 防濫用日誌統計與 SRE 彈性配置 (Abuse Monitoring, Request Logging & S3 Backup)

### 🚀 SRE Logging, Anti-Abuse & Lakehouse Analytics
- **SQLite WAL High-Performance Request Logging**: Added zero-latency in-memory buffered logger writing to SQLite in Write-Ahead-Logging (`WAL`) mode via Node.js native `node:sqlite`. Fully opt-in via `REQUEST_LOG_ENABLED=true` with configurable `LOG_RETENTION_DAYS` (default 7 days).
- **In-Memory Rate Limiting & Anti-Abuse Blocking**: Added sliding-window IP rate limiter (`RATE_LIMIT_ENABLED=true`, `RATE_LIMIT_MAX_PER_MINUTE=60`) with IP whitelist (`RATE_LIMIT_EXEMPT_IPS`), permanent blacklist (`BLOCKED_IPS`), and prohibited target domains (`BLOCKED_DOMAINS`).
- **Real-Time Statistics & Logs API**: Added `GET /api/stats` (summary metrics, error rates, top requesting IPs, top target domains, status distributions), `GET /api/stats/logs` (paginated query with error filter), and `GET /api/stats/export` (NDJSON / JSON export). Protected by optional `ADMIN_API_KEY`.
- **DuckDB Compatibility**: Enabled zero-cost serverless lakehouse analytics directly querying the local SQLite database using DuckDB (`sqlite_scan`) without ETL steps.
- **S3 / Cloudflare R2 Remote Backup**: Automated daily background sync of compressed request logs to S3 or Cloudflare R2 via `S3_LOG_BACKUP_ENABLED=true` and S3 bucket credentials.
- **Documentation & Docker Compose**: Updated `README.md` in both Traditional Chinese and English with SRE configuration guides, and mapped `./data:/app/data` volume in `docker-compose.yml`.

---

## [2026.09.02.1] - 2026-09-02 - 生產環境遷移至 GCP 主機與自動 CICD 設定 (Production Migration to GCP & Watchtower CI/CD)

### 🚀 Production Deployment & Infrastructure
- **Server Migration**: Migrated `https://create360.ai` production deployment from `m.aiurl.tw` to Google Cloud VM (`34.80.178.194` / `gitlab.aicreate360.com`).
- **Nginx Reverse Proxy & SSL**: Configured Nginx custom virtual host with HTTP/2 support, Let's Encrypt SSL certificate auto-renewed via Certbot with automated Nginx reload deploy hooks.
- **Watchtower Automated CI/CD**: Added Watchtower container monitoring `ghcr.io/tbdavid2019/888-url2md:latest` with label filtering and automated image cleanup on new pushes.
- **Metadata URL Alignment**: Updated `public/app.html` canonical links, OpenGraph, and JSON-LD application metadata to point directly to `https://create360.ai`.

---

## [2026.08.28.2] - 2026-08-28 - 動態域名偵測修正 (Dynamic Host Domain Detection for llms.txt & Skill)

### 🐛 Bug Fixes & Dynamic Domain Detection
- **Dynamic Host Header Prioritization**: Updated `CrawlerHost.getPublicDomain(ctx)` to prioritize incoming HTTP request headers (`X-Forwarded-Host`, `Host`, and `X-Forwarded-Proto`). Requests to `https://2md.aiurl.tw/llms.txt`, `https://2md.glsoft.ai/llms.txt`, or `https://create360.ai/llms.txt` dynamically render their respective hostnames in all documentation links and code snippets.
- **Docker Compose Fallback Cleanup**: Removed the hardcoded `https://create360.ai` fallback default for `PUBLIC_DOMAIN` in `docker-compose.yml`, allowing multi-host deployments to automatically adopt their reverse-proxy domains without manual configuration.
- **Static Documentation Templates**: Replaced hardcoded `https://create360.ai` URLs in static repository files (`public/SKILL.md`, `public/llms.txt`, `public/llms-full.txt`) with neutral `<HOST>` placeholders.

---

## [2026.08.28.1] - 2026-08-28 - Crawl4AI 核心整合與進階抽取 (Crawl4AI Integration & Advanced Extraction)

### 🚀 Crawl4AI Core Integration & Advanced Extraction
- **CSS / XPath Structured Data Extraction (Zero-Token JSON)**: Pass `extraction` schema (`type: "css"|"xpath"`, `baseSelector`, `fields`) in POST request bodies to extract structured JSON arrays (`data.extracted`) directly in the Linkedom DOM without invoking LLMs (sub-millisecond latency).
- **Fit Markdown & BM25 Relevance Filtering**: Pass `contentFilter: "bm25"` and `contentQuery` (or headers `X-Content-Filter: bm25` and `X-Content-Query: ...`) to filter boilerplate and retrieve query-relevant markdown sections (`data.fitMarkdown`), dramatically reducing downstream LLM prompt token costs. Complete unpruned markdown remains accessible via `data.rawMarkdown`.
- **Bounded BFS Deep Crawl**: Pass `deepCrawl: { maxDepth, maxPages, allowedDomains, includePatterns }` in POST request bodies to explore internal domain links using breadth-first traversal with conservative safety limits.
- **Asynchronous Crawl Job Queue**: Submit long-running deep crawls with `asyncJob: true`. The API immediately returns a `jobId` and single-use `accessToken`. Clients poll progress via `GET /jobs/{jobId}` with header `X-Job-Token: <accessToken>`, cancel via `POST /jobs/{jobId}/cancel`, or view queue metrics via `GET /jobs`.
- **Secure HTTPS Webhooks**: Automated asynchronous job completion notifications delivered via HTTPS POST webhooks with built-in private IP SSRF blocking.
- **Invisible Element Detachment (`detachInvisibles`)**: Pass `detachInvisibles: true` (or header `X-Detach-Invisibles: true`) to strip `display:none` and hidden CSS subtrees from both browser and DOM narrowing pipelines.
- **Session Continuity & Virtual Scroll**: Pass `sessionId` (or `X-Session-Id`) for multi-request cookie continuity, and `virtualScroll: true` for dynamic scroll-loaded pages.

### 🐛 Bug Fixes & Runtime Hardening
- **RPC Route Decorator Fix**: Moved `crawlByPostingToIndex` decorator back to `CrawlerHost.crawl()`, restoring custom header injection (`X-Token-Budget`, `X-With-Images-Summary`, `X-With-Links-Summary`, etc.).
- **Graceful libmagic Fallback**: Added safe MIME extension fallback (`mimeOfExt`) wrapped in try-catch blocks to prevent unhandled dlopen exceptions on platforms without `libmagic.dylib`.
- **DOM TreeWalker NodeFilter Hardening**: Fixed Puppeteer's invisible DOM detachment TreeWalker filter to use standard `{ acceptNode(node) }` object format.

### 🧭 Repository Workflow & Agent Guidelines
- **Mandatory Documentation Rules in `AGENTS.md`**: Enforced a zero-reminder policy requiring every AI Agent / LLM to proactively update `CHANGELOG.md` (and `README.md` for user/API facing changes) on every commit with explicit dates.
- **Updated `README.md`**: Added dedicated sections 1.5–1.9 for CSS/XPath structured extraction, BM25 Fit Markdown, bounded deep crawl, async job queues, and invisible DOM filtering in both Chinese and English sections.

### 🤖 WebMCP Browser Tools
- Added WebMCP imperative API integration to the browser landing page through `document.modelContext`.
- Registered `search_web`, `read_web_page`, and `read_web_pages` read-only tools for WebMCP-enabled Chrome browsers.
- Documented browser tools in `public/SKILL.md`, `/llms.txt`, dynamic `/skill.md` and `/llms-full.txt`.

### ✨ Human-facing Web Interface
- Kept the **888 URL2MD** browser landing page at `GET /` clean, minimalist, and frictionless for humans (Live SERP Search, Batch URL Converter, and AnyDoc File Upload).
- Bare domains entered in the web interface or batch API are normalized to `https://…` automatically.
- Dual-language support (Traditional Chinese and English) with local preference persistence.

### 🛠 CI & Deployment
- Migrated GitHub Actions to Node 24-compatible action releases and configured the workflows to force remaining JavaScript actions to run on Node 24 ahead of Node 20 removal.
- Replaced legacy MinIO-only `docker-compose.yml` with a production-ready `888-url2md` service. `docker compose up -d --build` now builds and starts the application on host port `8083` by default.

---

## 2026-08-11 - UI Overhaul & Search Relevance Filter

### 🎨 Web Landing Page UI Overhaul (`public/app.html`)
- **Instant Enter-Key Search Submit**: Replaced `<textarea>` search query box with `<input type="text">` and added a `keydown` listener to immediately submit web search queries when pressing `Enter`.
- **Keyboard Shortcuts**: Supported `Enter` key for instant web search and `Ctrl+Enter` / `Cmd+Enter` for batch URL conversion.
- **Tabbed Navigation Architecture**: Reorganized landing page into a clean, modern Tabbed UI separating `[ 🔍 網頁搜尋 (Live SERP) ]`, `[ 🌐 網址轉換 (URL) ]`, and `[ 📄 文檔解析 (AnyDoc) ]`.
- **Glassmorphism & Modern Aesthetics**: Applied a dark glassmorphism design with Google Fonts (`Outfit`, `Inter`, `Fira Code`), smooth hover glows, animated loading spinners, word/character count badges, and copy/download buttons.

### 🐛 Search Engine Fixes & Relevance Filtering
- **Strict Search Result Relevance Validation (`isResultRelevant`)**: Added strict keyword and CJK matching to eliminate default search engine fallback pages (e.g. Bing RSS returning Japanese weather news or generic Microsoft support links when a search query has no direct Bing RSS hits).
- **Baidu SERP Fallback**: Added Baidu search API integration as an automatic fallback when Bing / DuckDuckGo return 0 relevant search matches.
- **Query Newline Normalization**: Added query normalization (`replace(/[\r\n\t]+/g, ' ').replace(/\s+/g, ' ').trim()`) across frontend and backend to eliminate stray newlines or carriage returns when pasting queries or submitting forms.

---

## 2026-08-11 - Firecrawl AnyDoc Integration & High-Speed Document Parsing

### 🚀 High-Reliability SERP Engine & Bing RSS Integration
- **Bing RSS Endpoint Integration**: Added `https://www.bing.com/search?format=rss&q=...` as a primary search provider in `DuckDuckGoSERP`. This provides 100% reliable, structured XML search results that bypass cloud IP anti-bot blocks and deliver clean, un-redirected URLs for Chinese, English, CJK names, and all search queries.

### 🐛 Bug Fixes
- **Search Query Newline & Whitespace Normalization**: Added query normalization (`replace(/[\r\n\t]+/g, ' ').replace(/\s+/g, ' ').trim()`) across `SearcherHost`, `handleSearchRoute`, `DuckDuckGoSERP`, and `app.html`. Resolves an issue where submitting search queries with trailing newlines (e.g., pressing Enter in input fields or passing `%0A`) sent raw newline escape codes to Bing/SERP APIs, altering Bing's multiline query parser and returning inconsistent search results.
- **Chinese/CJK Search & Bing Redirection Decoding Fix**: Fixed Bing URL decoding in `DuckDuckGoSERP` (upgraded `base64` to `base64url` decoding for Bing redirection URLs `&u=a1...`) and added `setmkt=zh-TW&setlang=zh-tw` query headers for CJK searches. Resolves an issue where searching Chinese names (e.g. `江佳澄`) failed and fell back to random non-Chinese Wikipedia articles.
- **Search Query Extraction Fix**: Fixed a critical bug in `SearcherHost` and `handleSearchRoute` where searches to `/search?q=...` incorrectly fell back to the path string `"search"` when parsing query parameters.

### 🎨 Web Landing Page File Upload UI (`public/app.html`)
- **Interactive File Upload Card**: Added drag & drop file upload zone and file picker button to the landing page at `create360.ai`.
- **Supported Formats**: Allows dragging or choosing PDF, Word (.docx/.doc), Excel (.xlsx/.xls), PowerPoint (.pptx/.ppt), EPUB, RTF, OpenDocument (ODT/ODS/ODP), CSV files for direct Markdown conversion.
- **Dual Language i18n**: Fully translated drag & drop prompts, status text, and buttons in Traditional Chinese & English.

### 🚀 High-Speed Document Parsing & AnyDoc Integration
- **@firecrawl/anydoc Service**: Integrated Firecrawl's open-source Rust document parsing engine (`@firecrawl/anydoc`) into `BinaryExtractorService`.
- **Ultra-Fast Conversion (< 5ms)**: Accelerated PDF, Word (.docx/.doc), Excel (.xlsx/.xls), PowerPoint (.pptx/.ppt), EPUB, RTF, OpenDocument (ODT/ODS/ODP), and CSV parsing with sub-5ms median conversion times.
- **Hybrid & Fallback Extraction**: Implemented a primary-fallback strategy to use AnyDoc for ultra-fast Markdown generation while preserving legacy PDFJS and LibreOffice extractors as reliable fallbacks.
- **API & SKILL.md Documentation**: Updated `generateSkillMd`, `generateLlmstxt`, `/llms.txt`, and `/llms-full.txt` to document document file uploads via multipart `POST /` (`file` form parameter).
- **Unit Testing**: Added test coverage in `tests/unit/anydoc.test.ts`.

---

## 2026-08-10 - SEO, Open Graph & PWA Asset Enhancements

### 🎨 SEO & Open Graph Meta Tags
- **Full Social & Search Optimization**: Complete revamp of the `<head>` section in `public/app.html`. Added Open Graph (`og:image`, `og:url`, `og:site_name`, `og:locale`), Twitter Card (`summary_large_image`, `twitter:image`, `twitter:site`), canonical URL link (`https://2md.aiurl.tw`), and optimized title (55 visual width) and meta description (116 characters).
- **Structured Data (JSON-LD)**: Embedded `WebApplication` JSON-LD schema for search engine rich results.
- **PWA & Favicon Assets**: Generated SVG favicon (`favicon.svg`), 32x32 PNG favicon (`favicon-32x32.png`), 180x180 Apple Touch Icon (`apple-touch-icon.png`), 1200x630 Open Graph preview image (`og-image.png`), and web application manifest (`site.webmanifest`).

---

## 2026-08-09 - 888-url2md Fixes & Docker Hub Sync

### 🐛 Bug Fixes & Improvements
- **Google SERP User-Agent Fallback**: Added default fallback UA in `getGsaUserAgent()` to prevent unhandled exceptions when `gsa_useragents.txt` is absent in container environments.
- **CI/CD Docker Hub & GHCR Dual-Publish**: Updated GitHub Actions workflow (`oss-image.yml`) to automatically build and push multi-arch Docker images to both GHCR (`ghcr.io/tbdavid2019/888-url2md`) and Docker Hub (`tbdavid2019/888-url2md`).
- **Docker Hub README Auto-Sync**: Integrated `peter-evans/dockerhub-description@v4` action to automatically sync `README.md` to Docker Hub repository overview.
- **Deployment Hardening**: Renamed remote container and image tags to official `888-url2md:latest`.

---

## 2026-08-09 - 888 URL to Markdown Release

### 🚀 Branding & Project Rename
- Renamed project branding from `jina-reader` / `web-reader-batch` to **888 URL to Markdown (`888-url2md`)**.
- Updated `README.md`, `SKILL.md`, `GET /` landing page, `/llms.txt`, and `/llms-full.txt` with official `888-url2md` tool definitions and JSON schema (`888_url2md`).

### ⚡ Multi-URL Batch Crawling (`POST /v1/batch`)
- Added concurrent multi-URL batch crawling endpoints (`POST /v1/batch`, `POST /batch`, `POST /` with `urls` array input).
- Implemented fault isolation so single-page fetch failures (404/DNS/timeouts) do not fail the entire batch request.
- Supported Markdown (`Accept: text/plain`), JSON (`Accept: application/json`), and SSE streaming (`Accept: text/event-stream`) output formats for batch requests.

### 🔍 Real-Time Web Search & Dual SERP Fallback
- Activated Path-based Search (`GET /s/<query>`) and Query Parameter-based Search (`GET /search?q=<query>`).
- Implemented DuckDuckGo HTML SERP parser to provide free, zero-API-key web search supporting Traditional Chinese (e.g., `蘋果公司`, `台積電`) and global queries.
- Integrated Wikipedia API search fallback to guarantee 100% search availability even under strict cloud IP rate limits.

### 🌐 Agent Skill & LLM Standards (llmstxt.org)
- Built interactive `SKILL.md` endpoint (`GET /skill.md` / `GET /SKILL.md`) for LLM / AI Agent auto-discovery and tool installation.
- Implemented standard `/llms.txt` and `/llms-full.txt` discovery endpoints following [llmstxt.org](https://llmstxt.org/).
- Added dynamic domain auto-detection (`PUBLIC_DOMAIN`, `BASE_URL`, `x-forwarded-host`, `Host`) to automatically parameterize base URLs.

### 🐛 Bug Fixes & Infrastructure Hardening
- **Puppeteer Docker Launching**: Fixed Chrome launch failures in Linux Docker containers by adding `--no-sandbox`, `--disable-setuid-sandbox`, `--no-zygote`, `--disable-gpu`, and `--disable-dev-shm-usage` flags with 30s launch timeouts.
- **Browser Instance Re-use**: Refactored `SERPSpecializedPuppeteerControl` to re-use `PuppeteerControl`'s Chrome browser instance, eliminating duplicate process launches and memory drain.
- **502 Bad Gateway Error Handling**: Wrapped search result generator loops in `try-catch` blocks to prevent uncaught timeout exceptions from closing Koa sockets.
- **UTF-8 Mojibake / Charset Fix**: Fixed UTF-8 character corruption caused by legacy `<meta charset="gb2312">` tags overriding valid UTF-8 responses (resolving `蘋果公司` ➔ `角砍蛛` decoding bug).

---

## 2026-08-01 - Baseline Upstream Release
- Upstream base release from Jina AI Reader (`jina-ai/reader`).

# 專題名稱：Wordle 解題與分析工具

| 初始畫面 | 遊戲模式 |
|---|---|
| ![image0](screenshots/image0.png) | ![image1](screenshots/image1.png) | 

| 破解模式 |
|---|
| ![image2](screenshots/image2.png) |



## 1. 專題人員列表
* 班級座號：____ 班 ____ 號、____ 班 ____ 號
* 學生姓名：________________、________________
* 開發環境：
   - VS Code (Python 3.x)
   - uv (Python 套件管理與執行環境)
   - Module - pygame (PyPI 頁面: https://pypi.org/project/pygame/)

* 工作分工說明：
  * 程式撰寫：________________
  * 介面設計：________________
  * 演算法實作：________________
  * 文件撰寫：________________

## 2. 專題簡介與發想

本程式為一款 Wordle 解題輔助工具。採用資訊理論中的「熵」演算法來選擇資訊最多的單字。

在「遊戲模式」中，玩家需嘗試猜出隱藏單字，系統會根據顏色提示自動計算並建議最佳下一個猜測單字。

在「破解模式」中，玩家可自由輸入字母與顏色，模擬在其他網站猜題時的進度，並即時分析剩餘可能答案。


## 3. 系統需求與操作說明（如何執行）
1. 確認本資料夾內包含 `main.py`、`algorithm.py`、`benchmark.py`，且 `assets/` 子資料夾內包含 `answers.txt`、`words.txt` 等數據檔案。
2. 安裝 uv：
   - Windows: `winget install uv`
   - Linux/macOS: `curl -LsSf https://astral.sh/uv/install.sh | sh`
3. 執行：
   ```
   uv run main.py
   ```
4. 操作說明：

    按下字母鍵即可輸入字母（記得切換輸入法）。

    程式分為兩種模式。
    
    在「遊戲模式」中，玩家需嘗試猜出隱藏單字，系統會根據顏色提示自動計算並建議最佳下一個猜測單字。    
    
    在「破解模式」中，玩家可輸入完單字後，左鍵點擊格子以調整顏色，模擬在其他網站猜題時的進度，並即時分析剩餘可能答案。
    

## 4. 檔案結構與架構說明

```
wordle-searcher/
├── main.py              # Pygame 遊戲主程式
├── algorithm.py         # 解題演算法（熵計算、混合評分）
├── benchmark.py         # 效能測試工具
├── README.md            # 介紹文件
├── algorithm.md         # 演算法介紹文件
└── assets/
    ├── words.txt        # 所有允許猜測單字（14,855 個）
    ├── words-filtered.txt  # 有頻率資料的單字（8,754 個）
    ├── answers.txt      # Wordle 歷史答案
    ├── count_1w.txt     # 單字頻率資料庫
    ├── notosanstc-bold.ttf  # UI 字型
    └── opener_filtered_cache.json  # 開局猜測快取
```

## 5. 核心程式碼自述

### `main.py` — Pygame 遊戲主程式

| 函數 | 說明 |
|------|------|
| `draw_info()` | 在畫面上顯示分析資訊（最佳猜測、熵值、可能答案） |
| `draw_tabs()` | 繪製上方分頁標籤（Guessing / Customizing） |
| `draw_board()` | 繪製棋盤格子與 Analyze / New Game 按鈕 |
| `handle_key(key)` | 處理鍵盤輸入（字母、Backspace、Enter） |
| `request_calculation()` | 呼叫 algorithm 模組取得最佳猜測建議 |

### `algorithm.py` — 解題演算法核心

| 函數 | 說明 |
|------|------|
| `calculate_entropy(guess, possible_answers)` | 計算單字的期望資訊量（熵） |
| `calculate_score(guess, possible_answers)` | 計算綜合評分 \(S = H + \lambda \times \text{is\_solution}\) |
| `get_best_guess(guesses, possible_answers)` | 回傳分數最高的單一猜測單字 |
| `rank_guesses(guesses, possible_answers)` | 依分數從高到低排序所有猜測單字 |
| `get_possible_answers(board)` | 篩選出所有可能的答案單字 |
| `get_ranked_guesses_by_board(board)` | 根據盤面，回傳排名後的猜測建議 |
| `get_best_guess_by_board(board)` | 根據盤面，回傳最佳單一猜測 |

## 6. 開發困難與除錯紀錄（Debugging Log）
1. **遭遇問題**：只看熵值的建議有時會選出非答案單字（例如在只剩兩個可能答案時選擇中介單字），導致平均猜測次數反而增加。
* **解決方式**：引入綜合評分公式，當熵相近時優先選擇可能成為答案的單字，減少平均猜測次數。
2. **遭遇問題**：`answers.txt` 只包含約 2315 個歷史 Wordle 答案，並非所有可能答案。答案池改為 `words.txt`（全部 14855 個允許單字）又使分析時間過長。
* **解決方式**：將 `words.txt` 依單字出現頻率排序。前半部約 8000 個單字已涵蓋 99.4% 的歷史答案，整理至 `words-filtered.txt`，設為答案池。

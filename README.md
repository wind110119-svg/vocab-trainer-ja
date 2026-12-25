# 句練 日文

日文單字練習 PWA（試做版）：看一句日文，從三個假名選項選出空格的答案，答對後顯示漢字、中文並朗讀整句。
架構沿用英文版 [vocab-trainer](https://github.com/wind110119-svg/vocab-trainer)。

網址：https://wind110119-svg.github.io/vocab-trainer-ja/
（iPhone 用 Safari 打開 → 分享 → 加入主畫面，再從主畫面開始練習）

## 檔案
- `index.html`、`sw.js`：由 `src/build.py` 產生，不要直接改
- `src/words/`：題庫，格式見 `src/words/README.txt`
- `src/template.html`：頁面程式
- `src/sw.template.js`：離線快取
- `src/check_yomi.py`：用辭典核對漢字讀音

## 和英文版不同的地方
- 選項只顯示假名，答完才顯示漢字和中文；動詞、形容詞的選項用辭書形
- 漢字預設標假名，可以在設定關掉
- 作答前可以按「看中文」，但那題不算答對，會再出現（新字第一次出現不受影響）
- 級數用 JLPT N5–N1，參考民間字表加人工判斷
- 和英文版在同一個網域，所以 localStorage（`kuren-ja-*`）和快取（`kuren-ja-*`）的名稱要分開

學習紀錄只存在使用者手機，不在這個 repo 裡。

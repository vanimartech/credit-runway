# Credit Runway

在帳單或停機通知之前，先知道點數哪天會用完。

由 [vanimartech](https://github.com/vanimartech) 製作與維護。[English](README.md)

## 要解決的問題

方案附的點數看起來很夠用。兩週後網站被暫停，做圖工具說「已達上限」，卻沒有人知道點數花去哪裡。

## 它會做什麼

- 用簡單的使用紀錄，算出每種動作花了多少點
- 顯示目前的速度、從今天起的安全速度，以及點數用完的日期
- 可以保留一筆不准動用的額度
- 開工前先回答「這件事點數夠不夠」
- 費率由你自己填，任何服務都能用

## 快速開始

```bash
python scripts/runway.py examples/plan.json examples/usage.csv
python scripts/runway.py examples/plan.json examples/usage.csv --want image=30 --want publish=1
```

需要 Python 3.9 以上，不必安裝其他東西，也不需要帳號或 API 金鑰。

## 當成 AI 技能使用

把整個資料夾複製到任何能讀 `SKILL.md` 的 AI 代理人技能目錄，然後說：「這是我這個月的用量，點數撐得到月底嗎？該先省哪一項？」

## 測試

```bash
python -m unittest discover tests
```

## 限制

它假設接下來的日子和前面差不多，所以特別忙的一週會讓預測失準。它不會連到任何服務商，也沒有計算免費額度、階梯價格與自動加購。範例裡的費率是虛構的。

## 原創聲明

程式、文字與範例都是為這個專案撰寫，沒有附帶第三方的程式或素材。

## 授權

MIT，見 [LICENSE](LICENSE)。

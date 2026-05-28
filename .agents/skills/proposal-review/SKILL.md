---
name: proposal-review
description: 提案骨子、HTML slide、Q&A、競合比較を人間レビュー前または提出前に点検し、固有性、数字、禁則、スコープ、出力整合性、placeholder、機密情報の問題を洗い出すときに使う。
allowed-tools:
  - Read
  - Write
  - Bash(rg:*)
  - Bash(node:*)
  - Bash(npx:*)
---

# proposal-review

提出前のセルフレビューを通す。blocking issue があれば final 化を止める。

## 主要処理フロー

1. 対象 case の `hearing/<case-id>.md` / `proposal/<case-id>.md` / `slide/<case-id>/` / `qa/<case-id>.md` / `competition/<case-id>.md` を全部読む。
2. 下記の観点で点検し、severity（blocking / major / minor）を付けて `review/<case-id>.md` にまとめる:

### 観点 1: 固有名詞密度（blocking 候補）

- 顧客企業名、サービス名、既存サイトのページ名、競合 3 社、業界特有の言い回しが提案書全体で **最低 X 箇所** 出現するか
- 顧客発言の引用ブロックが **1〜3 箇所** あるか（hearing から）
- テンプレに固有名詞を差し込んだだけの密度になっていないか

> X の閾値は pilot で実測して確定する。当面は「Cover / Summary / 現状理解 / 課題」の 4 スライドにそれぞれ最低 1 つ以上を目安にする。

### 観点 2: 数字 3 分類（blocking）

- 事実値（顧客提供 / 実測）に余計な出典が付いていないか
- 推定値に出典と取得日が **必ず併記** されているか
- 仮説値に「私たちの仮説」明示と根拠ロジックが添えられているか
- 視覚的にも 3 種が区別されているか

### 観点 3: スコープアウト（blocking）

- 「やらないこと」セクションが提案書に必ず存在するか
- 「今回の見積もりに含まれないもの」「次フェーズで検討する項目」「他社・他ベンダーに任せたほうが良い領域」が書かれているか

### 観点 4: 禁則表現（major）

- 誇張形容詞「圧倒的」「劇的に」「最先端の」が含まれていないか
- 押し付け「貴社にとって最適な」が含まれていないか
- AI 由来の機械翻訳調「〜することができます」連発、無意味な「効果的に」「効率的に」が含まれていないか
- 完成版コピーを書いてしまっていないか（「方向性の例文まで」を超えていないか）

### 観点 5: placeholder / 未完成（blocking）

- `${...}`、`TODO`、`FIXME`、`<placeholder>`、`XXX` が `proposal` / `slide` で `status: final` 段階で残っていないか
- 「（要確認）」「（追って）」のような未完成マーカーが顧客提示分に残っていないか

### 観点 6: 機密情報 / secret（blocking）

- API key（`sk-` / `sk-proj-` 形状）、JWT、PAT、メールアドレス（本物）、電話番号（本物）が含まれていないか
- 顧客の非公開価格、契約条件、内部メモが顧客提示分に混ざっていないか

### 観点 7: 出力整合性（major）

- proposal の見積もりレンジと slide / qa の数字が整合しているか
- proposal のサイトマップと slide の構成が整合しているか
- qa / competition の参照 case_id が正しいか

### 観点 8: 顧客発言の整合（minor）

- 顧客発言の引用が hearing にある言葉から逸脱していないか（語り直し禁止）

3. blocking issue が **1 件でも残っていれば**、`proposal` / `slide` の `status` を `final` に進めない。修正後に再レビューする。
4. blocking なしになるまでループ。最大 3 回までで、それを超える場合は `ask/<case-id>-review-escalation.md` を起票し人間判断を仰ぐ。

## やらないこと

- blocking を残したまま final 化しない。
- 推測で修正値を書き換えない（事実値・推定値・仮説値の区別を維持）。
- レビュー結果を `memory/` に勝手に書き込まない（決着後に sales-proposal-writer 本体が `memory/runs.md` に追記）。

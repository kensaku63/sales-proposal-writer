---
name: slide-rendering
description: 承認済みの提案骨子から、正式提示用の Pretext-native HTML slide、speaker notes、必要に応じた Marp fast-lane スライドを生成するときに使う。骨子が approved 状態でないと動作しない。
allowed-tools:
  - Read
  - Write
  - Bash(npx:*)
  - Bash(node:*)
  - Bash(python3:*)
  - Bash(rg:*)
---

# slide-rendering

approved 状態の `proposal/<case-id>.md` から HTML slide を生成する。

## 主要処理フロー

1. `proposal/<case-id>.md` の frontmatter で `status: approved` を確認する。approved 以前なら停止し、`hearing-structuring` のレビューゲートに戻す。
2. `knowledge/brand-profile.md` と `knowledge/slide-profile.md` を読む。未指定なら company default を使う。
3. **正式提示用** `slide/<case-id>/index.html` を生成:
   - 構造は `<section class="slide ...">` 単位で固定。
   - Pretext bundle (`knowledge/vendor/pretext.js`) を vendor asset として参照。
   - `@page { size: 1920px 1080px; margin: 0; }` + `page-break-after: always` で 1 スライド = 1 ページ（PDF 印刷で堅い）。
   - `document.fonts.ready` でフォントロード後に Pretext `prepare()` → `layout()` を呼び、`--pretext-h` CSS 変数で確定高さを反映。
   - 章立ては identity の固定型に従う: Cover / Summary / 現状理解 / 課題 / ターゲット / コンセプト / サイト構成 / KPI とスケジュール / 概算見積 / 次回までのお願い。
4. **speaker notes** `slide/<case-id>/notes.md` を併走生成:
   - 各スライドについて「このスライドで言うこと」「言わないこと」「想定反論」を書く。
   - 価格・納期の確定値は書かない（`sales-closer` 領分）。
5. **fast lane** が指定された場合だけ `slide/<case-id>/draft.marp.md` を生成:
   - 社内回覧と仮提案用。**社外配布禁止**。approved 後は archive する。
   - `npx -y @marp-team/marp-cli@4 draft.marp.md -o draft.pdf` で PDF 化可能。
6. **slide-validator** hook で HTML を検証:
   - `@page` 宣言の存在
   - `<section class="slide">` 構造（`slide cover`, `slide summary` 等の variant 許容）
   - placeholder（`${...}`、`TODO`、`FIXME`）の残存検出
   - `page-break-after: always` の存在
   - Cover gradient → `@media print` 単色フォールバックの存在
   - 1920×1080 → A4 縮小時に 16pt 以上を保証するフォントサイズ閾値

## 禁則表現の自浄

生成後に下記を機械的に検出して書き換える:

- 誇張形容詞: 「圧倒的」「劇的に」「最先端の」
- 押し付け: 「貴社にとって最適な」
- AI 由来の機械翻訳調: 「〜することができます」連発、無意味な「効果的に」「効率的に」

検出した場合は内部メモに残し、`proposal-review` で再点検する。

## やらないこと

- approved でない骨子からは生成しない。
- 完成版コピーは書かない（方向性の例文まで）。
- 顧客情報をハードコードしない。テンプレ変数で受け、`knowledge/` から流し込む。
- Pretext bundle の最新版を実行時に外部から取得しない（vendor 化済みを使う）。

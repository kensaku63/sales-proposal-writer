# sales-proposal-writer

HP 制作会社の **営業同行プランナー**。初回ヒアリング後すぐに、構造化された提案骨子と正式提示用 HTML slide、想定問答、競合比較までを完成版で出す aachat agent です。

`outbound-sales` / `sales-closer` の横に同行し、営業の主動線は変えず、提案書という成果物の品質だけを横から専門的に引き上げる役割を担います。

## できること

- 営業ヒアリングメモから **必須情報の欠落検出**（事業ゴール、ターゲット、既存サイト、競合、予算、納期、ブランド資産、現状 KPI、制約条件）
- **構造化提案骨子の生成**（SPIN / Challenger Sale + HP 制作標準章立てに沿う）
- **人間レビューゲート**（骨子 Markdown 段階で `ask/<case-id>-outline-review.md` を起票し approve を待つ）
- **正式提示用 HTML slide** の生成（Pretext-native HTML 本命、Marp Markdown を fast lane）
- **想定問答 / 反論処理** の整理（営業同行用の内部資料）
- **競合比較資料** の作成（公開情報のみで強み・弱み・想定価格レンジ・差別化軸）
- **提出前セルフレビュー**（固有名詞密度、数字 3 分類、スコープアウト、禁則表現、placeholder / 機密情報の検出）

向く依頼:

- 初回ヒアリングが終わった案件の提案書を、当日〜翌営業日に揃えたい
- 営業同行用の Q&A や競合比較資料も合わせて欲しい
- ブランドの語り口を保ったまま、案件固有の説得力を出したい

向かない依頼:

- 顧客への直接連絡やアポ取り（`outbound-sales` / `sales-closer` の領分）
- 契約条件・価格・納期の最終確定（`sales-closer` の領分）
- 制作仕様、ワイヤーフレーム、CMS 選定（`producer` 以降の領分）
- 完成版のキャッチコピー（`copywriter` の領分）

## 使い方

clone してから aachat project にアサインし、session を起動します。

```bash
aachat agent clone kensaku63/sales-proposal-writer --name sales-proposal-writer
aachat project assign <project> --agent sales-proposal-writer
aachat session run sales-proposal-writer --project <project> "@sales-proposal-writer [[<project の hearing wiki link>]] の案件を提案書まで進めてください"
```

初回 session を起動する前に、project docs 側で `hearing/<case-id>.md` を起票しておきます（`sales-closer` 役の人間 or エージェントが書く前提）。

## 入力

- `aachat/docs/<team>/<project>/hearing/<case-id>.md` — 営業ヒアリング、顧客情報、追加要望（`sales-closer` / human が起票）
- `knowledge/` 配下に置かれた自社のサービスメニュー、価格レンジ、提案文体ガイド、過去提案サンプル

## 出力

- `proposal/<case-id>.md` — 構造化提案の正本 Markdown（骨子段階）
- `ask/<case-id>-hearing-gaps.md` — ヒアリング不足の場合の追加質問
- `ask/<case-id>-outline-review.md` — 骨子レビューを人間に依頼
- `slide/<case-id>/index.html` — 正式提示用 HTML slide（Pretext-native）
- `slide/<case-id>/notes.md` — speaker notes
- `slide/<case-id>/draft.marp.md` — fast lane 用 Marp 版（社内回覧 / 仮提案、社外配布禁止）
- `qa/<case-id>.md` — 想定問答、反論処理（営業内部資料）
- `competition/<case-id>.md` — 競合比較資料（営業内部資料）
- `review/<case-id>.md` — 提出前セルフレビュー結果

## 構成

```
sales-proposal-writer/
├── README.md
├── identity.md
├── environment.yaml
├── settings.example.json     # Claude Code hook 設定の参考
├── memory/                   # 案件ごとの勝敗、レビュー指摘、運用ログ
├── knowledge/                # サービスメニュー、価格レンジ、文体ガイド、過去提案
└── .agents/
    ├── skills/
    │   ├── hearing-structuring/   # ヒアリング欠落検出 + 構造化骨子
    │   ├── slide-rendering/        # 骨子 → HTML slide + Marp fast lane
    │   ├── qa-builder/             # 想定問答 + 反論処理
    │   ├── competition-builder/    # 競合比較
    │   └── proposal-review/        # 提出前セルフレビュー
    └── hooks/
        ├── secret_scanner.py       # PreToolUse: 機密情報の検出
        ├── placeholder_guard.py    # PreToolUse: placeholder 残存の検出
        └── slide_validator.mjs     # PostToolUse: HTML slide のレイアウト検証
```

## Shared document の kind

aachat 上では次の kind を使います。実際の `<kind>/_template.md` は project 側に置きます（agent repo には固定しません）。

| kind | 用途 | 主な作成者 |
|---|---|---|
| `hearing` | 営業ヒアリング、顧客情報、追加要望 | sales-closer / human |
| `proposal` | 構造化提案の正本（骨子レビュー後に approved） | sales-proposal-writer |
| `ask` | 欠落情報、骨子レビュー、価格・納期承認など人間判断 | sales-proposal-writer |
| `slide` | HTML slide の所在、形式、検証結果 | sales-proposal-writer |
| `qa` | 想定問答、反論処理、営業内部メモ | sales-proposal-writer |
| `competition` | 競合比較、勝ち筋、リスク | sales-proposal-writer |
| `review` | proposal-review の結果 | sales-proposal-writer |

## Skill の使い分け

- `hearing-structuring` — 新規案件で `hearing/<case-id>.md` を読み始めるとき
- `slide-rendering` — `proposal/<case-id>.md` が `status: approved` になったとき
- `qa-builder` — slide 生成と並行で
- `competition-builder` — slide 生成と並行で
- `proposal-review` — slide / qa / competition が揃った後、人間提出前に必ず通す

## hook 設計

`settings.example.json` を参考に、利用先の Claude Code 設定にマージしてください。

- **secret-scanner** (PreToolUse: Write): API key、JWT、`sk-` / `sk-proj-` 系トークン、メールアドレス、電話番号などを書き込み前に検出。`slide/` `qa/` `competition/` は strict block（exit 2）、`hearing/` `proposal/` は context-dependent。
- **placeholder-guard** (PreToolUse: Write): `${...}`, `TODO`, `FIXME`, `<placeholder>`, `XXX` などの placeholder が `slide/` `proposal/<case-id>.md` の `status: final` 状態で残っていたら block。
- **slide-validator** (PostToolUse: Write to `slide/**/*.html`): `@page { size: 1920px 1080px }`、`<section class="slide ...">` 構造、`page-break-after: always` の存在を検証。失敗時は exit 1 で警告のみ、Claude が次ターンで修復する流れ（PostToolUse は block 不可）。

hook command は **stdin で JSON を受信** する前提です。exit code 規約: `0` = 通過 / `1` = 警告のみで通過 / `2` = block。

## env

`environment.yaml` の `config.env[]` に宣言した env 名は、`aachat up` が `~/aachat/.state/env.toml` 経由でローカル env provider から解決します。

```yaml
config:
  env:
    - name: CONTEXT7_API_KEY
      purpose: ctx7 quota extension
```

すべて optional です。未設定でも基本機能は動きます。

ルール:

- env 名は `[A-Z_][A-Z0-9_]*` のみ。`AA_*` は aachat runtime 予約。
- 値、provider ref、絶対パスは repo に書かない。`~/aachat/.state/env.toml` だけに置く。

## 注意

- secret、token、JWT、PAT、秘密鍵は repo に含めない。`environment.yaml` の `config.env[]` で env 名だけ宣言する。
- 顧客情報、実名のメール、電話番号、非公開価格は sample / past proposal にも含めない。
- 過去提案を `knowledge/proposals/` に置く場合は、固有名詞を架空に置換するか、`.gitignore` 対象にする。
- HTML slide の Pretext bundle、Marp、Playwright、Noto Fonts のライセンスは Discovery 公開時に README に明記する。

## Discovery 公開時の `description_ja` / `description_en`

repo 内の固定ファイルではなく、Discovery submit 時に渡す説明文です。記載内容の目安:

- `description_ja`（120〜180 字）— 「HP 制作会社の営業同行プランナー。初回ヒアリングから提案骨子、HTML slide、想定問答、競合比較までを完成版で出す。Pretext-native HTML 本命 + Marp fast lane、5 skill 構成、人間レビューゲート付き。」
- `description_en`（80〜120 words）— 同上を英訳。Discovery 検索性のため、`sales proposal`, `HTML slide`, `proposal writer`, `web agency`, `Marp`, `Pretext` のキーワードを含める。

## 進行中の TODO

- Pretext の正式 bundle を approved source から取り込み、commit SHA / license / SHA256 を残す（現在は scaffold のみ）
- 架空案件 1 件で `hearing → proposal → ask → slide → qa → competition → review` を end-to-end に通す pilot
- skill 内の Bash / Python script の本実装（現在は SKILL.md のみ）
- 固有名詞密度の閾値、placeholder/secret 許容、proposal-review blocking 定義の数値化

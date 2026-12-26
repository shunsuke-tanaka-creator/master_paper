# master_paper

研究用キーボードと生活情報による生活状態モデルの修士論文原稿。

[校閲版PDF](thesis.pdf) ／ [手書き注釈の一覧と確認事項](reviews/2026-12-01-author-annotations.md)。主な修正箇所を黄色で示す。PDFの余白にある付箋を開くと変更理由を読める。

## 原稿の編集とPDFの生成

[thesis.tex](thesis.tex)で表紙と文書全体の設定を管理し、本文は`chapters/`内の章別`.tex`を編集する。章節・図の番号はLaTeXが付ける。本文の引用には`\autocite{引用キー}`、相互参照には`\label`と`\ref`を使う。

PDFの生成にはLuaLaTeX、LuaTeX-ja、latexmk、Biber、作図用のTikZ、図の参照先を調整するhypcap、校閲表示用のlua-ulとluacolorを使用する。余白の付箋を標準PDFノートに変換するため、Python 3とPyMuPDFも必要である。macOSではヒラギノを、ヒラギノがない環境ではNoto Serif CJK JPとNoto Sans CJK JPを使用する。フォントによって改行・ページ割りが変わる場合がある。

```bash
python3 -m pip install PyMuPDF==1.26.6
bash scripts/build_pdf.sh
```

生成先は`build/thesis.pdf`。組版後に付箋を標準PDFノート（Text / Note / Popup）へ変換し、コメント本文・作者・該当ページを保持する。`sample/`には過去の版を収録している。

## 論文の主構成と関連PR

**固定24活動分類と独立Task推定の重複をやめ、共有三階層LSTMからPlace・Behavior・現在/日次5尺度を扱う。** Behaviorのカテゴリ数は固定しない。埋め込みと各候補の代表との類似度で割当て先を求め、候補間の時間遷移は別に記録する。本人確認と命名を機械の候補生成とは区別する。

第2章では、FSS 2026で比較した直前文の有無と、日常のキーボードで本人に確かめる仕組みを説明する。第6章の「拠点と行動の履歴を用いた日本語入力支援」は未実装の検証案であり、先行研究の実験結果とは区別する。図は `figures/` のTikZファイル、生活状態モデル図は同フォルダの編集可能なSVGで管理する。

以下は2026-11-18時点の統合履歴である。

- サーバー実装: [switch_bot_python #9](https://github.com/shunsuke-tanaka-creator/switch_bot_python/pull/9)は2026-11-18に`main`へマージ済みである。
- iOSアプリ互換性: [communication-keyboard #8](https://github.com/shunsuke-tanaka-creator/communication-keyboard/pull/8)は2026-11-18に`main`へマージ済みである。
- 修論原稿: PR #1（`feat/unified-life-pattern-discovery`）は、`main`の`c4af3d2`を統合した本原稿を`main`へ取り込むPRである。関連実装PRの統合と、修論PR自身のマージは別の操作である。
- サーバー仕様: `main`の[life-pattern-discovery.md](https://github.com/shunsuke-tanaka-creator/switch_bot_python/blob/main/docs/life-pattern-discovery.md)および`research/discovery_{model,learning,map,service,cli}.py`を基準とする。

本番への切替・デプロイ・実参加者での精度検証は別途必要である。[switch_bot_python #27](https://github.com/shunsuke-tanaka-creator/switch_bot_python/pull/27)で研究アーキテクチャの既定を`discovery`に変更した。実際の研究サーバーの設定・配備済みモデルは別途確認する。

## 章構成

- 第1章: [序論](chapters/01-introduction.tex)
- 第2章: [ライフログ研究の展開と生活状態モデルの数理的基盤](chapters/02-related-work.tex)
- 第3章: [生活情報の観測と学習データ構築](chapters/03-system.tex)
- 第4章: [共有三階層LSTMによる生活パターン発見と状態推定](chapters/04-model.tex)
- 第5章: [評価実験](chapters/05-evaluation.tex)
- 第6章: [結論](chapters/06-conclusion.tex)
- [謝辞](chapters/07-acknowledgements.tex)
- [参考文献](references.bib)

提案方式における候補の割当てと追加は第2章2.3.2–2.3.3、計算式は第4章で示す。旧実装は互換性を説明するために必要な範囲で記載する。実験1の比較方式は単一LSTM、重み共有型LSTM、独立三階層LSTMであり、旧実装そのものを指すわけではない。

## モデルの役割

| 要素 | 現行の提案構成 | 旧実装・別途の検討案 |
| --- | --- | --- |
| 三階層LSTM | 各推定対象で共有するエンコーダ（時間尺度ごとのLSTM重みは独立）、入力98・隠れ48 | 24活動と現在/日次5尺度 |
| Place / Behavior | 独立した各32次元射影と本人確認ID | 独立ContextLSTMのplace/task |
| パターンマップ | DiscoveryMap、訓練側で構築し推論時は固定 | 生観測GrowingMap |
| 24種類の活動 | 活動の選択回答は尺度回答の集計と行動候補の説明に使う。確認した行動IDに任意で付ける分類は表示用で、学習や推定には使わない。 | 固定分類の教師と出力 |
| 5尺度 | 回答済み座標のHuber損失、支持不足は非表示 | 旧個人履歴条件付け・暫定値の経路 |
| SSL | 再構成・将来予測と教師損失の同時学習 | 独立した事前学習実験 |
| 個人適応 | 個人の観測・確認による表現とID | 部分プーリング・prequentialは独立比較 |

移動窓版は`life-discovery-v2-rolling28`（[switch_bot_python #28](https://github.com/shunsuke-tanaka-creator/switch_bot_python/pull/28)でmainに反映）、旧暦窓版は`life-discovery-v1`。直近1時間・24時間・28日を推定時刻から構成し、学習時に記録した窓で推論する。旧暦窓版からの切替には再学習と検証が必要である。`task`は保存・通信上のBehaviorの互換名で、別の推定器ではない。旧基本モデルの86,050というパラメータ数を新構成の数値として引用しない。

文章特徴は共通のLocalEncoderで生成する。主条件はローカルSentenceTransformerの`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`であり、384次元の出力を固定射影で32次元化する。新方式のCLIでは`--text-model`による明示指定が必要で、未指定の文字n-gram経路は比較条件として区別する。入力原文を外部AIサービスへ送信しない。

旧基本モデルの版は`hierarchical-v2-received-cutoff`、独立ContextLSTMの版は`behavior-context-v2-received-cutoff`である。独立ContextLSTMの隠れ次元24は、提案する共有エンコーダの隠れ次元48とは区別する。GPSによる拠点推定は用いない。

補助的な「普段との差」の処理には、入力訂正率の`typing_change`、過去56日の`conditional`、過去84日の`weekday_trends`がある。訂正率は日単位に集約し、1日50 inserts以上を有効日、基準を暫定3日・正式5日、閾値を99パーセンタイルと0.02の大きい方とする。これらは共有エンコーダによる推定とは別の処理であり、新状態に基づく運動提案の有効性を示すものではない。

## 実装と評価の境界

重みと候補マップの更新はバッチ再学習で行う。ライブ推論時に隠れ状態を持ち越したり、クラスタを逐次永続化したりする構成ではない。未知観測からの候補生成は次回学習へ反映する。モデル更新時は既知IDの元観測を再埋め込みし、異なるモデルの重心を混ぜない。

新状態に基づく運動提案は停止する。Discoveryの休憩支援は既定の `discovery_support_mode=shadow` では判定・記録のみを行い、新支援質問を配信しない。研究処理と `live` を明示的に有効化した場合は、支援条件・質問予算等を満たす質問を配信する。支援効果は未検証である。旧方式の動作は変更しない。短時間層・日内層の同一推定例内でのチャンク間の状態保持とTBPTTは実装済みである。推論時点間の状態継承、時間窓の比較、参加者間共有、参加者macro集計、未知検出の詳細評価は追加検証の計画と区別する。

第5章は合成人物1002の2029年学習・2030年最終評価で得た3構造の比較結果と、時間窓・状態継承の追加比較および同室短時間タスク実験の計画である。合成結果は実データ精度やanormal検出の有効性の証明ではない。追加比較の条件と未使用評価データは採点前に固定する。研究倫理審査は2026年12月25日に承認された（R8-070）。実参加者実験は承認された計画に従い、変更が必要な場合は確認する。

## 補助資料と履歴

`notes/ideas`・`notes/literature`・`notes/meeting`は検討メモ、`figures`は図、`experiments/YYYY-MM-DD-名前/`は実験記録を保存する。旧図を新方式の構造としてそのまま流用しない。

以下は変更前の原稿・実装を対象とした履歴資料であり、改稿後の新方式の図・数式や有効性を検証した資料として流用しない。

- [2026-11-17 総合査読](reviews/2026-11-17-comprehensive-review.md)
- [変更前の全51表示数式の点検](reviews/2026-11-17-equations.md)
- [検証範囲・未検証事項](reviews/2026-11-17-coverage.md)
- [参考文献19件の書誌照合](reviews/2026-11-17-bibliography.md)
- [変更前の出現索引](reviews/2026-11-17-manuscript-index.json)

`fig_hierarchical_lstm.png`、`fig_system_overview.png`、`fig_growingmap.png`は従来構成の図としてのみ参照する。ファイルは保持するが、共有エンコーダとDiscoveryMapの検証済み構造図とは扱わない。

## mainの整合修正と動作確認資料

`main`の`c4af3d2`に含まれる整合修正を保持する。従来GrowingMapでは、使用しない近傍更新式を採用せず、座標別回数に基づく逐次平均（coordinate means）を用いる。状態変更回数を$N_{ab}$、自己遷移を除く変更先構成比（state-change ratios）を$Q_{ab}$とし、分母0は未定義とする。これは滞在を含む次観測の予測確率ではない。提案DiscoveryMapの正規化プロトタイプ更新とは別の式である。

文エンコーダのSentenceTransformerへの整合は、両方式に共通する入力特徴の条件として第3章3.2.2に保持する。[2026-11-17の導入確認](experiments/2026-11-17-sentence-encoder/README.md)は合成データ等による実装動作確認であり、実参加者での精度改善や新方式の意味分離の結果ではない。

[thesis_updated_20261117.pdf](sample/thesis_updated_20261117.pdf)は、2026-11-17の修正を記録した版である。

# Works「おうちでBEAT」の詳細ページ Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Works 04 のカードを、非公開になった GitHub ではなく、新しい詳細ページ `works/04.html` へつなぐ。

**Architecture:** 静的サイト（ビルドなし）。`works/03.html` を型にして `works/04.html` を作る。写真と動画は、outi-de-beat を作業用フォルダに複製してブラウザ用に書き出し、スマホの大きさで撮る。

**Tech Stack:** HTML / CSS、テストは Python 標準の unittest。撮影は Expo の Web 書き出し、playwright-core（手元の Chrome）、ffmpeg。

**Spec:** `docs/superpowers/specs/2026-12-29-works-outi-de-beat-detail-design.md`

## Global Constraints

- 画像（`images/` の中のファイル）は 1 つ 400KB 以下、合計 2MB 以下。今の合計は 1,563KB なので、足せるのは約 485KB。
- 動画に音の入れ物（音声トラック）を入れない。
- outi-de-beat のフォルダには手を入れない。撮影は作業用フォルダの複製で行う。
- 文言は平易な日本語。ユーザーが言っていないことを、ユーザーの言葉として書かない。

## Review Focus

- 動画に音声トラックが残る → `images/` の mp4 すべてに音声トラックが無いことをテストで確かめる（Task 2）。
- どこかのページに outi-de-beat の GitHub へのリンクが残る → 全ページで無いことをテストで確かめる（Task 2）。
- 縦長の動画が幅いっぱいに広がり、画面より縦に長くなる → `.demo--sp` で幅に上限を付ける。figure に `demo--sp` が付いていることをテストで確かめる（Task 2）。
- 新しい画像がどこからも使われない、または合計の上限を超える → 既存の `test_no_unused_images` と `test_total_image_size` が新しいページも見る（Task 2 で `PAGES` に足す）。
- スマホ表示で写真が出ない → `.shot--sp` に `app-sp.jpg` を入れる。代替テキストをテストで確かめる（Task 2）。

---

### Task 1: 写真と動画を撮る

**Files:**
- Create: `images/work/04/app-pc.jpg`（1600×846。タイトル、楽曲選択、プレイの3画面を横に並べる。背景と枠は `images/work/03/app-pc.jpg` に合わせる）
- Create: `images/work/04/app-sp.jpg`（600×1298。プレイ画面。動画の poster も兼ねる）
- Create: `images/work/04/record.jpg`（600×1298。叩いた記録をとる画面）
- Create: `images/work/04/play.mp4`（390×844、音なし、H.264。タイトル → 楽曲選択 → 難易度 → プレイ）
- 撮影の道具は作業用フォルダ（scratchpad）に置き、リポジトリには入れない。

**Interfaces:**
- Produces: 上の 4 ファイル。Task 3 がこのパスで参照する。

- [x] **Step 1:** 作業用フォルダの複製を Web に書き出し、手元だけで開く
- [x] **Step 2:** playwright-core で 390×844（2倍）の画面を撮る。プレイ画面は、ノーツが判定の位置に来たら、そのレーンに touchstart を送って叩く
  - 実施時の変更: ブラウザ版は再生位置の知らせが粗く、描き直しも重いため、そのままでは判定がずれた。撮影用の複製だけ、曲の位置をページの時計から求めるように 3 か所変え、Playwright の clock でページの時計を止めて 1 コマ（50ms）ずつ進めながら叩いた。結果はすべて PERFECT
- [x] **Step 3:** 記録の画面は、開発中だけ出るボタンのため、書き出しを開発版にして撮る
- [x] **Step 4:** 1 コマずつ撮った画像（20fps、320 コマ）を、ffmpeg で `-an` を付けて mp4 にする（crf 33）
- [x] **Step 5:** 3画面を横に並べた写真を、HTML を組んでスクリーンショットで作る
- [x] **Step 6:** 確かめる。`ffprobe` で音声トラックが無いこと、各ファイルが 400KB 以下、4 ファイルの合計が 371KB（485KB 以下）

### Task 2: テストを先に直す

**Files:**
- Modify: `tests/test_site.py`

- [x] **Step 1:** 定数を足す・直す
  - `BEAT = "works/04.html"`、`PAGES = [INDEX, DETAIL, TEAM, BEAT]`
  - `INDEX_LINKS` と `WORKS_ORDER` の `https://github.com/tairanobuhiko/outi-de-beat` を `works/04.html` に替える
  - `BEAT_TEXT`（「Works 04」「おうちでBEAT」「Home Rhythm Game」、開発環境の並び、「ソースコード」、非公開の一文、「2025年9月〜」「OUTLINE」「開発に至った経緯」、子どもたちの言葉、「主な機能」「開発で工夫したこと」、工夫の見出し4つ、「WORKS へ戻る」）
  - `BEAT_LINKS = ["../#works"]`
  - `ALT_TEXTS[BEAT]` に 3 つの写真の代替テキスト
- [x] **Step 2:** テストを足す
  - `test_beat_text`、`test_beat_links`（`TestCopy`）
  - `test_beat_title`: `<title>` が「おうちでBEAT（Home Rhythm Game）」
  - `test_private_repo_not_linked`: 全ページの `<a href>` に `github.com/tairanobuhiko/outi-de-beat` が無い
  - `test_beat_demo_video`: video が 1 つ、src `../images/work/04/play.mp4`、poster `../images/work/04/app-sp.jpg`、autoplay / muted / loop / playsinline / aria-label / width / height がある、figure の class に `demo--sp`、`<figcaption>` がある
  - `test_videos_have_no_audio`: `images/` の mp4 すべてで、`hdlr` の handler_type に `soun` が無く、`vide` がある
- [x] **Step 3:** `python3 -m unittest discover -s tests` を実行し、新しいテストが落ちることを確かめる

### Task 3: トップページのカードと詳細ページを作る

**Files:**
- Modify: `index.html`（Works 04 のカード）
- Create: `works/04.html`
- Modify: `css/style.css`（`.demo--sp { max-width: 320px; margin-inline: auto; }` を `.demo figcaption` の下に1行）
- Modify: `README.md`（フォルダの中身の表に `works/04.html` の行）

**Interfaces:**
- Consumes: Task 1 の 4 ファイル

- [x] **Step 1:** `index.html` のカードを、href `works/04.html`、`data-peek-img="images/work/04/app-pc.jpg"`、右下「詳細を見る<i>→</i>」にする。`target` と `rel` と `data-peek-label` と `data-peek-tone` は外す
- [x] **Step 2:** `works/03.html` を型に `works/04.html` を書く（並びは設計書のとおり。OUTLINE は `works/02.html` の `.outline` と `figure.demo` の形に `demo--sp` を足す）
- [x] **Step 3:** CSS と README を直す。`css/style.css:370` のオレンジの指定は、使う場所がなくなっても残す
- [x] **Step 4:** `python3 -m unittest discover -s tests -v` がすべて通ることを確かめる
- [x] **Step 5:** `python3 -m http.server` で開き、パソコンとスマホの幅で、カード、写真、動画、表の見た目を確かめる
- [x] **Step 6:** コミットの分け方と題名を書き添える（コミットはユーザーが行う）

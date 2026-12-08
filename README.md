# Muse Skills for AI Video Production

Two production skills for AI-assisted video making: a measured-parameter glow-text renderer for thumbnails, and a complete from-scratch workflow for building videos entirely from AI-generated footage, narration, and music.

AI動画制作のためのスキル2点を収録したリポジトリです。サムネイル用の発光文字レンダラーと、実写素材ゼロで動画を一から作る制作手順です。どちらも実際の動画制作で使われ、検証されてきた手順・数値を一般化して公開するものです。

## 収録スキル

### 1. glow-thumbnail-text — 発光文字サムネイル

動画サムネイルの「光る文字」を、実物のサムネイルから実測した数値パラメータと描画コード（Python / Pillow）で再現するスキルです。

- 銀・金・赤・青・ネオン青・逆光の6スタイル（塗り／発光色／フチ色のRGB値を全て収録）と、メタリックな金仕上げ「divine-gold」
- 発光は文字の輪郭に沿わせる3段ぼかし（0.05倍／0.11倍／0.24倍）の合成手順まで数値で規定
- 対応フォーマット: 長尺サムネイル（1920×1080）と縦型カバー（1080×1920）。レイアウト位置の数値も収録
- AI画像生成で文字ごと描く方式と違い、文字はフォントで描画するため誤字や崩れが出ません

向いている用途: ミステリー・都市伝説・ホラー系など、暗い画に強い発光文字を載せるサムネイル全般。

### 2. ai-video-from-scratch — AI動画ゼロ制作

実写素材を一切使わず、台本→場面設計→AI生成クリップ／静止画→TTSナレーション→自作BGM→字幕→編集→QAまでを一貫して行う制作手順書です。

- 場面ごとの画風統一、静止画を動かすスーパーサンプリング方式ズームなど、品質を決める工程を具体的な数値とともに記載
- TTSの言語混入を防ぐ「言語ゲート」（自動判定による全区間チェック）、ffmpeg の amix を避けるミックス方法など、実際に起きた事故への対策を含む
- 完成条件のQA項目（動画場面の過半数、カバーの縮小判読チェック等）まで含む

向いている題材: 都市伝説・オカルト・UMA・歴史上の出来事の再現など、実写が存在しない／撮れないもの。

## 導入方法

どちらのスキルも、フォルダ単位で導入します。

**方法A: フォルダをコピーする**

使いたいスキルのフォルダ（`glow-thumbnail-text/` または `ai-video-from-scratch/`）を、自分のClaudeが読み込むスキルフォルダへコピーしてください。

**方法B: 自分のClaudeに頼む**

自分のClaudeにこのリポジトリのURLを渡して、「このリポジトリのスキルを導入して」と頼めば、フォルダの配置まで任せられます。

## 動作に必要なもの

### glow-thumbnail-text

- Python と Pillow（レンダラー `scripts/glow_render.py` の実行に使用）
- フォント **Zen Old Mincho Black**（本リポジトリには同梱していません。別途用意し、スクリプト冒頭の `FONT` にパスを指定するか、環境変数 `GLOW_FONT` で指定してください。フォントの利用条件はフォント自体のライセンスに従います）

### ai-video-from-scratch

- 手順書（SKILL.md）です。実行には、AIの動画生成・画像生成機能、TTS、ffmpeg、numpy、字幕検証用の音声認識（faster-whisper等）が使える制作環境を前提としています。具体的な前提と手順は SKILL.md 内に記載しています。

## ライセンス

MITライセンスで公開します。詳細は [LICENSE](LICENSE) を参照してください。
（フォント等の外部素材は本ライセンスの対象外で、それぞれのライセンスに従います。）

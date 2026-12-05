# qwen4-35b-a3b-32-slops

**Qwen 4 35B-A3B** が構成・脚本・コーディング・演出・仕上げスクリプト生成を担当し、MOSS-Image / MiniMax H3 Turbo / [burn-inspector](https://github.com/yzrkbys/burn-inspector) と組み合わせて制作した **32本のクリエイティブ・スラッグ（Slop）作品集＋フィナーレ3分アニメ『三十分の灯』** のリポジトリです。

## オンラインギャラリー

[『くだらない技術博覧会。』を開く](https://rna4219.github.io/qwen4-35b-a3b-32-slops/)

全33作品をブラウザで閲覧できます。動画や3Dモデルは作品を開いたときに読み込みます。

### 公開版を手元で確認する

リポジトリ直下で、空の `_site` ディレクトリに公開用ファイルを生成し、HTTPで配信します。

```sh
python qwen4-showcase/.work/gallery.py --web-output _site
python -m http.server 8000 --directory _site
```

[http://localhost:8000/](http://localhost:8000/) を開きます。`main` への変更は GitHub Actions でビルドされ、GitHub Pages に反映されます。

## オフライン単体ギャラリー HTML

[`qwen4-showcase/index.html`](qwen4-showcase/index.html)（約 74 MB）は、全33件（作品01〜32＋フィナーレアニメ33）のアセット81点（HTML / MP4 / GLB / PNG / JPG）を `#asset-data` に埋め込んだ単体オフライン HTML です。ブラウザで開くだけで一覧・検索・カテゴリ絞り込み・3D/ゲーム実行・動画再生・GLB/画像保存が完結します。

## リポジトリ構成

- [`qwen4-showcase/`](qwen4-showcase/) — **『くだらない技術博覧会。』**（全32本 + 第33作『三十分の灯』）
  - [`index.html`](qwen4-showcase/index.html) — 単体オフラインギャラリー（33作品収録）
  - `01-pudding-post/` 〜 `32-desk-clock/` — Qwen4 生成による32本のミニゲーム・3Dスペースオペラ・GLBモデル・MOSSアート・実用時計アプリ
  - [`33-anime-sanjuppouno/`](qwen4-showcase/33-anime-sanjuppouno/) — 『三十分の灯』HTMLギャラリー収録版（`preview.jpg`, `film.mp4`）
  - [`.work/`](qwen4-showcase/.work/) — `generate.py`, `gallery.py`, `slots.json`, `qa_gallery.cjs`, 検証済レシート群
- [`qwen4-anime-finale/`](qwen4-anime-finale/) — **3分オリジナルアニメ『三十分の灯』**（全26カット / 4,420フレーム / 24fps / 184.17秒）
  - [`final.mp4`](qwen4-anime-finale/final.mp4) — MiniMax H3 Turbo（4-step）生成＋`burn-inspector` クレンジング＋`finish.py` 仕上げ済み本編
  - [`screenplay.json`](qwen4-anime-finale/screenplay.json) — Qwen4 執筆・連続性ロック済み脚本
  - [`storyboard.yaml`](qwen4-anime-finale/storyboard.yaml) / [`storyboard/storyboard.html`](qwen4-anime-finale/storyboard/storyboard.html) / [`previs.mp4`](qwen4-anime-finale/previs.mp4) — 動画コンテ＆プレビズ
  - [`clips/`](qwen4-anime-finale/clips/) — `burn-inspector` 適用済み26カットクリップ（`C001.mp4`〜`C026.mp4`）
  - [`.work/`](qwen4-anime-finale/.work/) — Qwen4 生成スクリプト（`author.py`, `draw_boards.py`, `finish.py`）、`burn-inspector-report.json`、`burn-evidence-C001.png`

## 収録作品一覧（全33本）

| # | フォルダ | タイトル | カテゴリ |
|---|---|---|---|
| 01 | `01-pudding-post` | プリン郵便、落下厳禁 | ゲーム |
| 02 | `02-mooncake-parking` | 月面の縦列駐車 | ゲーム |
| 03 | `03-umbrellas-traffic` | 傘の信号所 | ゲーム |
| 04 | `04-moth-lamp-heist` | 蛾の電気泥棒 | ゲーム |
| 05 | `05-conveyor-sushi-mayor` | 潮止まりの回転寿司街 | ゲーム |
| 06 | `06-soapbox-downhill` | 石けん下り坂選手権 | ゲーム |
| 07 | `07-teacup-tug` | 茶碗潜航、潮を読む | ゲーム |
| 08 | `08-pelican-bicycle` | ペリカン、海岸線を走る | 短編映像 |
| 09 | `09-laundry-moon` | 月面洗濯予報 | 短編映像 |
| 10 | `10-elevator-revenge` | 地下二階の逆襲 | 短編映像 |
| 11 | `11-tea-particle-ad` | 湯気検査機 980円 | 短編映像 |
| 12 | `12-opera-01` | 針穴艦隊 01｜請求書が来る | 3D宇宙オペラ |
| 13 | `13-opera-02` | 針穴艦隊 02｜封筒をすり抜けろ | 3D宇宙オペラ |
| 14 | `14-opera-03` | 針穴艦隊 03｜既読の砲塔 | 3D宇宙オペラ |
| 15 | `15-opera-04` | 針穴艦隊 04｜差出人不明 | 3D宇宙オペラ |
| 16 | `16-opera-05` | 針穴艦隊 05｜料金別納 | 3D宇宙オペラ |
| 17 | `17-teapot-courier` | 真鍮の茶瓶郵便船 | 3Dモデル |
| 18 | `18-bureaucrat-mech` | 歩く公印ロボ | 3Dモデル |
| 19 | `19-isopod-kiosk` | ダイオウグソクムシのキオスク | 3Dモデル |
| 20 | `20-moon-vending` | 重力つき自販機 | 3Dモデル |
| 21 | `21-voxel-harbor` | ボクセル港の朝便 | 3Dモデル |
| 22 | `22-moss-desk-manual` | 宇宙事務員の机 | 2D・お絵描き |
| 23 | `23-moss-goldfish-night` | 夜勤の金魚駅員 | 2D・お絵描き |
| 24 | `24-moss-moon-laundry` | 月面の取り込み忘れ | 2D・お絵描き |
| 25 | `25-moss-helmet-stall` | ヘルメット屋台の断面 | 2D・お絵描き |
| 26 | `26-crayon-ocean` | クレヨン潮汐観測所 | 2D・お絵描き |
| 27 | `27-demo-spoon-flight` | 空飛ぶスプーン工学 | デモ映像 |
| 28 | `28-demo-rubber-nebula` | 輪ゴム銀河風洞 | デモ映像 |
| 29 | `29-demo-paper-computer` | 紙でできた宇宙コンピュータ | デモ映像 |
| 30 | `30-demo-orbit-invoice` | 宇宙経費、精算します | デモ映像 |
| 31 | `31-cachtice-pyramid-himeji` | チェイテピラミッド姫路城｜聖夜の三層城 | 3Dモデル |
| 32 | `32-desk-clock` | 卓上時計 | 実用アプリ |
| 33 | `33-anime-sanjuppouno` | 三十分の灯（3分アニメ） | 短編映像（フィナーレ） |

## 制作環境と検証

- **LLM 制作担当**: Qwen 4 35B-A3B（Modal `Qwen/Qwen4-35B-A3B-FP8` / DGX Spark `Qwen4-35B-A3B`）
- **アニメ映像生成**: ComfyUI MiniMax H3 FL2VA Turbo（4 steps / 24fps）
- **AI焼付き・縞ノイズ検査/低減**: [`burn-inspector`](https://github.com/yzrkbys/burn-inspector)（全26カット 78サンプル平均 `chromaStd: 1.277 → 0.789`, `stripeScore: 0.630 → 0.249`）
- **ギャラリー単体動作検証**: `node qwen4-showcase/.work/qa_gallery.cjs 33`（81点埋め込み一致・オフライン全項目動作確認）

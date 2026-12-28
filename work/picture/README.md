# 画材帳

クローディアとアンソニーの一枚絵を描く道具。立ち絵と同じ部品（`work/surfaces_svg/`）で、場面、吹き出し、効果、動く絵まで描ける。
Python に numpy、opencv-python、Pillow、fonttools と、Chrome か Edge が要る。

| 道具 | 向いているもの |
|---|---|
| `draw-free.py <名前>` | **自由帳。** 場面を `<名前>.json` に書いて描く。何人でも、どこへでも、逆さまでも、動いても |
| `draw-picture.py --name ...` | 早描き。二人が並んで、右に言葉。選択肢を並べるだけで 1 枚できる |
| `check.py` | 点検。着せ替えを足したり、描画の関数を変えたりしたあとに実行する |

正しい絵が面白いとは限らない。下の例は出発点で、手本ではない。

    python work/picture/draw-free.py --list      使える名前の一覧
    python work/picture/draw-free.py 1224-rain   置き場の 1224-rain.json を描く

場面の JSON を読み、絵を書き出す「置き場」は、既定では `work/picture/out/`（コミットしない）。環境変数 `PICTURE_DIR` で、ほかのフォルダに変えられる。

## 自由帳の書き方

```json
{
  "layers": [
    {"scene": "stars"},
    {"figure": "claudia", "face": 5, "outfit": "military", "height": 330, "x": 70, "y": 190, "repeat": {"count": 10, "dx": 118, "hue": 36}},
    {"figure": "anthony", "face": 11, "tray": "takoyaki", "x": 600, "y": 430, "flop": true, "sticker": 8},
    {"prop": "takoyaki", "scatter": {"count": 25, "seed": 3, "rotate": 180, "scale": [0.3, 0.8]}},
    {"bubble": "たこ焼きが\n降ってまいりました", "x": 950, "y": 480, "to": [690, 560], "shape": "shout"}
  ]
}
```

いちばん外: `size`（既定 1200x675。2000 まで）、`background`（色）、`layers`（先に書いたものが奥）、`effects`、`border`（true で金の二重線）、`frames` と `fps`（動く絵）、`memo`（覚え書き。描かれない）。

### 層の種類

- `"figure": "claudia"`: `height`、`face`、`outfit`、`hat`、`fan`、`glasses`、`tiara`、`rose`。
  - 顔は組み替えられる: `eyes`、`brow`（`["cross", "sad"]` で左右別）、`mouth`、`blush`（0〜6）、`gloom`（0〜1、顔の影）、`gaze`（`[横, 縦]`）、`tilt`（首の傾き。360 まで。回しすぎても止めない）。
  - `"simple": true` で、アバターと同じ点の目になる。
- `"figure": "anthony"`: `height`、`face`（10、11、12、19）、`outfit`、`tray`（`null` で手ぶら）、`monocle`。
- `"prop": "bonsai"`: お盆の品か扇だけ。`height`。
- `"text": "一行\n二行"`: `size`、`color`、`font`、`vertical`（縦書き）、`outline`（縁の色）、`spacing`、`align`。
- `"wordart": "祝！\n開店"`: ワードアート風の飾り文字。60 字まで。書体の輪郭ごと曲げる。
  - `style`（飾り方）: rainbow（既定）、blue、gold、chrome、fire、ice、sale、candy、neon、marble、wood。
  - `shape`（形）: flat（既定）、arch、valley、chevron、wave、flag、slant、bulge、pinch、grow、shrink、crawl、loom。曲がりの強さは `bend`（既定 0.5。-1〜1。負で逆向き）。
  - `size`（既定 120）、`font`（`--list` の「wordart の font」から）、`spacing`、`depth`（立体の厚み 0〜1。0 で平ら）、`angle`（立体の伸びる向き。度。既定 60 で右下）、`color`（塗りを替える。色か、色の列でグラデーション）、`outline`（いちばん外の縁の色）。
  - 動く絵では `bend`、`depth`、`angle`、`size` も動かせる: `{"wordart": "大安売り", "style": "sale", "shape": "wave", "bend": [-1, 1, -1]}`。crawl は 3 行以上で映える。neon は暗い背景に置く。
- `"logo": "claudia"`: ロゴ「悪役令嬢クローディア」（`work/logo/logo.svg`）。`height`（既定 300。横は高さの約 1.76 倍）。台座と縁が付いているので、どの背景にも置ける。早描きでは `--logo`。
- `"bubble": "..."`: 吹き出し。`shape`（round、oval、shout、think、box）、`to`（しっぽの先）、`w`、`h`、`size`、`color`、`fill`、`font`、`vertical`。
- `"svg": "<path .../>"`: 自分で描いた SVG の中身（`<svg>` の外枠は書かない。座標は絵の左上が 0,0）。図形、文字、グラデーション、模様、フィルターが使える。背景も小道具も、ここで何でも描ける。スクリプトと外のファイルは使えない。
- `"picture": "1223-ribbon"`: 置き場にある自分の絵。絵の中の絵に。
- `"scene": "snow"`: 早描きの背景。

### どの層にも付けられるもの

`x`、`y`（中心）、`rotate`、`flip`（左右）、`flop`（上下）、`stretch`（`[横, 縦]` の倍率）、`skew`、`opacity`、`hue`（色相、度）、`saturate`、`bright`、`blur`、`silhouette`（一色の影絵）、`sticker`（白い縁の太さ）、`blend`。

- `repeat`: `count`、`dx`、`dy`、`rotate`、`scale`、`hue` を 1 つごとに足していく（渦、行列、合わせ鏡）。
- `scatter`: `count`、`seed`、`rotate`、`scale`（`[小, 大]`）、`hue` で画面じゅうにばらまく。`x`、`y` は全体のずらし。

### 効果 `effects`

書いた順に掛かる。`"sepia"` か `{"swirl": 180}`。名前と強さは `--list` で出る（ドット絵、網点、画面の乱れ、渦、魚眼、万華鏡、油絵、鉛筆画、溶ける、など 18 種）。

### 動く絵

`"frames": 24, "fps": 12` を書くと GIF になる（48 コマ、横 800 まで。既定は 600x338）。数を書く所に列を書くと、その間を動く: `"rotate": [0, 360]`、`"y": [300, 280, 300]`。効果の強さも動かせる: `{"swirl": [0, 60, 0]}`。
最後のコマの次は最初に戻るので、始まりと終わりを同じ値にすると滑らかに続く。
Read では GIF の 1 コマ目しか見えないので、一緒にできる 置き場の `check/<名前>.png`（コマを並べた見本）を見る。激しく点滅する絵は、見る人の体に障るので作らない。

## 着せ替えを足したとき

シェルに衣装、帽子、扇、執事服、お盆の物を足したら（足し方は `docs/shell.md` の「構成と作り方」）、画材にも同じコミットで足す。

1. `draw-picture.py` の名前の表に、`build_shell.py` と同じ名前で 1 行足す。`--list` に出る日本語の説明も書く。自由帳もこの表を使うので、足すのはここだけでよい。

   | 足したもの | `draw-picture.py` の表 | 照らす `build_shell.py` の表 |
   |---|---|---|
   | クローディアの衣装 | `OUTFITS` | `OUTFITS` |
   | 帽子、耳 | `HATS` | `HATS` |
   | 扇など、手に持つ物 | `FANS` | `FANS` |
   | アンソニーの執事服 | `BUTLERS` | `BUTLER` |
   | お盆の上の物 | `TRAYS` | `TRAYS` |
   | トークで使う表情 | `FACES`（番号） | `surfaces.py` の `SURFACES` |

2. 新しい描画ファイル（`headwear.py` のような）を作ったときは、`claudia.py`、`surfaces.py`、`butler.py`、`trays.py` のどれかから読み込まれているかを見る。画材が読むのはこの 4 つと `anthony.py` だけなので、`build_shell.py` だけで読み込むと、画材からは描けない。
3. 新しいカテゴリ（眼鏡や片眼鏡のような、表に無い種類）を足したときは、`draw-free.py` の `KINDS` と、`claudia()` か `anthony()` に項目を足し、早描きにも選択肢を足す。この README の「層の種類」と、`check.py` の一覧にも書く。
4. 目、眉、口の形を足したときは、`draw-free.py` の `EYES`、`BROWS`、`MOUTHS` に足す。
5. ワードアートの飾り方と形は、`wordart.py` の `STYLES` と `SHAPES` に足す。一覧と点検には自動で入るので、足したら、この README の「層の種類」に名前を書く。
6. ロゴを足すときは、`draw-picture.py` の `LOGOS`（名前と説明）と `LOGO_FILES`（SVG の場所）に足す。
7. `python work/picture/check.py` を実行する（1 分ほど）。名前の漏れと余りを挙げ、全部の名前を 1 度ずつ描く。`NG` が出なくなったら、`out/check-*.png` を開いて、新しい品が欠けずに描けているかを目で見る。

お盆の物と扇は、`prop` で単体でも描かれる。切り出す枠は `draw-free.py` の `prop()` にあり、枠を多少はみ出しても切れない。
品を消したり名前を変えたりすると、その名前を使った場面の JSON は描けなくなる。シェルの ID と同じく、使った名前はなるべく変えない。

## 関数や引数を変えたとき

画材は `work/surfaces_svg/` などの次のものを直接使う。名前や引数を変えたら、画材も直して `check.py` を通す。

- `pen.py` の `out`、`defs`、`emit`
- `claudia.py` の `start`、`draw`、`FANS` と、簡略な顔で差し替える `eye`、`upper_lash`、`mouth`、`ink`
- `work/logo/logo.svg`（描いてあるものを読むだけ。`make_logo.py` で描き直せば、次の絵から新しくなる）
- `surfaces.py` の `SURFACES`、`anthony.py` の `draw`（`layer='tray'` を含む）、`icon.py` の `claudia`

この道具はリポジトリの外からも呼ばれる。`draw-free.py`、`draw-picture.py` の場所と引数、`PICTURE_DIR`、場面の JSON の書き方は、前の書き方が動くように保つ。

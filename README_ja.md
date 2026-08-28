# Maya PCG Catalogue

[English](README.md)

Maya 向けプロシージャル生成ツールの [Carton](https://github.com/cignoir/carton)
カタログです。一度購読すれば、下記のツールがすべて Carton に並び、そのまま
インストール・更新できます。

## 購読する

Maya で Carton を開き、**設定 → カタログ → 追加 → カタログ →
リモートカタログ URL** を選んで、次の URL を貼り付けます:

```
https://raw.githubusercontent.com/cignoir/maya-pcg-catalogue/main/catalogue.json
```

Carton がカタログを読み、パッケージ一覧を表示します。更新も同じ経路で、
リフレッシュ時にインストール済みバージョンとカタログを突き合わせます。

Carton 自体をまだ入れていない場合は
[クイックスタート](https://github.com/cignoir/carton/blob/main/README_ja.md#クイックスタート)
を参照してください。

## 収録パッケージ

| パッケージ | ツール | 内容 |
| --- | --- | --- |
| `cignoir/kumimono_gen` | ⛩️ Kumimono Gen | 寺社建築の斗栱（組物）を生成。舟肘木から三手先まで7形式に対応し、尾垂木・実肘木・丸桁・支輪・中備・柱・頭貫まで通しで作る。寸法は木割で一括。 |
| `cignoir/lotus_gen` | 🪷 Lotus Gen | 蓮を生成して蓮池としてばら撒く。咲き具合スライダひとつでつぼみから散り際まで連続変化。密度・群れ・株の内訳をパラメータで決め、同じ株はインスタンス配置でシーンは軽いまま。 |
| `cignoir/rankan_gen` | 🏮 Rankan Gen | 橋の欄干（高欄）を生成。擬宝珠高欄・組高欄・縦格子・横桟・洋風バラスター・パネル・手すりのみの7種に対応し、太鼓橋の反りにも沿わせられる。 |
| `cignoir/roof_gen` | 🏯 Roof Gen | 選択した面に世界各国の屋根瓦を敷き詰める。行数・列数・厚み・重なりを GUI で調整でき、棟パーツも生成できる。 |
| `cignoir/stairs_gen` | 🪜 Stairs Gen | 階段を生成。段数・踏面・蹴上・鼻出しを側面プレビューで確認しながら詰められる。蹴上形状4種・側面桁・欄干に対応。 |

5本とも Maya 2024〜2027 対応、`python_package` 型で `show()` から起動し、
UV は実寸基準で解析展開済みです。

## カタログの構成

各パッケージは **embedded** origin です。つまり、このリポジトリ自身が
`catalogue.json` の隣で zip を host しています。

```
maya-pcg-catalogue/
├── catalogue.json                                  # インデックス (schema 5.0)
├── packages/{namespace}/{name}/{version}/*.zip     # アーティファクト
└── tools/                                          # メンテナンス用スクリプト
```

`catalogue.json` は各アーティファクトの `sha256` と `size_bytes` を持ち、
Carton はダウンロード時に両方を検証します。zip が差し替えられていれば、
実行される前にインストールが失敗します。

## メンテナンス

ツールの新バージョンを公開するのは、カタログのルートから2コマンドです
（`pip install carton-maya` が前提）:

```sh
pip install -U carton-maya
python tools/publish.py ../maya-roof-gen     # HEAD を pack してエントリを書く
python tools/verify.py                       # 書かれた内容を再ハッシュして照合
```

`tools/publish.py` は `git archive` でツールリポジトリのコミット済みツリーを
取り出し、Carton 自身の publisher に渡します。したがって zip もカタログの
エントリも、Carton の UI から publish したものと同一です。バージョンはツール側の
コミット済み `package.json` が正なので、先にそちらを上げて commit して
ください（既存バージョンへの上書き publish は拒否されます）。

あとは新しい zip と `catalogue.json` を一緒に commit して push します。
push のたびに CI が `carton-maya catalogue check` と `tools/verify.py` を
走らせるので、実体を欠いた／古いハッシュのカタログが購読者に届くことは
ありません。

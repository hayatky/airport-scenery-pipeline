# ROMY 管制塔の比較基準

以下は v0.1.0 のリファレンス設計値です。現地実測値ではありません。[spec.json](spec.json) に全オブジェクトの名前、所属、採否、メッシュ別の頂点数と三角形数、使用材質、境界を記録しました。

## 集計範囲

Blender 5.3.1 でコレクション 50 と 54 の全 27 オブジェクトを確認しました。評価後のメッシュを loop triangles で数え、頂点は UV・法線分割前、材質は採用面が使う名前の集合で数えています。

- 50 の Tower shaft、Tower gallery、Cab interior • schematic、Cab ceiling and furnishing、Roof instruments、Operations gallery / seams の塔側と、54 の Task chairs and displays を採用しました。
- East compound、付属事務所の外装・内装・文字、Paved yard / tower side、Beacon mast とその付属部品、Luminaire.255〜263 を除外しました。
- [ancillary.py](../../src/ancillary.py) の tower_trim は離れたマストと塔の部品を Operations gallery / seams にまとめています。ワールド X が −37 m より大きい側の 1,840 頂点・2,952 三角形を採用し、残る 648 頂点・1,068 三角形を除外しました。境界をまたぐ三角形はありません。このため両リストに同名の項目が一つあります。

**塔単体は 25,224 三角形、15,504 頂点、21 材質**です。除外分 53,604 三角形と合わせると全体の 78,828 三角形に一致します。ワールド座標での境界は最小 (−26.88705, −403.38705, 0)、最大 (−13.11295, −389.61295, 31.55) m です。

## 設計寸法と次工程

[service.py](../../src/service.py) の中心 (128, 8.5) m にグループ移動 (−148, −405) m を加えた (−20, −396.5, 0) m を新モデルの原点にします。塔身は 9.0 × 9.8 × 20.7 m。水平帯下端の高さは 4.26、8.37、12.65、16.92、20.22 m、厚さは 0.22 m です。地面から順に帯下端の間隔は 4.26、4.11、4.28、4.27、3.30 m です。各階の床高はコードから確定できません。

キャブは初角 15°、30° 間隔の 12 分割で、下端は Z 22.98 m・半径 5.51 m、上端は Z 26.16 m・半径 6.22 m。回廊は Z 21.63 m・半径 6.96 m、キャブ床上面は Z 22.95 m、卓は 10 組です。屋根上端は 27.54 m、中央マスト上端は 31.55 m です。

外壁だけで 2 × (9 + 9.8) × 20.7 = 778.32 m² あります。2K 画像の半分を反復壁・枠・手すりの共有領域、半分をキャブ固有部のアトラスとする案から始めます。後者は 128 px/m で余白を除く前に最大 128 m² です。

## 再計測

リポジトリ直下で次を実行すると spec.json を更新します。寸法はコードから転記した定数です。比較対象を変更する場合は定数、対象名、分割位置も再確認してください。

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -Y airports/ROMY/model/ROMY.blend --python-exit-code 1 -P airports/ROMY/scenery/tower/extract.py
```

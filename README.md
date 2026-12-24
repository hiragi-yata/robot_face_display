# robot_face_display

![test](https://github.com/hiragi-yata/robot_face_display/actions/workflows/test.yml/badge.svg)

ターミナル上にロボットの顔を表示するROS 2パッケージです。バッテリー残量、障害物までの距離、および速度コマンドに応じて、その表情が変化する。

## 使い方

### 顔を表示する

以下のコマンドで起動することができる。

```
$ ros2 run robot_face_display face
```

起動すると、画像のような緑のニコニコ顔（happy）が表示され、時々瞬きをする。
速度指令が10秒来ないと、灰色のたいくつ顔（bored）になる。
`Ctrl + C` で止まる。

![ニコニコ顔](images/face_happy.png)

![退屈な顔](images/face_bored.png)

launch ファイルを使って、以下のコマンドで起動することもできる。

```
$ ros2 launch robot_face_display face.launch.py
```

起動すると、画像のように行の先頭に`[face-1]`が付いて表示される。

![launchファイルを使った顔の表示例](images/face_happy_launch.png)

### 値を送る

別の端末で値を送ると、表情が変わる。

#### バッテリー残量

バッテリー残量（0~100%）を送ることができ、コマンドの`data:` の後ろの数字が残量である。

以下のコマンドはバッテリー残量を10%にする。

```
$ ros2 topic pub --once /battery std_msgs/msg/Float32 "data: 10.0"
```

バッテリー残量を20%未満にすると、以下の画像のように青色の眠そうな顔（sleepy）になる。

![眠そうな顔](images/face_sleepy.png)

以下のコマンドはバッテリー残量を80%にする。20%以上になるので元の顔に戻る。

```
$ ros2 topic pub --once /battery std_msgs/msg/Float32 "data: 80.0"
```


#### 速度指令

前に進む速度指令を送ることができ、コマンドの`x: `の後ろの数字が速度である。
速さが0.3m/s以上変わったとき、2秒間以下の画像のような驚いた顔（surprised）になったあと、わくわく顔（excited）になる。

![驚いた顔](images/face_surprised.png)

![わくわく顔](images/face_excited.png)

以下のコマンドは速度を0.5m/sにする。

```
$ ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}}"
```

また、その場で回転する指令を出すことができ、コマンドの`linear: {x: }`の部分を`angular: {z: }`に変えると回転することができる。コマンドの`z: `の後ろの数字が回転速度である。
以下のコマンドはその場で1.0rad/sで回転する。

```
$ ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{angular: {z: 1.0}}"
```

以下のコマンドは速度を0にする。

```
$ ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}}"
```

#### 障害物までの距離

障害物までの距離を送ることができ、コマンドの`data:` の後ろの数字が距離である。
距離が0.3m未満になると、以下の画像のような怖がった顔（scared）になる。

![怖がった顔](images/face_scared.png)

以下のコマンドは距離を0.1mにする。

```
$ ros2 topic pub --once /obstacle_distance std_msgs/msg/Float32 "data: 0.1"
```

以下のコマンドは距離を2mにする。0.3m以上になるため元の顔に戻る。

```
$ ros2 topic pub --once /obstacle_distance std_msgs/msg/Float32 "data: 2.0"
```

#### 今の感情を確かめる

以下のコマンドで、今の感情を確認できる。

```
$ ros2 topic echo /emotion
data: sleepy
---
```

感情は、変わったときにだけ表示される。


### セリフを言わせる

以下のコマンドでセリフを言わせることができる。
3つのセリフからランダムに1つ選ばれ、吹き出しに1文字ずつ表示されて口が動き、3秒後に消える。

```
$ ros2 service call /talk std_srvs/srv/Trigger
```

![しゃべってる顔](images/face_talk.png)

### パラメータを変える

起動するときに `-p パラメータ名:=値` を付けると、パラメータを変えることができる。
以下のコマンドは、眠そうな顔になる電池の残量を20%から50%に変えて起動する。

```
$ ros2 run robot_face_display face --ros-args -p low_battery_threshold:=50.0
```

このとき、電池の残量が50% 未満になると眠そうな顔になる。
値は小数で書く必要がある。整数で書くと、エラーになって起動しない。
パラメータの一覧は「ノード」の節に書いてある。


## ノード

### face

このノードはバッテリー残量、障害物までの距離、速度指令を受け取って感情を決め、その感情に合わせた色の顔を端末に表示する。
決めた感情は `emotion` トピックに出し、`talk` サービスを呼ぶとセリフを言う。

#### サブスクライブするトピック

| トピック名 | 型 | 内容 |
|---|---|---|
| `battery` | `std_msgs/msg/Float32` | バッテリー残量、単位は%、0~100 |
| `obstacle_distance` | `std_msgs/msg/Float32` | 障害物までの距離、単位はm |
| `cmd_vel` | `geometry_msgs/msg/Twist` | 速度指令、使うのは`linear.x`（前後の速さ、m/s）と`angular.z`（回転の速さ、rad/s） |

#### パブリッシュするトピック

| トピック名 | 型 | 内容 |
|---|---|---|
| `emotion` | `std_msgs/msg/String` | 今の感情の名前（`happy`、`sleepy`、`scared`、`surprised`、`excited`、`bored` のどれか）。感情が変わったときだけ出す |

#### サービス

| サービス名 | 型 | 内容 |
|---|---|---|
| `talk` | `std_srvs/srv/Trigger` |`phrases`の中からランダムに1つ選び、吹き出しに表示する。返事の`message`に選んだセリフが入る |

#### パラメータ

| パラメータ名 | 初期値 | 内容 |
|---|---|---|
| `obstacle_threshold` | `0.3` | この距離（m）より近いと`scared`。0以下ならエラーで終了 |
| `low_battery_threshold` | `20.0` | この残量（%）より少ないと`sleepy`。0~100の範囲外ならエラーで終了 |
| `surprise_threshold` | `0.3` | 前後の速さがこれ（m/s）以上変わると`surprised`。0以下ならエラーで終了 |
| `bored_timeout` | `10.0` | 速度指令がこの秒数来ないと`bored`。0以下ならエラーで終了 |
| `phrases` | `['こんにちは！', 'よろしくね！', '今日もがんばろう！']` | `talk` で言うセリフの候補。空ならエラーで終了 |

#### 感情の決まり方

以下の表の上から順に条件を調べ、最初に当てはまった感情になる。

| 優先 | 感情 | 条件 |
|---|---|---|
| 1 | `scared` | 障害物までの距離が `obstacle_threshold` 未満 |
| 2 | `surprised` | 前後の速さが `surprise_threshold` 以上変わってから2秒以内 |
| 3 | `sleepy` | バッテリー残量が `low_battery_threshold` 未満 |
| 4 | `excited` | 前後の速さか回転の速さが0でない |
| 5 | `happy` | セリフを話している |
| 6 | `bored` | 速度指令が `bored_timeout` 秒以上来ていない |
| 7 | `happy` | それ以外 |

範囲外の値などは、警告を出して無視する。

## 必要なソフトウェア

ROS 2 以外に追加で必要なソフトウェアはない。

## テスト環境

- Ubuntu 24.04
- ROS 2 Jazzy

## ライセンス

- このソフトウェアパッケージは、3条項BSDライセンスの下、再頒布および使用が許可される。
- © 2026 Shuya Yata

## 謝辞

- 本リポジトリのコード、テスト、および設定ファイルの作成にあたり、下記の講義資料（CC BY-SA 4.0 by Taro Suzuki）を参考にした。
  - https://github.com/tarolab-cit/lectures/tree/main/robosys2026

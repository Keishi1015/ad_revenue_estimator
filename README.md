# ad_revenue_estimator

[![test](https://github.com/Keishi1015/ad_revenue_estimator/actions/workflows/test.yml/badge.svg)](https://github.com/Keishi1015/ad_revenue_estimator/actions/workflows/test.yml)

## 概要

アプリやゲームの同時利用人数をもとに、広告収益をリアルタイムで推定するROS 2パッケージです。

広告単価と広告表示頻度から累計広告収益を計算し、直近60秒間の平均収益をもとに24時間分の収益を予測します。

## ノード

- `revenue_estimator`
  - 利用人数を受信し、累計広告収益と予測広告収益を1秒ごとに配信します。

### サブスクライブするトピック

| トピック名 | メッセージ型 | 内容 |
| --- | --- | --- |
| `/active_users` | `std_msgs/msg/Int32` | 現在の同時利用人数 |

### パブリッシュするトピック

| トピック名 | メッセージ型 | 内容 |
| --- | --- | --- |
| `/ad_revenue` | `std_msgs/msg/Float64` | 起動後の累計広告収益（円） |
| `/revenue_forecast` | `std_msgs/msg/Float64` | 24時間分の予測広告収益（円） |

### 計算方法

1秒あたりの広告収益は、以下の式で計算します。

```
1秒あたりの収益 = 利用人数 × 広告表示頻度 / 60 × eCPM / 1000
```

計算した収益を1秒ごとに加算し、累計広告収益として配信します。

24時間分の予測広告収益は、以下の式で計算します。

```
予測広告収益 = 直近60秒間の1秒あたりの平均収益 × 86400
```

起動から60秒未満の場合は、その時点までに蓄積された収益データの平均を使用します。

## パラメータ

| パラメータ名 | 型 | 初期値 | 説明 |
| --- | --- | --- | --- |
| `ecpm` | Double | 300.0 | 広告1000回表示あたりの収益（円） |
| `ads_per_minute` | Double | 1.0 | 1人あたりの1分間の広告表示回数 |

- パラメータは起動時に指定します。
- パラメータの値は整数ではなく、小数で指定してください。
- 負の値が指定された場合は、エラーログを出力し、計算には初期値を使用します。
- 初期値は動作確認用の設定値であり、実際の広告単価を示すものではありません。

## 使用方法

パッケージをビルド済みのROS 2ワークスペースで使用します。

### ノードの起動

端末1で以下のコマンドを実行します。

```bash
$ ros2 run ad_revenue_estimator revenue_estimator
```

### 利用人数の送信

端末2で以下のコマンドを実行します。

```bash
$ ros2 topic pub --once /active_users std_msgs/msg/Int32 "{data: 60}"
```

### 累計広告収益の確認

端末3で以下のコマンドを実行します。

```bash
$ ros2 topic echo /ad_revenue
```

出力例：

```
data: 0.3
---
data: 0.6
---
data: 0.8999999999999999
---
```

初期設定で利用人数が60人の場合、累計広告収益は1秒ごとに0.3円ずつ増加します。

### 予測広告収益の確認

別の端末で以下のコマンドを実行します。

```bash
$ ros2 topic echo /revenue_forecast
```

利用人数が60人の状態で60秒以上経過すると、予測広告収益は約25920円になります。

### パラメータの変更

広告単価を600円に変更して起動する場合は、以下のコマンドを実行します。

```bash
$ ros2 run ad_revenue_estimator revenue_estimator --ros-args -p ecpm:=600.0
```

この場合、利用人数が60人であれば、累計広告収益は1秒ごとに0.6円ずつ増加します。

### 注意事項

- 新しい利用人数を受信するまでは、直前に受信した人数を使用します。
- 負の利用人数を受信した場合は、警告ログを出力し、その値を無視します。
- ノードを再起動すると累計広告収益はリセットされます。
- 算出される収益は設定値に基づく推定値であり、実際の広告収益とは異なる場合があります。

## 動作環境

- Ubuntu 24.04
- ROS 2 Jazzy
- Python 3

ROS 2標準の `rclpy` と `std_msgs` を使用します。
ノードの実行に追加の外部Pythonライブラリは必要ありません。

## ライセンス・著作権

- 本パッケージのオリジナルコードはBSD-3-Clauseライセンスで公開されています。
- 詳細は[LICENSE](LICENSE)を参照してください。
- `test/test_copyright.py`、`test/test_flake8.py`、`test/test_pep257.py` は、`ros2 pkg create` によって生成されたOpen Source Robotics Foundation, Inc.のコードです。
- これらのファイルにはApache License 2.0が適用されます。詳細は[LICENSE-APACHE](LICENSE-APACHE)を参照してください。

© 2026 KEISHI YONEZAWA

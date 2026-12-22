#!/bin/bash
# SPDX-FileCopyrightText: 2026 KEISHI YONEZAWA
# SPDX-License-Identifier: BSD-3-Clause

set -e

cd "$(dirname "$0")/../../.."

colcon build --packages-select ad_revenue_estimator
source install/setup.bash

export ROS_DOMAIN_ID=77

LOG_DIR=$(mktemp -d)

setsid ros2 run ad_revenue_estimator revenue_estimator \
    > "$LOG_DIR/node.log" 2>&1 &

NODE_PID=$!

cleanup() {
    kill -- "-$NODE_PID" 2>/dev/null || true
    wait "$NODE_PID" 2>/dev/null || true
}

trap cleanup EXIT

sleep 3

# 人数を送る前の収益を確認
timeout 15s ros2 topic echo --once /ad_revenue \
    std_msgs/msg/Float64 > "$LOG_DIR/initial.txt"

grep -q '^data: 0.0$' "$LOG_DIR/initial.txt"

# 利用人数60人を送信
timeout 15s ros2 topic pub --once /active_users \
    std_msgs/msg/Int32 "{data: 60}"

# 数秒間の収益を記録
PYTHONUNBUFFERED=1 timeout 7s \
    ros2 topic echo /ad_revenue \
    > "$LOG_DIR/revenue.txt" || [ "$?" -eq 124 ]

# 収益の増加量を検証
python3 - "$LOG_DIR/revenue.txt" <<'PY'
import math
import sys

with open(sys.argv[1]) as file:
    values = [
        float(line.split(':')[1])
        for line in file
        if line.startswith('data:')
    ]

assert len(values) >= 2, '受信データが不足しています'
assert values[-1] > 0, '収益が増加していません'

for before, after in zip(values, values[1:]):
    assert math.isclose(
        after - before, 0.3, abs_tol=0.000001
    ), '収益の増加量が正しくありません'

print('収益計算テスト成功')
PY

# 予測収益を確認
timeout 15s ros2 topic echo --once /revenue_forecast \
    std_msgs/msg/Float64 > "$LOG_DIR/forecast.txt"

python3 - "$LOG_DIR/forecast.txt" <<'PY'
import math
import sys

with open(sys.argv[1]) as file:
    for line in file:
        if line.startswith('data:'):
            value = float(line.split(':')[1])
            break
    else:
        raise AssertionError('予測収益を受信できませんでした')

assert math.isfinite(value) and value > 0, '予測収益が無効です'

print('予測収益テスト成功')
PY

# 異常値を送信
timeout 15s ros2 topic pub --once /active_users \
    std_msgs/msg/Int32 "{data: -5}"

sleep 2

grep -q "無効な利用人数" "$LOG_DIR/node.log"

echo "すべてのテストに成功しました"
exit 0

# =========================
# エンコーダ入力ピン
# =========================

ENC_R = DigitalPin.P2   # 右タイヤ側エンコーダ
ENC_L = DigitalPin.P8   # 左タイヤ側エンコーダ

# =========================
# LED表示位置
# =========================

X_R = 0   # 右タイヤ側の表示列
X_L = 4   # 左タイヤ側の表示列

# =========================
# カウント変数
# =========================

count_r = 0
count_l = 0

# =========================
# 入力設定
# =========================
# エンコーダ信号に合わせて PULL_UP / PULL_DOWN を変更してください

pins.set_pull(ENC_R, PinPullMode.PULL_UP)
pins.set_pull(ENC_L, PinPullMode.PULL_UP)

# =========================
# LED棒グラフ表示関数
# =========================

def clear_column(x):
    for y in range(5):
        led.unplot(x, y)

def show_bar(x, height):
    # height: 1〜5
    clear_column(x)

    # micro:bitのY座標は
    # y=0 が上、y=4 が下
    # そのため下から上に点灯させる
    for i in range(height):
        y = 4 - i
        led.plot(x, y)

def pulse_to_height(count):
    # count = 1,2,3,4,5,6,...
    # height = 1,2,3,4,5,1,...
    return count % 5 + 1

def update_led_display():
    height_r = pulse_to_height(count_r)
    height_l = pulse_to_height(count_l)

    show_bar(X_R, height_r)
    show_bar(X_L, height_l)

# =========================
# エンコーダ割り込み
# =========================

def on_pulsed_r():
    global count_r
    count_r += 1

def on_pulsed_l():
    global count_l
    count_l += 1

# エンコーダ信号がLOWになった瞬間を数える
# 反応しない場合は PulseValue.HIGH に変更してください

pins.on_pulsed(ENC_R, PulseValue.LOW, on_pulsed_r)
pins.on_pulsed(ENC_L, PulseValue.LOW, on_pulsed_l)

# =========================
# メインループ
# =========================

def on_forever():
    update_led_display()

    serial.write_line(
        "R=" + str(count_r) +
        ", L=" + str(count_l)
    )

    basic.pause(100)

basic.forever(on_forever)
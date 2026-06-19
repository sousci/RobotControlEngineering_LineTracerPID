LINE_L = DigitalPin.P1
LINE_R = DigitalPin.P0

BLACK_IS_1 = True

BASE_SPEED = 80
K_LINE = 25

target_l = 0
target_r = 0

last_line_error = 0

def is_black(pin):
    v = pins.digital_read_pin(pin)

    if BLACK_IS_1:
        return v == 1
    else:
        return v == 0

def read_line_error():
    global last_line_error

    l = is_black(LINE_L)
    r = is_black(LINE_R)

    if l and not r:
        last_line_error = -1
    elif not l and r:
        last_line_error = 1
    elif l and r:
        last_line_error = 0
    else:
        # ラインを見失った場合は、直前の方向を維持
        last_line_error = last_line_error

    return last_line_error

def on_forever():
    global target_l, target_r

    line_error = read_line_error()

    turn = K_LINE * line_error

    # line_error > 0 のとき、ラインは右側
    # 右に曲がるには左を速く、右を遅くする
    target_l = BASE_SPEED + turn
    target_r = BASE_SPEED - turn

    serial.write_line(
        "line=" + str(line_error) +
        ", targetL=" + str(target_l) +
        ", targetR=" + str(target_r)
    )

    basic.pause(100)

basic.forever(on_forever)

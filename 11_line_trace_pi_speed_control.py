# =========================
# ピン設定
# =========================

ENC_L = DigitalPin.P8
ENC_R = DigitalPin.P2

L_PWM = AnalogPin.P15
R_PWM = AnalogPin.P13

L_DIR = DigitalPin.P16
R_DIR = DigitalPin.P14

LINE_L = DigitalPin.P1
LINE_R = DigitalPin.P0

# =========================
# 基本設定
# =========================

PPR = 20
SAMPLE_MS = 50
RPM_FILTER_ALPHA = 0.25

BLACK_IS_1 = True

BASE_SPEED = 80
MAX_SPEED = 100
MIN_SPEED = -60

K_LINE = 25
CURVE_SLOW = 10

# 速度制御ゲイン
Kp = 10.0
Ki = 20.0

# 目標速度に比例したおおまかなPWM補正
# PWMとrpmの関係測定後に調整する
KFF = 2.5

I_LIMIT = 300

PWM_MAX = 1023
PWM_MIN_MOVE = 300

# =========================
# 変数
# =========================

count_l = 0
count_r = 0

prev_count_l = 0
prev_count_r = 0

rpm_l = 0
rpm_r = 0

target_l = 0
target_r = 0

integral_l = 0
integral_r = 0
p_term_l = 0
i_term_l = 0
p_term_r = 0
i_term_r = 0

last_time = input.running_time()

running = False
last_line_error = 0

# =========================
# 入力設定
# =========================

pins.set_pull(ENC_L, PinPullMode.PULL_UP)
pins.set_pull(ENC_R, PinPullMode.PULL_UP)

def on_pulsed_l():
    global count_l
    count_l += 1

def on_pulsed_r():
    global count_r
    count_r += 1

pins.on_pulsed(ENC_L, PulseValue.LOW, on_pulsed_l)
pins.on_pulsed(ENC_R, PulseValue.LOW, on_pulsed_r)

# =========================
# 共通関数
# =========================

def clamp(value, min_value, max_value):
    if value < min_value:
        return min_value
    if value > max_value:
        return max_value
    return value

def abs_value(value):
    if value < 0:
        return -value
    return value

def apply_min_pwm(pwm):
    if pwm == 0:
        return 0

    if pwm > 0 and pwm < PWM_MIN_MOVE:
        return PWM_MIN_MOVE

    if pwm < 0 and pwm > -PWM_MIN_MOVE:
        return -PWM_MIN_MOVE

    return pwm

# =========================
# モータ制御
# =========================

def set_left_motor(pwm):
    pwm = clamp(pwm, -PWM_MAX, PWM_MAX)
    pwm = apply_min_pwm(pwm)

    if pwm > 0:
        pins.digital_write_pin(L_DIR, 0)
        pins.analog_write_pin(L_PWM, pwm)
    elif pwm < 0:
        pins.digital_write_pin(L_DIR, 1)
        pins.analog_write_pin(L_PWM, -pwm)
    else:
        pins.analog_write_pin(L_PWM, 0)

def set_right_motor(pwm):
    pwm = clamp(pwm, -PWM_MAX, PWM_MAX)
    pwm = apply_min_pwm(pwm)

    if pwm > 0:
        pins.digital_write_pin(R_DIR, 0)
        pins.analog_write_pin(R_PWM, pwm)
    elif pwm < 0:
        pins.digital_write_pin(R_DIR, 1)
        pins.analog_write_pin(R_PWM, -pwm)
    else:
        pins.analog_write_pin(R_PWM, 0)

def stop_motors():
    set_left_motor(0)
    set_right_motor(0)

# =========================
# ラインセンサ
# =========================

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
        # 見失った場合は直前の向きを使う
        last_line_error = last_line_error

    return last_line_error

def update_target_speed():
    global target_l, target_r

    line_error = read_line_error()

    # カーブでは基本速度を下げる
    base = BASE_SPEED - CURVE_SLOW * abs_value(line_error)

    turn = K_LINE * line_error

    # line_error > 0 なら右側にラインがある
    # 右に曲がるため、左を速く、右を遅くする
    target_l = base + turn
    target_r = base - turn

    target_l = clamp(target_l, MIN_SPEED, MAX_SPEED)
    target_r = clamp(target_r, MIN_SPEED, MAX_SPEED)

# =========================
# PI制御
# =========================

def calc_pi_l(target, current, dt):
    global integral_l, p_term_l, i_term_l

    if target == 0:
        integral_l = 0
        p_term_l = 0
        i_term_l = 0
        return 0

    error = target - current

    integral_l += error * dt
    integral_l = clamp(integral_l, -I_LIMIT, I_LIMIT)

    p_term_l = Kp * error
    i_term_l = Ki * integral_l
    pwm = KFF * target + p_term_l + i_term_l

    return pwm

def calc_pi_r(target, current, dt):
    global integral_r, p_term_r, i_term_r

    if target == 0:
        integral_r = 0
        p_term_r = 0
        i_term_r = 0
        return 0

    error = target - current

    integral_r += error * dt
    integral_r = clamp(integral_r, -I_LIMIT, I_LIMIT)

    p_term_r = Kp * error
    i_term_r = Ki * integral_r
    pwm = KFF * target + p_term_r + i_term_r

    return pwm

# =========================
# ボタン操作
# =========================

def on_button_pressed_a():
    global running

    running = not running

    if running:
        basic.show_icon(IconNames.YES)
    else:
        stop_motors()
        basic.show_icon(IconNames.NO)

input.on_button_pressed(Button.A, on_button_pressed_a)

def on_button_pressed_b():
    global BASE_SPEED

    BASE_SPEED += 20

    if BASE_SPEED > 100:
        BASE_SPEED = 60

    basic.show_number(BASE_SPEED)

input.on_button_pressed(Button.B, on_button_pressed_b)

# =========================
# メイン制御ループ
# =========================

def on_forever():
    global prev_count_l, prev_count_r
    global rpm_l, rpm_r
    global last_time

    now = input.running_time()

    if now - last_time >= SAMPLE_MS:
        dt = (now - last_time) / 1000

        diff_l = count_l - prev_count_l
        diff_r = count_r - prev_count_r

        prev_count_l = count_l
        prev_count_r = count_r

        rpm_l_abs = diff_l / PPR / dt * 60
        rpm_r_abs = diff_r / PPR / dt * 60

        # 1相エンコーダでは回転方向が分からないため、
        # 目標速度の符号を使って現在速度の符号を仮定する
        if target_l < 0:
            rpm_l_raw = -rpm_l_abs
        else:
            rpm_l_raw = rpm_l_abs

        if target_r < 0:
            rpm_r_raw = -rpm_r_abs
        else:
            rpm_r_raw = rpm_r_abs

        rpm_l = rpm_l + RPM_FILTER_ALPHA * (rpm_l_raw - rpm_l)
        rpm_r = rpm_r + RPM_FILTER_ALPHA * (rpm_r_raw - rpm_r)

        if running:
            update_target_speed()

            pwm_l = calc_pi_l(target_l, rpm_l, dt)
            pwm_r = calc_pi_r(target_r, rpm_r, dt)

            set_left_motor(pwm_l)
            set_right_motor(pwm_r)
        else:
            pwm_l = 0
            pwm_r = 0
            stop_motors()

        serial.write_value("line", last_line_error)
        serial.write_value("targetR", target_r)
        serial.write_value("targetL", target_l)
        serial.write_value("pR", p_term_r)
        serial.write_value("pL", p_term_l)
        serial.write_value("iR", i_term_r)
        serial.write_value("iL", i_term_l)
        serial.write_value("pwmR", pwm_r)
        serial.write_value("pwmL", pwm_l)
        serial.write_value("rpmRawR", rpm_r_raw)
        serial.write_value("rpmRawL", rpm_l_raw)
        serial.write_value("rpmR", rpm_r)
        serial.write_value("rpmL", rpm_l)

        last_time = now

basic.forever(on_forever)

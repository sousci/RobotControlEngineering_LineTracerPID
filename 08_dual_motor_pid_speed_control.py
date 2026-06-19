ENC_L = DigitalPin.P8
ENC_R = DigitalPin.P2

L_PWM = AnalogPin.P15
R_PWM = AnalogPin.P13

L_DIR = DigitalPin.P16
R_DIR = DigitalPin.P14

PPR = 20
SAMPLE_MS = 50
RPM_FILTER_ALPHA = 0.25

target_l = 80
target_r = 80

Kp = 10.0
Ki = 20.0
Kd = 0.05

I_LIMIT = 300
PWM_MAX = 1023
PWM_MIN_MOVE = 300

count_l = 0
count_r = 0

prev_count_l = 0
prev_count_r = 0

rpm_l = 0
rpm_r = 0

integral_l = 0
integral_r = 0

prev_error_l = 0
prev_error_r = 0
p_term_l = 0
i_term_l = 0
d_term_l = 0
p_term_r = 0
i_term_r = 0
d_term_r = 0

last_time = input.running_time()

running = False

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

def clamp(value, min_value, max_value):
    if value < min_value:
        return min_value
    if value > max_value:
        return max_value
    return value

def apply_min_pwm(pwm):
    if pwm == 0:
        return 0

    if pwm > 0 and pwm < PWM_MIN_MOVE:
        return PWM_MIN_MOVE

    if pwm < 0 and pwm > -PWM_MIN_MOVE:
        return -PWM_MIN_MOVE

    return pwm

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

def calc_pid_l(target, current, dt):
    global integral_l, prev_error_l, p_term_l, i_term_l, d_term_l

    if target == 0:
        integral_l = 0
        prev_error_l = 0
        p_term_l = 0
        i_term_l = 0
        d_term_l = 0
        return 0

    error = target - current

    integral_l += error * dt
    integral_l = clamp(integral_l, -I_LIMIT, I_LIMIT)

    derivative = (error - prev_error_l) / dt
    prev_error_l = error

    p_term_l = Kp * error
    i_term_l = Ki * integral_l
    d_term_l = Kd * derivative
    pwm = p_term_l + i_term_l + d_term_l

    return pwm

def calc_pid_r(target, current, dt):
    global integral_r, prev_error_r, p_term_r, i_term_r, d_term_r

    if target == 0:
        integral_r = 0
        prev_error_r = 0
        p_term_r = 0
        i_term_r = 0
        d_term_r = 0
        return 0

    error = target - current

    integral_r += error * dt
    integral_r = clamp(integral_r, -I_LIMIT, I_LIMIT)

    derivative = (error - prev_error_r) / dt
    prev_error_r = error

    p_term_r = Kp * error
    i_term_r = Ki * integral_r
    d_term_r = Kd * derivative
    pwm = p_term_r + i_term_r + d_term_r

    return pwm

def on_button_pressed_a():
    global running

    running = not running

    if running:
        basic.show_icon(IconNames.YES)
    else:
        stop_motors()
        basic.show_icon(IconNames.NO)

input.on_button_pressed(Button.A, on_button_pressed_a)

def on_forever():
    global prev_count_l, prev_count_r, rpm_l, rpm_r, last_time

    now = input.running_time()

    if now - last_time >= SAMPLE_MS:
        dt = (now - last_time) / 1000

        diff_l = count_l - prev_count_l
        diff_r = count_r - prev_count_r

        prev_count_l = count_l
        prev_count_r = count_r

        rpm_l_raw = diff_l / PPR / dt * 60
        rpm_r_raw = diff_r / PPR / dt * 60

        rpm_l = rpm_l + RPM_FILTER_ALPHA * (rpm_l_raw - rpm_l)
        rpm_r = rpm_r + RPM_FILTER_ALPHA * (rpm_r_raw - rpm_r)

        if running:
            pwm_l = calc_pid_l(target_l, rpm_l, dt)
            pwm_r = calc_pid_r(target_r, rpm_r, dt)

            set_left_motor(pwm_l)
            set_right_motor(pwm_r)
        else:
            pwm_l = 0
            pwm_r = 0
            stop_motors()

        serial.write_value("targetR", target_r)
        serial.write_value("targetL", target_l)
        serial.write_value("pR", p_term_r)
        serial.write_value("pL", p_term_l)
        serial.write_value("iR", i_term_r)
        serial.write_value("iL", i_term_l)
        serial.write_value("dR", d_term_r)
        serial.write_value("dL", d_term_l)
        serial.write_value("pwmR", pwm_r)
        serial.write_value("pwmL", pwm_l)
        serial.write_value("rpmRawR", rpm_r_raw)
        serial.write_value("rpmRawL", rpm_l_raw)
        serial.write_value("rpmR", rpm_r)
        serial.write_value("rpmL", rpm_l)

        last_time = now

basic.forever(on_forever)

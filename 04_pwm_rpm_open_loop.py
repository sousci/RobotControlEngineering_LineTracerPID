ENC_L = DigitalPin.P8
ENC_R = DigitalPin.P2

L_PWM = AnalogPin.P15
R_PWM = AnalogPin.P13

L_DIR = DigitalPin.P16
R_DIR = DigitalPin.P14

PPR = 20
SAMPLE_MS = 200
RPM_FILTER_ALPHA = 0.25

test_pwm = 0

count_l = 0
count_r = 0

prev_count_l = 0
prev_count_r = 0

rpm_l = 0
rpm_r = 0

last_time = input.running_time()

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

def set_motors(pwm):
    if pwm < 0:
        pwm = 0
    if pwm > 1023:
        pwm = 1023

    pins.digital_write_pin(L_DIR, 0)
    pins.digital_write_pin(R_DIR, 0)

    pins.analog_write_pin(L_PWM, pwm)
    pins.analog_write_pin(R_PWM, pwm)

def stop_motors():
    pins.analog_write_pin(L_PWM, 0)
    pins.analog_write_pin(R_PWM, 0)

def on_button_pressed_a():
    global test_pwm

    test_pwm += 100

    if test_pwm > 1000:
        test_pwm = 0
    elif test_pwm > 900:
        test_pwm = 1023

    basic.show_number(test_pwm / 100)

input.on_button_pressed(Button.A, on_button_pressed_a)

def on_button_pressed_b():
    global test_pwm

    test_pwm = 0
    stop_motors()
    basic.show_icon(IconNames.NO)

input.on_button_pressed(Button.B, on_button_pressed_b)

def on_forever():
    global prev_count_l, prev_count_r, rpm_l, rpm_r, last_time

    now = input.running_time()

    set_motors(test_pwm)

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

        serial.write_value("PWM", test_pwm)
        serial.write_value("rpmRawR", rpm_r_raw)
        serial.write_value("rpmRawL", rpm_l_raw)
        serial.write_value("rpmR", rpm_r)
        serial.write_value("rpmL", rpm_l)

        last_time = now

basic.forever(on_forever)

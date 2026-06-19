ENC_L = DigitalPin.P8
L_PWM = AnalogPin.P15
L_DIR = DigitalPin.P16

PPR = 20
SAMPLE_MS = 50
RPM_FILTER_ALPHA = 0.25

TARGET_RPM = 80

Kp = 10.0
Ki = 20.0

I_LIMIT = 300

count_l = 0
prev_count_l = 0
rpm_l = 0
last_time = input.running_time()

integral_l = 0
p_term = 0
i_term = 0

pins.set_pull(ENC_L, PinPullMode.PULL_UP)

def on_pulsed_l():
    global count_l
    count_l += 1

pins.on_pulsed(ENC_L, PulseValue.LOW, on_pulsed_l)

def clamp(value, min_value, max_value):
    if value < min_value:
        return min_value
    if value > max_value:
        return max_value
    return value

def set_left_motor(pwm):
    pwm = clamp(pwm, 0, 1023)

    pins.digital_write_pin(L_DIR, 0)
    pins.analog_write_pin(L_PWM, pwm)

def on_forever():
    global prev_count_l, rpm_l, last_time, integral_l, p_term, i_term

    now = input.running_time()

    if now - last_time >= SAMPLE_MS:
        dt = (now - last_time) / 1000

        diff_l = count_l - prev_count_l
        prev_count_l = count_l

        rpm_l_raw = diff_l / PPR / dt * 60
        rpm_l = rpm_l + RPM_FILTER_ALPHA * (rpm_l_raw - rpm_l)

        error = TARGET_RPM - rpm_l

        integral_l += error * dt
        integral_l = clamp(integral_l, -I_LIMIT, I_LIMIT)

        p_term = Kp * error
        i_term = Ki * integral_l
        pwm = p_term + i_term
        pwm = clamp(pwm, 0, 1023)

        set_left_motor(pwm)

        serial.write_value("target", TARGET_RPM)
        serial.write_value("rpmRaw", rpm_l_raw)
        serial.write_value("rpm", rpm_l)
        serial.write_value("P", p_term)
        serial.write_value("I", i_term)
        serial.write_value("integral", integral_l)
        serial.write_value("pwm", pwm)

        last_time = now

basic.forever(on_forever)

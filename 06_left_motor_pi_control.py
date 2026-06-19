ENC_L = DigitalPin.P8
L_PWM = AnalogPin.P15
L_DIR = DigitalPin.P16

PPR = 20
SAMPLE_MS = 50

TARGET_RPM = 80

Kp = 4.0
Ki = 0.8

I_LIMIT = 300

count_l = 0
prev_count_l = 0
last_time = input.running_time()

integral_l = 0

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
    global prev_count_l, last_time, integral_l

    now = input.running_time()

    if now - last_time >= SAMPLE_MS:
        dt = (now - last_time) / 1000

        diff_l = count_l - prev_count_l
        prev_count_l = count_l

        rpm_l = diff_l / PPR / dt * 60

        error = TARGET_RPM - rpm_l

        integral_l += error * dt
        integral_l = clamp(integral_l, -I_LIMIT, I_LIMIT)

        pwm = Kp * error + Ki * integral_l
        pwm = clamp(pwm, 0, 1023)

        set_left_motor(pwm)

        serial.write_line(
            "target=" + str(TARGET_RPM) +
            ", rpm=" + str(rpm_l) +
            ", pwm=" + str(pwm) +
            ", I=" + str(integral_l)
        )

        last_time = now

basic.forever(on_forever)

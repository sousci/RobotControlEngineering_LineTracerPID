L_PWM = AnalogPin.P15
R_PWM = AnalogPin.P13

L_DIR = DigitalPin.P16
R_DIR = DigitalPin.P14

PWM_MAX = 1023

def clamp(value, min_value, max_value):
    if value < min_value:
        return min_value
    if value > max_value:
        return max_value
    return value

def set_left_motor(pwm):
    pwm = clamp(pwm, -PWM_MAX, PWM_MAX)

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

    if pwm > 0:
        pins.digital_write_pin(R_DIR, 0)
        pins.analog_write_pin(R_PWM, pwm)
    elif pwm < 0:
        pins.digital_write_pin(R_DIR, 1)
        pins.analog_write_pin(R_PWM, -pwm)
    else:
        pins.analog_write_pin(R_PWM, 0)

def on_forever():
    # 前進
    set_left_motor(800)
    set_right_motor(800)
    basic.pause(2000)

    # 停止
    set_left_motor(0)
    set_right_motor(0)
    basic.pause(1000)

    # 後退
    set_left_motor(-800)
    set_right_motor(-800)
    basic.pause(2000)

    # 停止
    set_left_motor(0)
    set_right_motor(0)
    basic.pause(2000)

basic.forever(on_forever)

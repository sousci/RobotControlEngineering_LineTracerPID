ENC_L = DigitalPin.P8
ENC_R = DigitalPin.P2

PPR = 20
SAMPLE_MS = 100

count_l = 0
count_r = 0

prev_count_l = 0
prev_count_r = 0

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

def on_forever():
    global prev_count_l, prev_count_r, last_time

    now = input.running_time()

    if now - last_time >= SAMPLE_MS:
        dt = (now - last_time) / 1000

        diff_l = count_l - prev_count_l
        diff_r = count_r - prev_count_r

        prev_count_l = count_l
        prev_count_r = count_r

        rpm_l = diff_l / PPR / dt * 60
        rpm_r = diff_r / PPR / dt * 60

        serial.write_line(
            "time=" + str(now) +
            ", rpmL=" + str(rpm_l) +
            ", rpmR=" + str(rpm_r)
        )

        last_time = now

basic.forever(on_forever)

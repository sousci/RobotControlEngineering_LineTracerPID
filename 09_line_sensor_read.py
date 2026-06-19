LINE_L = DigitalPin.P1
LINE_R = DigitalPin.P0

BLACK_IS_1 = True

def is_black(pin):
    v = pins.digital_read_pin(pin)

    if BLACK_IS_1:
        return v == 1
    else:
        return v == 0

def read_line_error():
    l = is_black(LINE_L)
    r = is_black(LINE_R)

    if l and not r:
        return -1
    elif not l and r:
        return 1
    elif l and r:
        return 0
    else:
        return 0

def on_forever():
    e = read_line_error()

    serial.write_line("line_error=" + str(e))

    if e < 0:
        basic.show_arrow(ArrowNames.WEST)
    elif e > 0:
        basic.show_arrow(ArrowNames.EAST)
    else:
        basic.show_icon(IconNames.SMALL_DIAMOND)

    basic.pause(100)

basic.forever(on_forever)

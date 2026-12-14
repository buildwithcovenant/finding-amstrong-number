MAX_DIGITS = 10
MAX_NUMBER = 10 ** MAX_DIGITS - 1
MAX_RANGE_SPAN = 1_000_000

SUPERSCRIPT = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def is_armstrong(n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        return False

    digits = [int(d) for d in str(n)]
    power = len(digits)

    return sum(d ** power for d in digits) == n


def find_armstrong(min_value, max_value):
    return [
        n for n in range(min_value, max_value + 1)
        if is_armstrong(n)
    ]


def armstrong_working(n):
    """Returns (power, '1³ + 5³ + 3³ = 1 + 125 + 27 = 153')"""

    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("n must be a non-negative whole number")

    digits = [int(d) for d in str(n)]
    power = len(digits)

    powered = [d ** power for d in digits]

    exp = str(power).translate(SUPERSCRIPT)

    left = " + ".join(f"{d}{exp}" for d in digits)
    right = " + ".join(str(p) for p in powered)

    return power, f"{left} = {right} = {sum(powered)}"
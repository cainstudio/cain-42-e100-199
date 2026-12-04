def median(a, b):
    m = sorted(list(a) + list(b))
    n = len(m)
    if n == 0:
        raise ValueError("median of empty input is undefined")
    mid = n // 2
    if n % 2:
        return float(m[mid])
    return (m[mid - 1] + m[mid]) / 2.0
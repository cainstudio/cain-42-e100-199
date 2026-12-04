def evaluate(s):
    s = s.replace(" ", "")
    pos = 0
    n = len(s)

    def peek():
        return s[pos] if pos < n else ""

    def parse_expr():
        nonlocal pos
        value = parse_term()
        while peek() in ("+", "-"):
            op = s[pos]
            pos += 1
            rhs = parse_term()
            if op == "+":
                value += rhs
            else:
                value -= rhs
        return value

    def parse_term():
        nonlocal pos
        value = parse_unary()
        while peek() in ("*", "/"):
            op = s[pos]
            pos += 1
            rhs = parse_unary()
            if op == "*":
                value *= rhs
            else:
                value //= rhs
        return value

    def parse_unary():
        nonlocal pos
        if peek() == "-":
            pos += 1
            return -parse_unary()
        if peek() == "+":
            pos += 1
            return parse_unary()
        return parse_primary()

    def parse_primary():
        nonlocal pos
        if peek() == "(":
            pos += 1
            value = parse_expr()
            if peek() != ")":
                raise ValueError("expected ')' at position %d" % pos)
            pos += 1
            return value
        start = pos
        while pos < n and s[pos].isdigit():
            pos += 1
        if start == pos:
            raise ValueError("expected number at position %d" % pos)
        return int(s[start:pos])

    result = parse_expr()
    if pos != n:
        raise ValueError("unexpected character at position %d" % pos)
    return result
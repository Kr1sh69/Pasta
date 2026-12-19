def largest(a, b, c):
    if a >= b:
        if a >= c:
            return a
        return c
    if b >= c:
        return b
    return c


def logical(a, b, c):
    if (a >= b and a >= c) or a == b == c:
        return a
    return b if b >= c else c


def factorial(n):
    if n < 0:
        raise ValueError("Non-negative input required")
    result = 1
    for i in range(1, n+1):
        result *= i
    other = 1
    while n > 1:
        other *= n
        n -= 1
    return result, other


def average(values):
    if not values:
        return None
    return sum(values) / len(values)


def fib(n, depth=0):
    print("  " * depth + f"fib({n})")
    if n < 2:
        return n
    return fib(n-1, depth+1) + fib(n-2, depth+1)

def linear(values, target):
    for i, value in enumerate(values):
        if value == target:
            return i
    return -1


def bubble(values):
    comparisons = swaps = 0
    for end in range(len(values)-1, 0, -1):
        changed = False
        for i in range(end):
            comparisons += 1
            if values[i] > values[i+1]:
                values[i], values[i+1] = values[i+1], values[i]
                swaps += 1
                changed = True
        if not changed:
            break
    return comparisons, swaps

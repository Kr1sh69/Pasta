"""Run from the root with python practice/main.py, optionally adding --interactive."""
import math
import random
import sys
from datetime import date
from time import perf_counter
import utils
from lab.math_tasks import largest, logical, factorial, average, fib
from lab.search import linear, bubble

x = "global"


def scope():
    x = "local"
    print(x)


def append_item(items):
    items.append(3)


def eligible(age):
    return 18 <= age <= 65 and not age == 30


def vowels(text):
    return sum(c in "aeiou" for c in text.lower())


def palindrome(text):
    return text == text[::-1]


def domain(url):
    host = url.split("://")[-1].split("/")[0].replace("www.", "")
    return host.split(".")[0]  # Designed for the exercise URL, not arbitrary subdomains.


if __name__ == "__main__":
    interactive = "--interactive" in sys.argv
    defaults = iter(["Alex", "21", "y", "Hello", "3", "7", "12.556", "5"])

    def ask(prompt):
        return input(prompt + " ") if interactive else next(defaults)

    name = ask("Name?")
    age = int(ask("Age?"))
    birthday = ask("Birthday already passed this year (y/n)?").lower()
    print(f"Hello {name}, birth year {date.today().year-age-int(birthday == 'n')}")
    print("Float sum", 0.1+0.2, "cylinder volume", math.pi * 2.5**2 * 4.0, "eligible", eligible(age))
    print(f"{ask('Greeting?')}, {name}!")
    a, b = float(ask("First number?")), float(ask("Second number?"))
    print(a+b, a*b, sep=" | ")
    print(f"${float(ask('Price?')):.2f}")
    print(largest(4, 9, 6), logical(4, 9, 6))
    for i in range(1, 51):
        if i % 2 == 0:
            print(i, end=" ")
    print()
    i = 2
    while i <= 50:
        print(i, end=" ")
        i += 2
    print()
    print(factorial(int(ask("Factorial input?"))))
    print(utils.area(6, 8), utils.perimeter(6, 8))
    scope()
    print(x)
    print(average([]), average([2, 4]), fib(4))
    print(list(filter(lambda n: n % 2, range(10))))
    a = [1, 2]
    b = a
    b[0] = 99
    print(a, b)
    b = [1, 2]
    a = b.copy()
    b[0] = 99
    print(a, b)
    append_item(a)
    print(a)
    for value in ("5", "1000"):
        print(value, int(value) is int(value))
    grades = {101: [86, 90]}
    grades[101].append(94)
    print(average(grades[101]))
    required, done = {"CAD", "Maths"}, {"CAD", "Physics"}
    print(sorted(required-done), sorted(required | done))
    queue = []
    queue.append("first")
    queue.append("second")
    print(queue.pop(0), queue)
    data = list(range(1_000_000))
    for target in (0, 999999):
        start = perf_counter()
        location = linear(data, target)
        print(location, perf_counter()-start, "seconds")
    rng = random.Random(42)
    nums = [rng.randrange(1000) for _ in range(100)]
    print("comparisons, swaps", bubble(nums))
    assert nums == sorted(nums)
    words = [str(rng.randrange(100000)) for _ in range(10000)]
    words.sort()
    print(words[:5])
    words.sort(key=len)
    print(words[:5])
    print(vowels("AUTOmation"), palindrome("level"), domain("https://www.google.co.uk/search"))

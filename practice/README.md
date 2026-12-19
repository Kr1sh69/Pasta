# Additional Python practice

[Exercises page](https://advancedprogrammingsrh.github.io/excercises.html) · [Sample run](output.txt). This separate page has eleven groups of three tasks. Run `python practice/main.py --interactive` for prompts, or omit the flag for the reproducible example.

| Group | Three tasks and observations |
|---|---|
| 1 · Interpreter | At the Python prompt, 2 ** 5 returns 32. The script asks for name, age and whether this year's birthday has passed. Python compiles modules to bytecode which the interpreter executes. A .pyc cache avoids recompiling unchanged modules. |
| 2 · Workspace | Create a venv with python -m venv .venv and choose its executable in VS Code via Python: Select Interpreter. Compare the original and revised game branches on GitHub. See the [isolation check](environment.txt) for a Pandas environment and a clean control. Selecting an interpreter on your own computer is a local step. |
| 3 · Operators | Binary fractions approximate 0.1 and 0.2, giving 0.30000000000000004. Volume is πr²h. The age check includes 18 and 65 and excludes 30. |
| 4 · Input | A greeting uses an f-string. One print separates sum and product. The price converts text to a float and displays dollars to two decimals. |
| 5 · Flow | Compare nested and logical maximum functions, both even-number loops and both factorials. A for loop manages its iterator, whereas a while loop needs an explicit update. |
| 6 · Modules | [utils](utils.py) supplies geometry. Two lab modules use dotted imports. Local x shadows global x because Python searches local, enclosing, global and built-in scopes in order. |
| 7 · Functions | Empty input returns None. The indented Fibonacci trace reaches 0 and 1. A lambda selects odd values. |
| 8 · References | Assignment shares the list. A shallow copy separates the outer list. Appending mutates the caller’s object. CPython often reuses small integers, while separate conversions of 1000 can yield distinct objects. Use == for values. |
| 9 · Containers | A synthetic grade record receives a new score. Course sets show difference and union. List pop(0) shifts remaining items. A deque supports constant-time removal from the front. |
| 10 · Algorithms | Compare two search positions in one million values, count comparisons and swaps for 100 random integers, then order 10,000 strings alphabetically and by length. Timings vary with the machine. |
| 11 · Strings | Lowercasing handles mixed-case vowels. A reverse slice checks a palindrome. Splitting the example URL extracts google. Real public suffixes require a more general parser. |

# Python From Zero to CPython Internals: A Free Vietnamese Book for Python 3.15

*30 chapters that follow one fictional team from a spreadsheet at midnight to an AI assistant that writes and runs Python safely. Every example runs on Python 3.15, and the output you read in the book is the output the code actually printed.*

Most Python books pick one audience. Beginner books stop at classes and file I/O. Expert books assume you already know why `0.1 + 0.2 != 0.3` and skip straight to metaclasses. This book is written for **both**. Part 1 assumes no programming background at all. By Part 3 the book is disassembling bytecode, counting references and measuring the GIL, because those are the questions a working Python engineer ends up asking.

**The book is written in Vietnamese.** It is free to read online and as a PDF. The code, comments and outputs are in the repository, so non-Vietnamese readers can still follow the examples.

## One story, thirty chapters

Instead of disconnected snippets, the book follows a small (fictional) startup in Hanoi called *Sổ nhỏ* ("Little Ledger"). The team builds sales and bookkeeping software for a chain of 38 stationery stores. The main character, Lan, is an accountant who still adds up revenue in Excel at midnight. In Chapter 1 she runs her first Python script. By the last chapter she is the team's lead Python engineer and is mentoring the newest intern.

Each chapter opens with a concrete incident that the chapter then explains:

- Two CSV files that don't add up because someone imported a row twice.
- Product names typed on a Mac and on Windows that *look* identical but don't match (Unicode NFC vs NFD).
- Money stored as `float`, and the day `Decimal` saved the books.
- Row 4,812 from store #17, which contains the date 31 February.
- A 2.4-million-row back-to-school report that takes 40 minutes. That leads the team into profiling, CPython internals, threads, processes, free-threading and asyncio, until it runs in seconds.
- An AI assistant that writes Python to answer the operations manager's questions, and the infrastructure engineer who asks, "Who allowed machine-written code to run on our servers?"

The characters are fictional, and the book says so up front. The technical claims are not: every date and statistic has a source link, and every API was run on Python 3.15.2 before it was written down.

## What is inside

- **Part 1 — Foundations:** why Python exists, installing Python 3.15 with `uv`, names and objects, numbers and `Decimal`, Unicode and bytes, control flow and `match`, core data structures and their complexity, functions and closures.
- **Part 2 — Intermediate:** the import system and `lazy import`, classes and dataclasses, exceptions and logging, iterators and generators, files and data formats, testing with pytest, and type hints from PEP 695 generics to deferred annotations.
- **Part 3 — Deep dive:** the data model, decorators and context managers, descriptors and metaclasses, *inside CPython* (bytecode, reference counting, the garbage collector, the specializing interpreter and the experimental JIT), threads vs processes vs free-threading vs subinterpreters, asyncio, and performance work that starts with measurement.
- **Part 4 — In practice:** SQLite and idempotent imports, CLIs and packaging, a small web service built with the standard library, data analysis, and a capstone that puts everything together as a tested package.
- **Part 5 — Python and AI:** why AI "speaks Python" (NumPy → SciPy → scikit-learn → TensorFlow/PyTorch/JAX, with CUDA underneath); an agent loop with tool calling, built around a local fake LLM so it runs without an API key; and code quality and supply-chain security with ruff, type checkers, pre-commit, GitHub Actions, `uv.lock` hashes, pip-audit and PEP 740 attestations.
- **Part 6 — One year later:** the story ends, a learning roadmap, and a Python 3.15 cheat sheet that is itself a runnable file.

## What makes it different

**Every chapter has a "deep dive" section.** That is where the book stops describing and starts measuring. It runs `dis` on an expression to see which instructions CPython executes, uses `sys.getsizeof` to show why a list of floats takes about four times the memory of a NumPy array, and uses `sys.monitoring` to show why modern coverage tools cost almost nothing after the first time a line runs. In the AI part, it walks from an empty tuple through `__class__`, `__base__` and `__subclasses__()` to `os.system`, to prove that `exec` with stripped builtins is **not** a sandbox. The same chapter then covers the boundaries that do work: containers, gVisor, Firecracker and WebAssembly.

**The code is the source of truth.** Examples live in `code/chapter-NN/`. A verification script runs every example and writes its real output to a file, and the book build inserts that file into the chapter. Timing examples print ratios or simple true/false conclusions instead of raw seconds, so the output is the same on every machine. Examples that need a network, a GPU or an API key are marked and checked for syntax only. The book never prints output that was not produced by running the code.

**It covers what is new in Python 3.15 and why it was designed that way.** Lazy imports (PEP 810), the built-in `frozendict` (PEP 814) and `sentinel` (PEP 661), unpacking in comprehensions (PEP 798), UTF-8 by default (PEP 686), and the new `profiling` package with its sampling profiler (PEP 799), along with t-strings, free-threading and subinterpreters from 3.14. Each feature is labeled with the version and PEP that introduced it. Where it helps, the book shows how the feature looks one level down, for example that a `lazy import` compiles to the same `IMPORT_NAME` instruction as a regular import, with one extra flag.

**It is honest about limits.** The chapter on Python and AI includes a table of situations where Python is the wrong tool. The performance chapters show when threads make things slower. The CI chapter starts with a pull request that nearly installed a malicious package an AI assistant suggested by name. That happened in the story, and research on LLM "package hallucination" shows it is a real risk.

## Who it is for

- **Complete beginners** who want one path from "what is a terminal?" to a tested, packaged project.
- **Developers coming from Java, JavaScript, C# or Go** who want to understand Python properly: the import system, the data model, CPython's memory and concurrency model, packaging with `uv`.
- **Data and AI engineers** who use Python every day and want to know what happens below NumPy and PyTorch, and how to let an AI agent run code without giving it the keys to production.

## Read it for free

👉 **Read online:** https://phamtuanchip.github.io/python_book/
👉 **Download the PDF:** https://github.com/phamtuanchip/python_book/releases/latest/download/lap-trinh-python.pdf
👉 **Source and runnable code:** https://github.com/phamtuanchip/python_book

Issues and pull requests are welcome, whether it is a typo, a broken example on your platform, or a better explanation. An example that fails on your machine counts as a bug, and the book will be fixed.

---

*Publishing notes (delete before posting to Medium):*
- *Suggested tags: Python, Programming, CPython, Artificial Intelligence, Software Engineering*
- *Medium does not render Markdown tables, so this draft uses lists only.*

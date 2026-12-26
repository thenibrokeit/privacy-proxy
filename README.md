# Tiny privacy proxy, and the test that breaks it

Code from the Then I Broke It video on hiding private data before it reaches a cloud model.

`shield.py` (91 lines, Python standard library only) sits between your app and an OpenAI-style chat API. It swaps emails, North American phone numbers, common API keys and the names you list for placeholders like `[EMAIL_1]`, then puts the real values back into the reply.

**It is a teaching demo, not a security product.** Out of 12 made-up secrets it lets 8 through. That is the point of the video.

## Run it

Three terminals, no API key, nothing leaves your computer:

```bash
python3 -u fake_cloud.py > cloud.txt
UPSTREAM=http://127.0.0.1:9100 python3 shield.py
python3 tests/leaktest.py http://127.0.0.1:9000 cloud.txt
```

Expected last line: `8 of 12 leaked`. The leak test exits with 1 while anything leaks.

To see the run without the shield, point the test straight at the fake cloud (`http://127.0.0.1:9100`): 12 of 12 leak.

## The two fixes from the video

1. Add `Maya` on its own line in `names.txt`.
2. Add this line at the top of `RULES` in `shield.py`, then restart it:

```python
    ("PASSWORD", re.compile(r"(?i)(?<=password is )\S+")),
```

Now 5 of 12 leak.

## Limits

- It only protects apps you point at it. It does nothing for the ChatGPT website.
- No streaming.
- It cannot catch details that identify someone without a pattern, such as "our only dentist in Fernie".
- If a document would hurt someone when it leaks, don't send it to a cloud model.

Every name, number and key in this repo is made up.

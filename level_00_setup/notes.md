# Level 0: run, change and fix a script

- **Script:** a text file ending in `.py`. Python runs it from top to bottom.
- **Terminal:** the window where you type commands, such as `python3 file.py`.
- **`print()`:** shows something on the screen.
- **Text needs quotes, numbers don't:** `"dana"` is text, `14` is a number.

## Go to the course folder first (each time you open a terminal)

    cd "/path/to/this folder"

Use the real location on your computer. The quotes are needed if the path contains a space.

## Reading an error

Start at the **last line**, which says what went wrong. Then look just above it for
the **line number**.

- `SyntaxError`: Python can't read the code (missing quote or bracket).
- `NameError`: you used a name Python doesn't know (often a typo).

## Pass mark

All three scripts run without errors, and you can explain both fixes in mission 3.

import re

def test_regex():
    task = "Crea un mini proyecto en E:\JarvisApp con una web sencilla en HTML y un backend en Python con Flask. Abre el proyecto en Visual Studio Code."
    path_match = re.search(r'[a-zA-Z]:\\[^\s?]+', task)
    if path_match:
        print(f"Path matched: '{path_match.group(0)}'")
    else:
        print("No path matched")

    # Test code blocks
    response_text = """
He analizado el proyecto. Aquí tienes el código:
```python
from flask import Flask
app = Flask(__name__)
```
Y el HTML:
```html
<html><body>Hello</body></html>
```
"""
    code_blocks = re.findall(r'```(?:python|html)?(.*?)```', response_text, re.DOTALL)
    print(f"Code blocks found: {len(code_blocks)}")
    for i, b in enumerate(code_blocks):
        print(f"Block {i}: {b.strip()[:20]}...")

if __name__ == "__main__":
    test_regex()

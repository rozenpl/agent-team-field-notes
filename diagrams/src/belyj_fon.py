"""Правка SVG после draw.io.

Белый фон: draw.io пишет прозрачный, и в тёмной теме просмотрщика тёмный текст теряется.
Запасные шрифты: Segoe UI есть только в Windows.
"""
import sys

for p in sys.argv[1:]:
    s = open(p, encoding="utf-8").read()
    s = s.replace("background: transparent; background-color: transparent;", "background: #FFFFFF; background-color: #FFFFFF;")
    s = s.replace('''font-family="'Segoe UI'"''', '''font-family="'Segoe UI', 'Helvetica Neue', Arial, sans-serif"''')
    if 'id="belyj-fon"' not in s:
        s = s.replace("<defs/>", '<defs/><rect id="belyj-fon" x="0" y="0" width="100%" height="100%" fill="#FFFFFF"/>', 1)
    open(p, "w", encoding="utf-8").write(s)

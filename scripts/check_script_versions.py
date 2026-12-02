with open('templates/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
print('style.css:', re.findall(r'style\.css[^\'"]*', text))
print('tilt.js:', re.findall(r'tilt\.js[^\'"]*', text))


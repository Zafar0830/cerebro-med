with open('templates/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'id="[^"]*navbat[^"]*"|id="[^"]*queue[^"]*"', text)
print('IDs:', set(matches))


with open('templates/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

start = text.find('id="services"')
section_start = text.rfind('<section', 0, start)
section_end = text.find('</section>', start) + len('</section>')

block = text[section_start:section_end]
for line in block.splitlines():
    if '<h3' in line or '<h2' in line or 'class="tilt' in line or 'Card' in line:
        print(line[:100])


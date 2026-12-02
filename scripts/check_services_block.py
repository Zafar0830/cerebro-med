with open('templates/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

start = text.find('id="services"')
section_start = text.rfind('<section', 0, start)
section_end = text.find('</section>', start) + len('</section>')

print("Length:", section_end - section_start)
print("Preview start:\n", text[section_start:section_start+300])
print("Preview end:\n", text[section_end-300:section_end])


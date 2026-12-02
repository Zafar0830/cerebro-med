with open('templates/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

start = text.find('id="services"')
section_start = text.rfind('<section', 0, start)
section_end = text.find('</section>', start) + len('</section>')

with open('scripts/services_current.html', 'w', encoding='utf-8') as out:
    out.write(text[section_start:section_end])

print("Wrote services_current.html successfully")


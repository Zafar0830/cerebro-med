with open('templates/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

start = text.find('id="services"')
end = text.find('</section>', start)
print(text[start-60:end+12])


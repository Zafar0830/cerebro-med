with open('templates/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('queue-booking-form')
start = text.rfind('<section', 0, idx)
print(text[start:start+120])


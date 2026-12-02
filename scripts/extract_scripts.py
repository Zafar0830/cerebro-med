import re

with open('templates/admin.html', encoding='utf-8') as f:
    text = f.read()

# Extract script blocks
scripts = re.findall(r'<script>(.*?)</script>', text, re.DOTALL)
print(f"Found {len(scripts)} script blocks")

for i, s in enumerate(scripts):
    print(f"Script {i}: length {len(s)} chars")
    # write to a temporary file
    with open(f'scratch_script_{i}.js', 'w', encoding='utf-8') as sf:
        sf.write(s)
print("Saved script blocks to scratch_script_*.js")


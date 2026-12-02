import os

for root, dirs, files in os.walk('backend'):
    for file in files:
        if file.endswith('.py'):
            p = os.path.join(root, file)
            with open(p, 'r', encoding='utf-8') as f:
                content = f.read()
                if 'waiting' in content:
                    for i, line in enumerate(content.splitlines(), start=1):
                        if 'waiting' in line and ('select' in line.lower() or 'where' in line.lower() or 'stmt' in line.lower() or '==' in line):
                            print(f"{p}:{i}: {line.strip()}")


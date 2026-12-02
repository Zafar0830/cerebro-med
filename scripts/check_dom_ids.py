import re

with open('templates/admin.html', encoding='utf-8') as f:
    content = f.read()

# Find all getElementById in content
get_ids = set(re.findall(r"getElementById\(['\"]([^'\"]+)['\"]\)", content))
# Find all id="..." in content
actual_ids = set(re.findall(r'id=["\']([^"\']+)["\']', content))

missing = get_ids - actual_ids
print("Missing element IDs referenced in JS:")
for m in sorted(missing):
    print(" -", m)

print("\nTotal getElementById checked:", len(get_ids))


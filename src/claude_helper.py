import os
import sys
from anthropic import Anthropic

api_key = os.environ.get('ANTHROPIC_API_KEY')
if not api_key:
    print("Error: ANTHROPIC_API_KEY not set!")
    sys.exit(1)

client = Anthropic(api_key=api_key)

if len(sys.argv) < 2:
    print("Usage: python claude_helper.py 'your prompt here'")
    sys.exit(1)

prompt = ' '.join(sys.argv[1:])

print(f"\nAsking Claude: {prompt}\n")
print("-" * 50)

message = client.messages.create(
    model="claude-sonnet-4-5-20250929",
    max_tokens=4096,
    messages=[
        {"role": "user", "content": prompt}
    ]
)

for block in message.content:
    if block.type == "text":
        print(block.text)
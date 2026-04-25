import requests
import os

with open('hf_key.txt', 'r') as f:
    hf_api_key = f.read().strip()

API_URL = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell"
headers = {"Authorization": f"Bearer {hf_api_key}"}

def query(payload):
	response = requests.post(API_URL, headers=headers, json=payload)
	return response

print(f"Testing with key: {hf_api_key[:10]}...")
resp = query({"inputs": "A minimalist logo for a biryani brand, flat vector, white background"})
print(f"Status Code: {resp.status_code}")
if resp.status_code != 200:
    print(f"Error: {resp.text}")
else:
    print("Success! Image generated.")

import json

headers=[
  {"name": "Content-Type", "value": "application/json"},
    {"name": "Accept", "value": "application/json"}
]

json_headers=json.dumps(headers)

#print(json_headers)
#print(type(json_headers))

#python_headers=json.loads(json_headers)

#print(python_headers)
#print(type(python_headers))
stored_headers= '[{"name": "Content-Type", "value": "application/json"}]'

headers=json.loads(stored_headers)

print(headers[0]["name"])
print(headers[0]["value"])
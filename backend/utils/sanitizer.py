from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse,unquote
import json, re
def sanitize_headers(headers):
    sensitive_headers=[
        "authorization",
        "cookie",
        "set-cookie",
        "x-api-key"
    ]

    for header in headers:
        if header["name"].lower() in sensitive_headers:
            header["value"]="[REDACTED]"
    return headers

    
def sanitize_url(url):
    parsed_url=urlparse(url)
    query_params= parse_qsl(parsed_url.query)
    sensitive_params = [
    "token",
    "access_token",
    "api_key",
    "key",
    "password",
    "secret",
    "customerid",
    "workspaceid",
    "userid"
]
    

    for index,(key ,value) in enumerate(query_params):
        if key.lower() in sensitive_params:
            query_params[index]=(key,"[REDACTED]")
    #print(query_params)

    sanitize_query = urlencode(query_params)
    sanitized_url = urlunparse(parsed_url._replace(query=sanitize_query))


    return sanitized_url

def sanitize_body(body):
    if not body:
        return body

    try:
        parsed_body = json.loads(body)

    except json.JSONDecodeError:
        decoded_body = unquote(unquote(body))

        try:
            parsed_body = json.loads(decoded_body)

        except json.JSONDecodeError:
            return sanitize_plain_text(decoded_body)

    sanitize_nested_data(parsed_body)

    return json.dumps(parsed_body)
    

def sanitize_nested_data(data):
      sensitive_fields = [
          "password",
          "token",
          "access_token",
          "api_key",
          "secret"
          
      ]
      if isinstance(data,dict):
          for key,value in data.items():
              if key.lower() in sensitive_fields:
                  data[key]="[REDACTED]"
              else:
                  sanitize_nested_data(value)
      elif isinstance(data,list):
          for item in data:
              sanitize_nested_data(item)

      return data

      
def sanitize_plain_text(body):
    body=unquote(body)
    pattern = r'(?i)\b(password|token|access_token|api_key|secret)\b(\s*[:=]\s*|\s+is\s+)([^,;&\n]+)'

    return re.sub(pattern,r'\1\2[REDACTED]',body)



test_headers = [
    {"name": "Authorization", "value": "Bearer abc123"},
    {"name": "Content-Type", "value": "application/json"},
    {"name": "X-API-Key", "value": "secret123"}
]

#test_url= "https://example.com/login?token=abc123&user_id=101"
#answer=sanitize_url(test_url)
#print(answer)

#result = sanitize_headers(test_headers)

#print(result)
'''Testing purposes we are using this'''
#data = {
    #"username": "tester",
    #"users": [
        #[
           # {"password": "pass123"},
           # {"password": "pass456"}
        #]
    #]
#}

#sanitize_nested_data(data)
#print(data)
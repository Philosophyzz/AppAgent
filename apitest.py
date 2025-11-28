import http.client
import json

# 修正了 URL，确保只包含一次完整的路径
conn = http.client.HTTPSConnection("tb.api.mkeai.com")

payload = json.dumps({
   "model": "gemini-pro-latest",
   "stream": False,
   "messages": [
      {
         "role": "user",
         "content": [
            {
               "type": "text",
               "text": "你好，你是谁"
            }
         ]
      }
   ],
   "max_tokens": 4000
})

headers = {
   'Authorization': 'Bearer sk-UllkCBW36xGGCjyYxdnVFesqiO9BBvobg3i6VP1OJXEAabz7',
   'Content-Type': 'application/json'
}

# 确保使用正确的路径
conn.request("POST", "/v1/chat/completions", payload, headers)

# 获取并处理响应
res = conn.getresponse()
data = res.read()
print(data.decode("utf-8"))

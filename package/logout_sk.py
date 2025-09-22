import requests
import json

url = "http://exclusiva.duckdns.org:18011/mge/service.sbr?serviceName=MobileLoginSP.logout&outputType=json"

payload = json.dumps({
  "serviceName": "MobileLoginSP.logout",
  "status": "1",
  "pendingPrinting": "false"
})
headers = {
  'Content-Type': 'application/json'
}

response = requests.request("POST", url, headers=headers, data=payload)

print(response.text)

import requests

r = requests.get("http://info.cern.ch/hypertext/WWW/TheProject.html")
print(r.status_code)
print(r.text)

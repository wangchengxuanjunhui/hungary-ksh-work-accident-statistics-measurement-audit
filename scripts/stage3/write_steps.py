import json
steps = {
  "profile": "default",
  "steps": [
    {"action": "goto", "url": "https://bmjopen.bmj.com/pages/authors/"},
    {"action": "wait", "ms": 10000},
    {"action": "text", "save": "C:/Users/ThinkBook/Desktop/MyAIWork/_src/round027_hungary/stage3/cache_pages/bmjopen_authors_headed.txt"}
  ]
}
open(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round027_hungary\stage3\bw_steps_bmjopen.json","w",encoding="utf-8").write(json.dumps(steps, ensure_ascii=False))

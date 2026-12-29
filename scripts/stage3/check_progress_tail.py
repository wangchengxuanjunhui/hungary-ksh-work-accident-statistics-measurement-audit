from pathlib import Path
p = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\PROGRESS.md")
t = p.read_text(encoding="utf-8")
print("len", len(t), "end", repr(t[-80:]))

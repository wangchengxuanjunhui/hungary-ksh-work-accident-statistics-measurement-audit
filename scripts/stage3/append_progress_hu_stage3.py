from pathlib import Path
p = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\PROGRESS.md")
line = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3\_progress_line_1045.txt").read_text(encoding="utf-8-sig").strip()
print("line_len", len(line), "prefix", line[:40])
t = p.read_text(encoding="utf-8")
if line[:30] in t:
    print("already present, skip")
else:
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write("\n" + line + "\n")
    print("appended")

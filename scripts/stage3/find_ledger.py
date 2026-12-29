import os
root=r"C:\Users\ThinkBook\Desktop\MyAIWork"
for dp,dn,fn in os.walk(root):
    dn[:]=[d for d in dn if d not in ("_cache","_src",".git","node_modules")]
    for f in fn:
        if "投稿台账" in f:
            print(os.path.join(dp,f), os.path.getsize(os.path.join(dp,f)))
PY

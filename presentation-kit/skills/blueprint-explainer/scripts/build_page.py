import sys, pathlib
# usage: build_page.py <runtime/blueprint.js> <scene.js> <scene-id> <out.html>
rt, sc, sid, out = sys.argv[1:5]
def safe(x):
    return x.replace("</" + "script", "<" + "\\/script").replace("<" + "!--", "<" + "\\!--")
R = pathlib.Path(rt).read_text(); S = pathlib.Path(sc).read_text()
O = "<"; C = ">"
html = (O + "!doctype html" + C + O + 'html lang="id"' + C + O + 'head' + C + O + 'meta charset="utf-8"' + C
  + O + "title" + C + sid + O + "/title" + C
  + O + "style" + C + "body{margin:0;background:#0e1622;color:#e4ebf5;font:15px/1.5 ui-monospace,Menlo,monospace}main{max-width:1040px;margin:0 auto;padding:32px 16px}" + O + "/style" + C
  + O + "/head" + C + O + "body" + C + O + "main" + C
  + O + 'blueprint-scene scene="' + sid + '" play="loop" key' + C + O + "/blueprint-scene" + C + O + "/main" + C
  + O + "script" + C + safe(R) + O + "/script" + C
  + O + "script" + C + safe(S) + O + "/script" + C
  + O + "/body" + C + O + "/html" + C)
pathlib.Path(out).write_text(html); print("wrote", out)

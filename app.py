import os, re, json, time, uuid, secrets, unicodedata
from datetime import datetime
from flask import Flask, request, jsonify, render_template

BASE = os.path.realpath(os.environ.get("ROOT", "/data"))
LOG_DIR = os.environ.get("LOG_DIR", "/logs")
os.makedirs(LOG_DIR, exist_ok=True)
app = Flask(__name__)


def sub_root(root):
    """UI에서 고른 루트(BASE 기준 상대경로) -> 실제 경로. BASE 밖이면 BASE."""
    r = os.path.realpath(os.path.join(BASE, (root or "").lstrip("/")))
    return r if os.path.commonpath([r, BASE]) == BASE else BASE


def to_real(line, prefix_from, ROOT):
    """txt 안의 경로 -> 컨테이너 내부 실제 경로. ROOT 밖이면 None."""
    p = line.strip().strip('"')
    if prefix_from and p.startswith(prefix_from):
        p = p[len(prefix_from):]
    real = os.path.realpath(os.path.join(ROOT, p.lstrip("/")))
    if os.path.commonpath([real, ROOT]) != ROOT:
        return None
    return real


def rel(real, ROOT):
    return "/" + os.path.relpath(real, ROOT).replace(os.sep, "/")


def match_rule(folder_rel, rules):
    best = None
    for r in rules:
        f = "/" + r["folder"].strip().strip("/")
        if f == "/":
            f = ""
        if folder_rel == f or folder_rel.startswith(f + "/"):
            if best is None or len(f) > best[0]:
                best = (len(f), r)
    return best[1] if best else None


CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"


def choseong(text):
    """한글 음절은 초성으로, 그 외 문자는 그대로."""
    text = unicodedata.normalize("NFC", text)
    return "".join(CHO[(ord(c) - 0xAC00) // 588] if "가" <= c <= "힣" else c for c in text)


def render_name(rule, stem, parent, n):
    mode = rule.get("mode", "template")
    if mode == "keep":
        return stem
    if mode == "random":
        return uuid.uuid4().hex[: int(rule.get("length") or 12)]
    tpl = rule.get("template") or "{name}"
    tpl = re.sub(r"\{rand(?::(\d+))?\}",
                 lambda m: secrets.token_hex(16)[: int(m.group(1) or 8)], tpl)

    class D(dict):
        def __missing__(self, k):
            return "{" + k + "}"
    return tpl.format_map(D(name=stem, cho=choseong(stem), parent=parent, n=n,
                            date=datetime.now().strftime("%Y%m%d"),
                            uuid=uuid.uuid4().hex))


def make_plan(lines, rules, prefix_from, on_conflict, root="", dirs_mode="skip"):
    ROOT = sub_root(root)
    items, counters, taken = [], {}, set()
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        real = to_real(line, prefix_from, ROOT)
        it = {"src": line, "status": "ok"}
        if real is None:
            it.update(status="error", msg="루트 밖 경로")
        elif os.path.isdir(real) and (dirs_mode != "rename" or real == ROOT):
            it.update(status="dir", msg="폴더라서 변경하지 않음")
        elif not os.path.isfile(real) and not os.path.isdir(real):
            it.update(status="error", msg="파일 없음")
        else:
            d, base = os.path.split(real)
            isdir = os.path.isdir(real)
            it["isdir"] = isdir
            stem, ext = (base, "") if isdir else os.path.splitext(base)
            rule = match_rule(rel(d, ROOT), rules)
            if not rule:
                it.update(status="skip", msg="규칙 없음")
            else:
                key = (id(rule), isdir)
                counters[key] = counters.get(key, int(rule.get("start") or 1) - 1) + 1
                try:
                    new_stem = render_name(rule, stem, os.path.basename(d), counters[key])
                except Exception as e:
                    new_stem = None
                    it.update(status="error", msg=f"양식 오류: {e}")
                if new_stem is not None:
                    new_stem = re.sub(r'[\\/:*?"<>|\x00]', "_", new_stem)
                    dst = os.path.join(d, new_stem + ext)
                    i = 1
                    while (os.path.exists(dst) and dst != real) or dst in taken:
                        if on_conflict == "skip":
                            it.update(status="skip", msg="이름 충돌")
                            break
                        dst = os.path.join(d, f"{new_stem}_{i}{ext}")
                        i += 1
                    if it["status"] == "ok":
                        if dst == real:
                            it.update(status="skip", msg="변경 없음")
                        else:
                            taken.add(dst)
                            it.update(real=real, dst=dst, new=rel(dst, ROOT))
        items.append(it)
    return items


@app.get("/")
def index():
    return render_template("index.html", root=BASE)


@app.get("/api/browse")
def browse():
    p = os.path.realpath(os.path.join(BASE, request.args.get("p", "/").lstrip("/")))
    if os.path.commonpath([p, BASE]) != BASE or not os.path.isdir(p):
        return jsonify(error="bad path"), 400
    dirs = sorted(e.name for e in os.scandir(p) if e.is_dir())
    return jsonify(path=rel(p, BASE) if p != BASE else "/", dirs=dirs)


def parse():
    d = request.get_json()
    return d["text"].splitlines(), d["rules"], d.get("prefix_from", ""), d.get("on_conflict", "suffix"), d.get("root", ""), d.get("dirs_mode", "skip")


@app.post("/api/preview")
def preview():
    items = make_plan(*parse())
    for i in items:
        i.pop("real", None); i.pop("dst", None)
    return jsonify(items=items)


@app.post("/api/apply")
def apply():
    items = make_plan(*parse())
    done, errs = [], []
    # 파일 먼저, 폴더는 깊은 것부터 (상위 폴더 이름이 먼저 바뀌어 경로가 깨지는 것 방지)
    order = sorted((i for i in items if i["status"] == "ok"),
                   key=lambda i: (i.get("isdir", False), -i["real"].count(os.sep)))
    for it in order:
        try:
            os.rename(it["real"], it["dst"])
            done.append({"from": it["real"], "to": it["dst"]})
        except Exception as e:
            errs.append(f'{it["src"]}: {e}')
    bid = time.strftime("%Y%m%d-%H%M%S")
    with open(os.path.join(LOG_DIR, f"{bid}.json"), "w") as f:
        json.dump(done, f, ensure_ascii=False)
    dirs = [it["src"] for it in items if it["status"] == "dir"]
    return jsonify(batch=bid, renamed=len(done), errors=errs, dirs=dirs)


@app.get("/api/batches")
def batches():
    return jsonify(sorted((f[:-5] for f in os.listdir(LOG_DIR) if f.endswith(".json")), reverse=True))


@app.post("/api/undo")
def undo():
    bid = os.path.basename(request.get_json()["batch"])
    path = os.path.join(LOG_DIR, bid + ".json")
    done = json.load(open(path))
    ok, errs = 0, []
    for m in reversed(done):
        try:
            if os.path.exists(m["from"]):
                raise FileExistsError("원래 이름이 이미 존재")
            os.rename(m["to"], m["from"]); ok += 1
        except Exception as e:
            errs.append(f'{m["to"]}: {e}')
    if not errs:
        os.rename(path, path + ".undone")
    return jsonify(restored=ok, errors=errs)

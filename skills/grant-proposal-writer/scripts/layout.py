from functools import lru_cache
import re

from PIL import ImageFont

W, PAD, GAP = 1200, 20, 28
INK, BODY, RULE, WHITE = "#152F43", "#233E4D", "#B7C9CF", "#FFFFFF"
PALETTE = {
    "blue": ("#164C77", "#ECF4FB", "#78A0BC"),
    "teal": ("#096864", "#EAF7F4", "#64A9A2"),
    "amber": ("#885014", "#FFF6E5", "#C89955"),
    "slate": ("#394D65", "#F1F4F8", "#95A6B6"),
}
FONTS = [
    ("msyh.ttc", "msyhbd.ttc"),
    ("/System/Library/Fonts/PingFang.ttc", None),
    ("NotoSansCJK-Regular.ttc", "NotoSansCJK-Bold.ttc"),
    ("NotoSansSC-Regular.ttf", "NotoSansSC-Bold.ttf"),
    ("simhei.ttf", None),
]


def choose_font(path, bold):
    for normal, strong in ([(path, bold)] if path else FONTS):
        try:
            reg = ImageFont.truetype(normal, 24)
        except OSError:
            continue
        try:
            ImageFont.truetype(strong or normal, 24)
        except OSError:
            strong = None
        return normal, strong or normal, reg.getname()[0]
    raise ValueError("Set --font to a CJK .ttf/.ttc/.otf file; optional --bold for titles.")


@lru_cache(None)
def font(size, bold=False):
    return ImageFont.truetype(FONT[int(bold)], size)


def clean(val):
    if not isinstance(val, str) or not val.strip():
        raise ValueError("Supply nonempty text for each label and title.")
    if any(ord(c) < 32 and c not in '\r\n\t' for c in val):
        raise ValueError("Invalid control character in label")
    return val.strip().replace("\t", " ").replace("\r", "")


def lines_for(val, width, size, bold, limit):
    """Keep short Latin tokens intact, respect requested breaks, avoid dangling punctuation."""
    result = []
    f = font(3 * size, bold)
    for raw in clean(val).splitlines():
        start = len(result)
        line = ""
        for token in re.findall(r"[A-Za-z0-9_.%+/-]+|.", raw.strip()):
            if f.getlength(token) > 3 * width:
                raise ValueError(f"Shorten token {token!r} or split it with a newline")
            if f.getlength(line + token) > 3 * width:
                carry = ""
                if line and (token in "、；：，。！？）】》" or line[-1] in "（【《"):
                    carry, line = line[-1], line[:-1]
                if line.strip():
                    result.append(line.strip())
                line = carry + token.lstrip()
            else:
                line += token
        if line.strip():
            result.append(line.strip())
        # Balance a short last line without splitting English tokens or explicit line breaks.
        if len(result)-start >= 2 and f.getlength(result[-1]) < 3*width*.42:
            both = result[-2] + result[-1]
            if re.fullmatch(r"[\u3400-\u9fff]+", both):
                candidates = []
                for cut in range(2, len(both)-1):
                    left, right = both[:cut], both[cut:]
                    w1, w2 = f.getlength(left), f.getlength(right)
                    if max(w1, w2) > 3*width:
                        continue
                    cost = abs(w1-w2) / (3*size)
                    if left[-1] in "的下中" or right[0] in "受对与及和":
                        cost -= 2.5
                    if right[0] in "的下中" or left[-1] in "受对与及和":
                        cost += 4
                    candidates.append((cost, -cut))
                if candidates:
                    cut = -min(candidates)[1]
                    result[-2:] = [both[:cut], both[cut:]]
    if len(result) > limit:
        raise ValueError(f"Shorten label to {limit} line(s) or split the figure: {val}")
    return result


class Scene:
    """Plan native PowerPoint objects for a simple route or a schedule."""
    def __init__(self, title):
        self.items = []
        self.groups = {0: "标题"} if title else {}
        self.boxes = {}
        self.relations = {}
        self.top = PAD
        if title:
            self.text(PAD, 46, W-2*PAD, title, 34, INK, True, align="left")
            self.rect(PAD, 84, W-2*PAD, 3, INK)
            self.top = 112

    def rect(self, x, y, w, h, fill, border=None, parent=None):
        key = f"b{len(self.items)}"
        self.boxes[key] = x, y, w, h
        self.items.append(("box", (key, x, y, w, h, fill, border, parent)))
        return key

    def text(self, x, cy, width, value, size, color, bold=False, parent=None, align="center"):
        label = clean(value)
        if "\n" in label or font(size*3, bold).getlength(label) > 3 * width:
            raise ValueError(f"Text too wide, shorten or split: {label!r}")
        self.items.append(("text", (x, cy, width, label, size, color, bold, parent, align)))

    def arrow(self, a, b, dashed, relation=None):
        ax, ay, aw, ah = self.boxes[a]
        bx, by, bw, _ = self.boxes[b]
        x = ax + aw/2 if aw <= bw else bx + bw/2
        self.items.append(("edge", (x, ay+ah, by, a, b, (x-ax)/aw, (x-bx)/bw, dashed)))
        if relation is not None:
            self.relations[len(self.items)-1] = len(self.items)
            # One short, editable phrase beside each vertical branch.
            self.text(x+24, (ay+ah+by)/2, min(260, min(aw,bw)/2-26),
                      relation, 19, BODY, True, align="left")


def prepare(item, width):
    if isinstance(item, str):
        item = {"title": item}
    if not isinstance(item, dict) or set(item) - {"title", "detail"}:
        raise ValueError("Use a string or {title, detail} per item")
    title = lines_for(item["title"], width-44, 27, True, 3)
    sub = lines_for(item["detail"], width-44, 23, False, 4) if item.get("detail") else []
    height = len(title)*38 + (8 + 34*len(sub) if sub else 0)
    return title, sub, height


def diagram(doc):
    if set(doc) - {"rows", "title"}:
        raise ValueError("Diagram accepts title and rows")
    scene = Scene(doc.get("title"))
    y = scene.top
    prev = []
    rows = doc["rows"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected nonempty rows")
    for i, row in enumerate(rows):
        if not isinstance(row, dict) or set(row)-{"label", "items", "tone", "link", "relation"}:
            raise ValueError("Rows accept label, items, tone, link, relation")
        nodes = row["items"]
        n = len(nodes)
        if not isinstance(nodes, list) or not 1 <= n <= 3:
            raise ValueError("Use 1 to 3 items in a row")
        color, pale, border = PALETTE[row.get("tone", "blue")]
        link = row.get("link", "none")
        if link not in ("solid", "dashed", "none") or (i == 0 and link != "none"):
            raise ValueError("Use solid, dashed or none for incoming links, none for first row")
        if link == "none" and "relation" in row:
            raise ValueError("A relation requires an incoming arrow")
        if i:
            y += 56 if link != "none" else 22
        label = lines_for(row["label"], 150, 25, True, 3)
        x0 = 216
        width = (W-PAD-x0-(n-1)*GAP)/n
        blocks = [prepare(item, width) for item in nodes]
        h = max(98, 42 + max(c[2] for c in blocks), 32 + 36*len(label))
        scene.groups[len(scene.items)] = f"{i+1} · {row['label']}"
        tab = scene.rect(PAD, y, 172, h, color)
        for k, s in enumerate(label):
            scene.text(PAD+8, y+h/2+(k-(len(label)-1)/2)*36, 156, s, 25, WHITE, True, tab)
        curr = []
        for j, (title, detail, height) in enumerate(blocks):
            x = x0 + j*(width+GAP)
            box = scene.rect(x, y, width, h, pale, border)
            curr.append(box)
            pos = y+(h-height)/2
            for s in title:
                scene.text(x+10, pos+19, width-20, s, 27, color, True, box)
                pos += 38
            pos += 8
            for s in detail:
                scene.text(x+10, pos+17, width-20, s, 23, BODY, False, box)
                pos += 34
        if link != "none":
            m = len(prev)
            if m != n and min(m,n) > 1:
                raise ValueError("Ambiguous many-to-many link: specify an actual merge step or leave unconnected.")
            count = max(m,n)
            phrases = row.get("relation")
            if not isinstance(phrases, list):
                phrases = [phrases]*count
            if len(phrases) != count:
                raise ValueError("Supply one relation per incoming arrow")
            for j, phrase in enumerate(phrases):
                if "relation" in row:
                    phrase = clean(phrase)
                scene.arrow(prev[j % m], curr[j % n], link == "dashed", phrase)
        prev = curr
        y += h
    scene.height = y + PAD
    return scene


def schedule(doc):
    if set(doc) - {"title", "periods", "tasks"}:
        raise ValueError("Schedule accepts title, periods and tasks")
    scene = Scene(doc.get("title"))
    periods, tasks = doc["periods"], doc["tasks"]
    if not isinstance(periods, list) or not 1 <= len(periods) <= 12 or not isinstance(tasks, list) or not tasks:
        raise ValueError("Supply 1–12 periods and nonempty tasks")
    left = 432
    step = (W-PAD-left)/len(periods)
    y = scene.top
    scene.groups[len(scene.items)] = "1 · 时段"
    head = scene.rect(PAD, y, W-PAD*2, 68, INK)
    scene.text(PAD+22, y+34, left-64, "研究任务", 25, WHITE, True, head, "left")
    for i, name in enumerate(periods):
        scene.text(left+i*step+4, y+34, step-8, name, 22, WHITE, True, head)
    y += 68
    for i, task in enumerate(tasks):
        if not isinstance(task, dict) or set(task)-{"name", "start", "end", "tone"}:
            raise ValueError("Tasks accept name, start, end and tone")
        a, b = task["start"], task["end"]
        if type(a) is not int or type(b) is not int or not 1 <= a <= b <= len(periods):
            raise ValueError("Invalid task period, use inclusive indices starting from 1")
        name = lines_for(task["name"], left-76, 24, False, 3)
        h = max(82, 30+34*len(name))
        scene.groups[len(scene.items)] = f"{i+2} · {task['name']}"
        group = scene.rect(PAD, y, W-2*PAD, h, WHITE if i%2 == 0 else "#F2F6F8")
        for k, line in enumerate(name):
            scene.text(PAD+22, y+h/2+(k-(len(name)-1)/2)*34, left-64, line, 24, INK, False, group, "left")
        for j in range(len(periods)+1):
            scene.rect(min(left+j*step-1, W-PAD-2), y, 2, h, RULE, parent=group)
        scene.rect(left+(a-1)*step+6, y+h/2-15, step*(b-a+1)-12, 30, PALETTE[task.get("tone","teal")][0], parent=group)
        scene.rect(PAD, y+h-1, W-2*PAD, 1, RULE, parent=group)
        y += h
    scene.height = y + PAD
    return scene


def fit_text(text, w, h, size, bold, shape):
    if shape == 'diamond':
        w, h = w*.69, h*.63
    for fs in range(size, max(13, size-5), -1):
        try:
            lines = lines_for(text, w-12, fs, bold, 6)
        except ValueError:
            continue
        if len(lines)*1.26*fs <= h-2:
            return lines, fs
    raise ValueError(f"Shorten label or enlarge box ({w:g} by {h:g}): {text}")

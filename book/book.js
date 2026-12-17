// Fits programs and what Fixpt printed to the width of their column.
//
// An S-expression too long for its line is laid out again, indented the
// way an editor for Lisp would: a special form's body two columns in, a
// call's arguments under its first argument. And a line of
// `: type ! effect` that does not fit breaks before the `!` first.
//
// The chapters hold the text as it was written and as Fixpt printed it;
// without this script the page shows that, scrolled or wrapped.

// How many of a form's arguments stay up on its first line; the rest are
// its body. Anything not named here is laid out as a call.
const SPECIAL = {
  "define": 2, "define*": 2, "define-type": 1, "define-datatype": 1,
  "lambda": 1, "plambda": 1, "poly": 1,
  "let": 1, "letrec": 1, "letregion": 1, "letfreeze": 1,
  "par": 1, "tagcase": 1,
  "with": 1, "module": 0, "define-generative": 2, "dlambda": 1,
};

// --- reading ---------------------------------------------------------

// The data in `src`, each with where it began and ended. Throws on a
// comment inside a datum, or anything else it does not understand.
function read(src) {
  let i = 0;
  const n = src.length;
  const space = (top) => {
    for (;;) {
      while (i < n && /\s/.test(src[i])) i++;
      if (src[i] !== ";") return;
      if (!top) throw new Error("comment");
      while (i < n && src[i] !== "\n") i++;
    }
  };
  const datum = () => {
    const start = i;
    let prefix = "";
    for (;;) {
      const m = /^(?:'|`|,@|,|#\d+=)/.exec(src.slice(i, i + 8));
      if (!m) break;
      prefix += m[0];
      i += m[0].length;
    }
    if (src[i] === "(") {
      i++;
      const items = [];
      for (;;) {
        space(false);
        if (i >= n) throw new Error("unclosed");
        if (src[i] === ")") { i++; break; }
        items.push(datum());
      }
      const flat = prefix + "(" + items.map((x) => x.flat).join(" ") + ")";
      return { items, prefix, flat, start, end: i };
    }
    const from = i;
    if (src[i] === '"') {
      i++;
      while (i < n && src[i] !== '"') i += src[i] === "\\" ? 2 : 1;
      i++;
    } else if (src.startsWith("#<", i)) {
      while (i < n && src[i] !== ">") i++;
      i++;
    } else {
      while (i < n && !/[\s()";]/.test(src[i])) i++;
    }
    if (i === from || i > n) throw new Error("no datum");
    return { flat: prefix + src.slice(from, i), start, end: i };
  };
  const all = [];
  for (;;) {
    space(true);
    if (i >= n) return all;
    all.push(datum());
  }
}

function readOne(text) {
  try {
    const all = read(text);
    return all.length === 1 && all[0].start === 0 ? all[0] : null;
  } catch (e) {
    return null;
  }
}

// --- laying out ------------------------------------------------------

const widest = (lines) => Math.max(...lines.map((l) => l.length));

// The lines of `node`, whose first line starts at column `col` and whose
// last is followed by `trail` closing parentheses. `mode` is "code" for a
// program, "type" for a type or an effect, "data" for a value.
let breaks = 0; // how many lists `lay` has had to break

function lay(node, col, trail, W, mode) {
  if (!node.items || !node.items.length || col + node.flat.length + trail <= W) return [node.flat];
  breaks++;
  if (mode === "code" && /['`]/.test(node.prefix)) mode = "data";
  const open = node.prefix + "(";
  const [head, ...args] = node.items;
  const atoms = node.items.every((x) => !x.items);

  // Put `items` after what is in `lines`, each on a line of its own at
  // column `at`; or, filling, as many to a line as fit.
  const rest = (lines, items, at, fill) => {
    let broke = false;
    items.forEach((item, k) => {
      const t = k === items.length - 1 ? trail + 1 : 0;
      const last = lines[lines.length - 1];
      if (fill && !broke && last.length + 1 + item.flat.length + t <= W) {
        lines[lines.length - 1] = last + " " + item.flat;
        return;
      }
      const sub = lay(item, at, t, W, mode);
      lines.push(" ".repeat(at) + sub[0], ...sub.slice(1));
      broke = sub.length > 1;
    });
    lines[lines.length - 1] += ")";
    return lines;
  };
  const first = (item, at, t) => {
    const sub = lay(item, at, t, W, mode);
    return [" ".repeat(col) + open + sub[0], ...sub.slice(1)];
  };
  const done = (lines) => [lines[0].slice(col), ...lines.slice(1)];

  // Data, or a list whose head is itself a list: one column in.
  if (mode === "data" || head.items) {
    const lines = first(head, col + open.length, args.length ? 0 : trail + 1);
    return done(rest(lines, args, col + open.length, mode !== "code" || atoms));
  }

  // A special form: its first arguments up beside it, its body two in.
  if (mode !== "data" && head.flat in SPECIAL) {
    const up = SPECIAL[head.flat];
    const lines = [" ".repeat(col) + open + head.flat];
    args.forEach((item, k) => {
      const t = k === args.length - 1 ? trail + 1 : 0;
      const last = lines[lines.length - 1];
      if (k < up && last.length + 1 + item.flat.length + t <= W) {
        lines[lines.length - 1] = last + " " + item.flat;
        return;
      }
      const at = col + (k < up ? 4 : 2);
      const before = breaks;
      const sub = lay(item, at, t, W, mode);
      if (k < up && item.items && item.items[0].items && last.length + 9 <= W) {
        // A list of bindings or parameters starts beside the head, unless
        // it is broken less on a line of its own.
        const below = breaks - before;
        breaks = before;
        const beside = lay(item, last.length + 1, t, W, mode);
        if (breaks - before <= below) {
          lines[lines.length - 1] = last + " " + beside[0];
          lines.push(...beside.slice(1));
          return;
        }
        breaks = before + below;
      }
      lines.push(" ".repeat(at) + sub[0], ...sub.slice(1));
    });
    lines[lines.length - 1] += ")";
    return done(lines);
  }

  // A call: the arguments under the first one, or all of them two
  // columns in from the head; whichever fits, and breaks less within.
  const fill = mode !== "code" || atoms;
  const under = col + open.length + head.flat.length + 1;
  const before = breaks;
  let a = null, broke = 0;
  if (args.length && under + 8 <= W) {
    const sub = lay(args[0], under, args.length === 1 ? trail + 1 : 0, W, mode);
    a = [" ".repeat(col) + open + head.flat + " " + sub[0], ...sub.slice(1)];
    a = rest(a, args.slice(1), under, fill && sub.length === 1);
    broke = breaks - before;
    if (!broke && widest(a) <= W) return done(a);
    breaks = before;
  }
  let b = [" ".repeat(col) + open + head.flat];
  if (fill && args.length > 1) {
    const sub = lay(args[0], col + 2, 0, W, mode);
    b.push(" ".repeat(col + 2) + sub[0], ...sub.slice(1));
    b = rest(b, args.slice(1), col + 2, sub.length === 1);
  } else {
    b = rest(b, args, col + 2, false);
  }
  const over = (lines) => Math.max(widest(lines) - W, 0);
  const cost = (lines, n) => [over(lines), n, lines.length];
  const less = (x, y) => x.find((v, k) => v !== y[k]) < y.find((v, k) => v !== x[k]);
  if (a && !less(cost(b, breaks - before), cost(a, broke))) {
    breaks = before + broke;
    return done(a);
  }
  return done(b);
}

// `lead` and then `node`, the later lines set in to match.
function after(lead, node, W, mode) {
  const lines = lay(node, lead.length, 0, W, mode);
  return [lead + lines[0], ...lines.slice(1)];
}

// --- the two kinds of block ------------------------------------------

function program(text, W) {
  let forms;
  try {
    forms = read(text);
  } catch (e) {
    return text;
  }
  let out = "", at = 0;
  for (const form of forms) {
    const source = text.slice(form.start, form.end);
    const fits = source.split("\n").every((l) => l.length <= W);
    out += text.slice(at, form.start) + (fits ? source : lay(form, 0, 0, W, "code").join("\n"));
    at = form.end;
  }
  return out + text.slice(at);
}

function printed(text, W) {
  return text.split("\n").map((line) => {
    if (line.length <= W || line.startsWith("fixpt:") || line.startsWith("! ")) return line;
    const m = /^((?:\S+ )?: )(.*) ! (.*)$/.exec(line);
    if (m) {
      const [, lead, t, e] = m;
      const type = readOne(t), effect = readOne(e);
      if (!type || !effect) return line;
      const name = lead.length > 14 ? [lead.slice(0, -3)] : [];
      const ty = after(name.length ? "  : " : lead, type, W, "type");
      const eff = after(name.length ? "  ! " : "! ", effect, W, "type");
      return [...name, ...ty, ...eff].join("\n");
    }
    const value = readOne(line);
    return value ? lay(value, 0, 0, W, "data").join("\n") : line;
  }).join("\n");
}

// --- fitting ---------------------------------------------------------

// How many characters fit on a line of `pre`.
function columns(pre) {
  const probe = document.createElement("span");
  probe.textContent = "0".repeat(50);
  probe.style.visibility = "hidden";
  probe.style.position = "absolute";
  probe.style.whiteSpace = "pre";
  pre.append(probe);
  const each = probe.getBoundingClientRect().width / 50;
  probe.remove();
  const style = getComputedStyle(pre);
  const room = pre.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
  return each > 0 ? Math.floor(room / each + 0.01) : 80;
}

// The lines of `out` that belong to each form of `forms`: for a
// definition its line (a datatype's, one for each thing it makes), for an
// expression its `: type ! effect` and then its value, or how it failed.
// Null where the two do not match up that way.
function groups(forms, out) {
  const lines = out.split("\n");
  if (lines.some((l) => l.startsWith("fixpt:"))) return null;
  const all = [];
  let at = 0;
  for (const form of forms) {
    const head = form.items && form.items[0] && !form.items[0].items ? form.items[0].flat : "";
    let take, notes = 0;
    while (at + notes < lines.length && lines[at + notes].startsWith(";")) notes++; // Fixpt's remarks
    at += notes;
    if (head.startsWith("define")) {
      take = head === "define-datatype" ? form.items.length - 2 : head === "define-type" ? 0 : 1;
    } else {
      if (at >= lines.length || !lines[at].startsWith(": ")) return null;
      take = at + 1 < lines.length ? 2 : 1;
    }
    if (take < 0 || at + take > lines.length) return null;
    all.push(lines.slice(at - notes, at + take).join("\n"));
    at += take;
  }
  return at === lines.length ? all : null;
}

const blocks = [...document.querySelectorAll("pre.fx, pre.out")].map((pre) => [pre, pre.textContent]);

// Where a frame sets a program beside what it printed, and the program
// is several forms, each form is a row, level with what was said of it.
function rows(k, W, W2) {
  const [fx, text] = blocks[k];
  const next = blocks[k + 1];
  if (!fx.classList.contains("fx") || !next || !next[0].classList.contains("out")) return false;
  const frame = fx.closest(".frame");
  if (!frame || next[0].closest(".frame") !== frame) return false;
  if (getComputedStyle(fx.parentElement).display !== "contents") return false;
  let forms;
  try {
    forms = read(text);
  } catch (e) {
    return false;
  }
  if (forms.length < 2 || text.slice(0, forms[0].start).trim()) return false;
  const said = groups(forms, next[1]);
  if (!said) return false;
  const sources = forms.map((f, n) => text.slice(f.start, n + 1 < forms.length ? forms[n + 1].start : text.length).trimEnd());
  const fill = (pre, texts) => {
    pre.textContent = "";
    return texts.map((t) => {
      const row = document.createElement("span");
      row.className = "row";
      row.textContent = t;
      pre.append(row);
      return row;
    });
  };
  const left = fill(fx, sources.map((t) => program(t, W)));
  const right = fill(next[0], said.map((t) => printed(t, W2)));
  left.forEach((row, n) => {
    const tall = Math.max(row.getBoundingClientRect().height, right[n].getBoundingClientRect().height);
    row.style.minHeight = right[n].style.minHeight = tall + "px";
  });
  return true;
}

function fit() {
  // Measure with the text as it was written, then set them all.
  for (const [pre, text] of blocks) pre.textContent = text;
  const widths = blocks.map(([pre]) => Math.max(columns(pre), 20));
  for (let k = 0; k < blocks.length; k++) {
    const [pre, text] = blocks[k];
    if (rows(k, widths[k], widths[k + 1])) k++;
    else pre.textContent = pre.classList.contains("fx") ? program(text, widths[k]) : printed(text, widths[k]);
  }
}

fit();
let pending = 0, was = window.innerWidth;
window.addEventListener("resize", () => {
  if (window.innerWidth === was) return;
  was = window.innerWidth;
  clearTimeout(pending);
  pending = setTimeout(fit, 100);
});
if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);

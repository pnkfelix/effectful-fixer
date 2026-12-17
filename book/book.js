// In what Fixpt printed, let a line of `: type ! effect` break before the
// `!` when the two do not fit on one line, rather than inside either.
// Without this script the page is the same, less that preference.
for (const pre of document.querySelectorAll("pre.out")) {
  const lines = pre.textContent.split("\n");
  pre.textContent = "";
  lines.forEach((line, i) => {
    if (i) pre.append("\n");
    const bang = line.lastIndexOf(" ! ");
    if (bang < 0 || !/^(\S+ )?: /.test(line) || line.startsWith("fixpt:")) {
      pre.append(line);
      return;
    }
    for (const [cls, text] of [["ty", line.slice(0, bang)], ["eff", line.slice(bang + 1)]]) {
      const span = document.createElement("span");
      span.className = cls;
      span.textContent = text;
      pre.append(span, cls === "ty" ? " " : "");
    }
  });
}

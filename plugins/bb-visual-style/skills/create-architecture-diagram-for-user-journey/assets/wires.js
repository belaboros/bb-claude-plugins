/* Draws straight connector lines between diagram boxes, from their real positions.
   Paste verbatim into a script element after the .screen element, preceded by a
   script element that declares the connectors:

       const WIRES = [
         ["actor", "core"],                 // [fromId, toId]
         ["core", "svc-payment", "now"],    // "now": the one live connector (dashed accent)
         ["svc-payment", "ext-stripe"],
       ];

   (This comment must never contain a literal closing script tag: it would end the
   inline script early.)

   Each line runs from the right edge of the left box to the left edge of the right box.
   Ends are fanned toward each other (straight across for "now" when the boxes overlap
   vertically). A wire touching anything inside a `.off` element is dimmed automatically.
   Needs `<svg class="wires"></svg>` as a child of `.screen`. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const PAD = 12;   // keep line ends this far from a box's top/bottom edge
  const FAN = 0.75; // 1 = start level with the target, 0 = start at the source's center

  function draw() {
    const screen = document.querySelector(".screen");
    const svg = screen && screen.querySelector("svg.wires");
    if (!svg) return;
    const s = screen.getBoundingClientRect();
    svg.setAttribute("width", s.width);
    svg.setAttribute("height", s.height);
    svg.replaceChildren();
    const wires = (window.WIRES || (typeof WIRES !== "undefined" ? WIRES : [])).slice()
      .sort((a, b) => (a[2] === "now") - (b[2] === "now")); // live wire on top
    const clamp = (v, r) => Math.min(Math.max(v, r.top + PAD), r.bottom - PAD);
    for (const [from, to, kind] of wires) {
      const ea = document.getElementById(from), eb = document.getElementById(to);
      if (!ea || !eb) { console.warn("wires: missing element", from, to); continue; }
      let a = ea.getBoundingClientRect(), b = eb.getBoundingClientRect();
      if (b.left < a.left) [a, b] = [b, a];
      const now = kind === "now";
      const ca = (a.top + a.bottom) / 2;
      const yb = clamp((b.top + b.bottom) / 2, b);
      const ya = clamp(ca + (yb - ca) * (now ? 1 : FAN), a);
      const yb2 = now ? clamp(ya, b) : yb;
      const l = document.createElementNS(NS, "line");
      l.setAttribute("x1", a.right - s.left); l.setAttribute("y1", ya - s.top);
      l.setAttribute("x2", b.left - s.left);  l.setAttribute("y2", yb2 - s.top);
      const off = ea.closest(".off") || eb.closest(".off");
      l.setAttribute("class", now ? "wire-now" : "wire" + (off ? " off" : ""));
      svg.appendChild(l);
    }
  }
  draw();
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(draw);
  window.addEventListener("resize", draw);
})();

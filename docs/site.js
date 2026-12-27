// Photo viewer for the gallery pages. Each set is one piece.
(function () {
  const sets = document.querySelectorAll(".set");
  if (!sets.length) return;

  const box = document.createElement("dialog");
  box.className = "viewer";
  box.innerHTML =
    '<div class="stage"><img alt="">' +
    '<button class="prev" aria-label="Previous photo">‹</button>' +
    '<button class="next" aria-label="Next photo">›</button></div>' +
    '<div class="thumbs"></div>' +
    '<button class="close" aria-label="Close">×</button>';
  document.body.appendChild(box);

  const stage = box.querySelector(".stage");
  const big = stage.querySelector("img");
  big.draggable = false;
  const strip = box.querySelector(".thumbs");
  const prev = box.querySelector(".prev");
  const next = box.querySelector(".next");
  let photos = [];
  let label = "";
  let at = 0;

  function show(i) {
    at = (i + photos.length) % photos.length;
    big.src = photos[at];
    big.alt = label + ", photo " + (at + 1) + " of " + photos.length;
    [...strip.children].forEach((b, n) => {
      if (n === at) {
        b.setAttribute("aria-current", "true");
        strip.scrollTo({ left: b.offsetLeft - (strip.clientWidth - b.clientWidth) / 2, behavior: "smooth" });
      } else {
        b.removeAttribute("aria-current");
      }
    });
  }

  function open(set) {
    photos = [...set.querySelectorAll("a")].map((a) => a.href);
    label = set.dataset.label;
    const many = photos.length > 1;
    prev.hidden = next.hidden = strip.hidden = !many;
    strip.replaceChildren(
      ...photos.map((src, n) => {
        const b = document.createElement("button");
        const t = document.createElement("img");
        t.src = src.replace(/\.jpg$/, "-s.jpg");
        t.alt = "Photo " + (n + 1);
        b.appendChild(t);
        b.onclick = () => show(n);
        return b;
      })
    );
    box.showModal();
    show(0);
  }

  sets.forEach((set) =>
    set.querySelector(".shot").addEventListener("click", (e) => {
      e.preventDefault();
      open(set);
    })
  );

  box.querySelector(".close").onclick = () => box.close();
  prev.onclick = () => show(at - 1);
  next.onclick = () => show(at + 1);
  box.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") show(at - 1);
    if (e.key === "ArrowRight") show(at + 1);
  });

  let startX = null;
  stage.addEventListener("pointerdown", (e) => { startX = e.clientX; });
  stage.addEventListener("pointerup", (e) => {
    if (startX !== null && Math.abs(e.clientX - startX) > 50 && photos.length > 1) {
      show(at + (e.clientX < startX ? 1 : -1));
    }
    startX = null;
  });
})();

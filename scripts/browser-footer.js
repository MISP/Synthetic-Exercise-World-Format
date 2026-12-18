// Each standalone page keeps a guide and repository link even when copied on its own.
(() => {
  const footer = document.currentScript.previousElementSibling;
  // Only the published copy has a book generation date.
  const generated = null;
  if (generated) {
    const stamp = document.createElement('span');
    stamp.textContent = 'Generated ' + generated;
    footer.querySelector('.nacre-project').append(stamp);
  }
  const guide = footer.querySelector('[data-book]');
  const book = 'https://misp.github.io/Synthetic-Exercise-World-Format/';
  guide.href = book + guide.dataset.book;
  const nav = document.createElement('nav');
  nav.setAttribute('aria-label', 'Nacre navigation');
  for (const [label, href] of [
    ['Book home', book + 'index.html'],
    ['Atlas', '../geography/atlas.html'],
    ['Explorer', '../relationships/explorer.html'],
    ['Pivotick', '../relationships/pivotick.html'],
    ['Exercise guides', book + 'index.html#world-extensions'],
    ['Download PDF', book + 'synthetic-exercise-world.pdf'],
  ]) {
    const link = document.createElement('a');
    link.href = href;
    link.textContent = label;
    if (link.pathname === location.pathname) link.setAttribute('aria-current', 'page');
    nav.append(link);
  }
  footer.querySelector('.nacre-context').after(nav);
})();

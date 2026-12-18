// Each standalone page keeps a guide and repository link even when copied on its own.
(() => {
  const footer = document.currentScript.previousElementSibling;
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

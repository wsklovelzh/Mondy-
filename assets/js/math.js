document.addEventListener('DOMContentLoaded', () => {
  const prose = document.querySelector('.prose');
  if (!prose || !window.renderMathInElement) return;
  renderMathInElement(prose, {
    delimiters: [
      { left: '$$', right: '$$', display: true },
      { left: '$', right: '$', display: false },
    ],
    ignoredTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'],
    throwOnError: false,
  });
});

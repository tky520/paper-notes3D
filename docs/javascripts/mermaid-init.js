(function () {
  function init() {
    if (!window.mermaid) return;
    window.mermaid.initialize({ startOnLoad: false, theme: 'default' });
    window.mermaid.run({ querySelector: '.mermaid' });
  }

  // Material 的 instant navigation 会替换 DOM，mermaid 需要在每次切换后重新渲染
  if (window.document$) {
    window.document$.subscribe(init);
  } else {
    document.addEventListener('DOMContentLoaded', init);
  }
})();

window.MathJax = {
  tex: {
    inlineMath: [['\\(', '\\)'], ['$', '$']],
    displayMath: [['\\[', '\\]'], ['$$', '$$']],
    processEscapes: true
  },
  chtml: {
    fontURL: '/paper-notes3D/javascripts/mathjax-fonts/woff-v2'
  }
};

// Material 的 instant navigation 用 XHR 替换 DOM，MathJax 只会在首次加载时排版一次。
// 每次页面切换后重新排版（document$ 由 Material bundle 暴露）。
if (window.document$) {
  window.document$.subscribe(function () {
    if (window.MathJax && window.MathJax.typesetPromise) {
      window.MathJax.typesetPromise();
    }
  });
}

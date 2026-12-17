/* 顶栏「全部会议」下拉菜单（对齐 papernotes.org 的交互） */
(function () {
  "use strict";

  function bind() {
    var toggle = document.querySelector(".pn-conferences__toggle");
    var menu = document.getElementById("pn-conferences-list");
    if (!toggle || !menu || toggle.getAttribute("data-bound") === "1") return;
    toggle.setAttribute("data-bound", "1");

    function setOpen(open) {
      if (open) menu.removeAttribute("hidden");
      else menu.setAttribute("hidden", "");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    }

    toggle.addEventListener("click", function (e) {
      e.preventDefault();
      e.stopPropagation();
      setOpen(menu.hasAttribute("hidden"));
    });

    document.addEventListener("click", function (e) {
      if (menu.hasAttribute("hidden")) return;
      if (menu.contains(e.target) || toggle.contains(e.target)) return;
      setOpen(false);
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") setOpen(false);
    });
  }

  /* Material 的 instant navigation 只替换正文，header 常驻；
     subscribe 可保证首次加载与后续切换后都绑定一次。 */
  if (typeof document$ !== "undefined") {
    document$.subscribe(bind);
  } else if (document.readyState !== "loading") {
    bind();
  } else {
    document.addEventListener("DOMContentLoaded", bind);
  }
})();

(() => {
  // 仅在首次切换到该草稿标签页时，自动滚到底部封面/发布区；用户一旦手动滚轮或按键，立刻让权。
  let done = false;
  let started = false;
  let userInteracted = false;

  const stopOnUserAction = () => {
    userInteracted = true;
  };
  window.addEventListener("wheel", stopOnUserAction, { passive: true, capture: true });
  window.addEventListener("touchstart", stopOnUserAction, { passive: true, capture: true });
  window.addEventListener("keydown", (e) => {
    if (["ArrowUp", "ArrowDown", "PageUp", "PageDown", "Home", "End", "Space"].includes(e.code)) {
      userInteracted = true;
    }
  }, { capture: true });

  const host = location.hostname;

  // 各平台底部「封面/发布设置区」特征文案（按优先级）
  const keywordMap = [
    { match: "baijiahao.baidu.com", keys: ["封面", "文章设置", "发布"] },
    { match: "mp.toutiao.com", keys: ["展示封面", "封面", "预览并发布"] },
    { match: "member.bilibili.com", keys: ["设置封面", "封面", "专栏分类", "提交文章"] },
    { match: "zhuanlan.zhihu.com", keys: ["发布设置", "添加封面", "投稿至专栏"] },
    { match: "mp.weixin.qq.com", keys: ["封面和摘要", "选封面", "发表"] }
  ];

  const platformKeys =
    (keywordMap.find((item) => host.includes(item.match)) || {}).keys || ["封面", "发布"];

  function isVisible(el) {
    if (!el || el.nodeType !== 1) return false;
    const rect = el.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return false;
    const style = window.getComputedStyle(el);
    return style.display !== "none" && style.visibility !== "hidden" && style.opacity !== "0";
  }

  function findTargetElement() {
    const candidates = document.querySelectorAll("label, span, div, h2, h3, h4, p, button");
    for (const key of platformKeys) {
      let best = null;
      let bestTop = -1;
      for (const el of candidates) {
        if (el.children.length > 2) continue;
        const text = (el.textContent || "").trim();
        if (!text || text.length > 20) continue;
        if (text === key || (text.includes(key) && text.length <= key.length + 4)) {
          if (!isVisible(el)) continue;
          const top = el.getBoundingClientRect().top + window.scrollY;
          // 优先选页面靠下位置的封面/设置区（避开顶部工具栏同名按钮）
          if (top > bestTop) {
            bestTop = top;
            best = el;
          }
        }
      }
      if (best && bestTop > 260) return best;
    }
    return null;
  }

  function scrollAllScrollableContainersToBottom() {
    // 1. 滚主窗口
    const docEl = document.scrollingElement || document.documentElement;
    if (docEl && docEl.scrollHeight > window.innerHeight + 120) {
      window.scrollTo({ top: docEl.scrollHeight, behavior: "smooth" });
    }
    // 2. 兼容使用内部滚动容器的后台编辑器（如 B站 / 公众号 / 百家号）
    let deepest = null;
    let maxDiff = 180;
    const all = document.querySelectorAll("div, main, section");
    for (const el of all) {
      const diff = el.scrollHeight - el.clientHeight;
      if (diff <= maxDiff || el.clientHeight < 300) continue;
      const oy = window.getComputedStyle(el).overflowY;
      if (oy === "auto" || oy === "scroll") {
        maxDiff = diff;
        deepest = el;
      }
    }
    if (deepest) {
      deepest.scrollTo({ top: deepest.scrollHeight, behavior: "smooth" });
    }
  }

  function scrollToCoverAndPublish() {
    if (userInteracted) return;
    const target = findTargetElement();
    if (target) {
      target.scrollIntoView({ behavior: "smooth", block: "center" });
    } else {
      scrollAllScrollableContainersToBottom();
    }
  }

  function startOnce() {
    if (started || done || userInteracted) return;
    if (document.visibilityState !== "visible") return;
    started = true;

    let attempts = 0;
    const maxAttempts = 20; // 最多等 10 秒让异步正文和图片加载完
    const timer = setInterval(() => {
      if (userInteracted || done) {
        clearInterval(timer);
        return;
      }
      attempts++;
      const target = findTargetElement();
      const docEl = document.scrollingElement || document.documentElement;
      const tallEnough = docEl && docEl.scrollHeight > window.innerHeight + 200;

      if (target || (tallEnough && attempts >= 5) || attempts >= maxAttempts) {
        clearInterval(timer);
        // 首次滚动到封面/发布区
        scrollToCoverAndPublish();
        // 图片延迟撑高页面时，1.5 秒后再微调一次（若用户已手动滚动则不干扰）
        setTimeout(() => {
          if (!userInteracted) {
            scrollToCoverAndPublish();
          }
          done = true;
        }, 1500);
      }
    }, 500);
  }

  if (document.visibilityState === "visible") {
    setTimeout(startOnce, 800);
  }
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible" && !done) {
      setTimeout(startOnce, 400);
    }
  });
})();

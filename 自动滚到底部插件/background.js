// 当真正带 pgc_id 的今日头条草稿页打开时，自动关闭 Wechatsync 推送期间残留的空白头条辅助标签页
const TOUTIAO_PUBLISH_PREFIX = "https://mp.toutiao.com/profile_v4/graphic/publish";

function isRealToutiaoDraft(url) {
  return typeof url === "string" && url.startsWith(TOUTIAO_PUBLISH_PREFIX) && url.includes("pgc_id=");
}

function isBlankToutiaoHelper(url) {
  if (typeof url !== "string" || !url.startsWith(TOUTIAO_PUBLISH_PREFIX)) return false;
  return !url.includes("pgc_id=");
}

async function cleanupBlankToutiaoHelpers(activeDraftTabId) {
  try {
    const tabs = await chrome.tabs.query({ url: "https://mp.toutiao.com/profile_v4/graphic/publish*" });
    for (const tab of tabs) {
      if (tab.id && tab.id !== activeDraftTabId && isBlankToutiaoHelper(tab.url)) {
        await chrome.tabs.remove(tab.id).catch(() => {});
      }
    }
  } catch (_) {
    // 忽略瞬时标签已关闭错误
  }
}

chrome.tabs.onCreated.addListener((tab) => {
  const url = tab.pendingUrl || tab.url || "";
  if (isRealToutiaoDraft(url)) {
    cleanupBlankToutiaoHelpers(tab.id);
  }
});

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  const url = changeInfo.url || (tab && tab.url) || "";
  if ((changeInfo.url || changeInfo.status === "loading" || changeInfo.status === "complete") && isRealToutiaoDraft(url)) {
    cleanupBlankToutiaoHelpers(tabId);
  }
});

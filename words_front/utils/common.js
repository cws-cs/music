function formatTime(seconds) {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

function formatNumber(num) {
  if (num >= 100000000) {
    return (num / 100000000).toFixed(1) + '亿';
  } else if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万';
  }
  return num.toString();
}

function debounce(func, wait) {
  let timeout = null;
  return function(...args) {
    clearTimeout(timeout);
    timeout = setTimeout(() => func.apply(this, args), wait);
  };
}

function throttle(func, limit) {
  let inThrottle = false;
  return function(...args) {
    if (!inThrottle) {
      func.apply(this, args);
      inThrottle = true;
      setTimeout(() => inThrottle = false, limit);
    }
  };
}

function parseLyrics(lyricsText) {
  if (!lyricsText || typeof lyricsText !== 'string') return [];

  const lines = lyricsText.split('\n');
  const lyrics = [];
  const timeRegex = /\[(\d{2}):(\d{2})(?:\.(\d{2,3}))?\]/g;

  lines.forEach(line => {
    const trimLine = line.trim();
    if (!trimLine || trimLine.startsWith('[ti:') || trimLine.startsWith('[ar:') || trimLine.startsWith('[al:') || trimLine.startsWith('[by:') || trimLine.startsWith('[offset:')) {
      return;
    }

    const matches = [];
    let match;
    const tempRegex = /\[(\d{2}):(\d{2})(?:\.(\d{2,3}))?\]/g;
    
    while ((match = tempRegex.exec(trimLine)) !== null) {
      const mins = parseInt(match[1]);
      const secs = parseInt(match[2]);
      const ms = match[3] ? parseInt(match[3].padEnd(3, '0')) : 0;
      const time = mins * 60 + secs + ms / 1000;
      matches.push(time);
    }

    const text = trimLine.replace(timeRegex, '').trim();
    if (text && matches.length > 0) {
      lyrics.push({
        time: matches[0],
        text: text
      });
    }
  });

  return lyrics.sort((a, b) => a.time - b.time);
}

function getCurrentLyricIndex(lyrics, currentTime) {
  if (!lyrics || lyrics.length === 0 || currentTime < 0) {
    return -1;
  }

  for (let i = lyrics.length - 1; i >= 0; i--) {
    if (currentTime >= lyrics[i].time) {
      return i;
    }
  }
  return -1;
}

let systemInfoCache = null;

// 启动时异步获取系统信息，避免 wx.getSystemInfoSync 弃用警告
wx.getWindowInfo({
  success: (res) => { systemInfoCache = res; }
});

function getSystemInfo() {
  return systemInfoCache || {};
}

function getTabBarHeight() {
  return 50;
}

function getMiniPlayerBottom() {
  const systemInfo = getSystemInfo();
  const safeAreaBottom = systemInfo.safeArea && systemInfo.safeArea.bottom 
    ? systemInfo.screenHeight - systemInfo.safeArea.bottom 
    : 0;
  return getTabBarHeight() + safeAreaBottom;
}

function getSafeAreaBottom() {
  const systemInfo = getSystemInfo();
  if (systemInfo.safeArea && systemInfo.safeArea.bottom) {
    return systemInfo.screenHeight - systemInfo.safeArea.bottom;
  }
  return 0;
}

function getScrollPaddingBottom(withMiniPlayer = true) {
  return 180;
}

module.exports = {
  formatTime,
  formatNumber,
  debounce,
  throttle,
  parseLyrics,
  getCurrentLyricIndex,
  getTabBarHeight,
  getMiniPlayerBottom,
  getSafeAreaBottom,
  getScrollPaddingBottom
};

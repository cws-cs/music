const app = getApp();
const player = require('../../utils/player.js');

// tabBar 页面路径（这些页面底部有自定义 tabBar，迷你播放器需上移避开）
const TAB_PATHS = [
  '/pages/home/home',
  '/pages/favorites/favorites',
  '/pages/category/category',
  '/pages/profile/profile'
];

Component({
  data: {
    show: false,
    currentSong: null,
    isPlaying: false,
    progressPercent: 0,
    isTab: false,
    bottomPx: '20rpx'
  },

  lifetimes: {
    attached() {
      // 根据当前页面是否为 tab 页，决定迷你播放器的底部定位
      const pages = getCurrentPages();
      const cur = pages[pages.length - 1];
      const route = cur ? '/' + cur.route : '';
      const isTab = TAB_PATHS.indexOf(route) !== -1;

      // 自定义 tabBar 高度 140rpx，并带底部安全区 padding-bottom: env(safe-area-inset-bottom)。
      // 这里用 JS 把 rpx 转成 px 并加上安全区高度，避免被 tabBar 覆盖。
      const rpxToPx = (rpx, winW) => Math.round((rpx / 750) * (winW || 0));
      this.setData({ isTab });

      wx.getWindowInfo({
        success: (sys) => {
          const winW = sys.windowWidth || 0;
          let safeBottom = 0;
          if (sys.safeArea && sys.safeArea.bottom > 0 && sys.screenHeight > sys.safeArea.bottom) {
            safeBottom = Math.max(0, sys.screenHeight - sys.safeArea.bottom);
          }
          // 安全区高度一般不超过 60px（如 iPhone 底部横条约 34px），异常值直接忽略
          if (!isFinite(safeBottom) || safeBottom < 0 || safeBottom > 60) {
            safeBottom = 0;
          }
          // tab 页：tabBar 高度 140rpx + 20rpx 间距；非 tab 页：20rpx 基础间距
          const baseRpx = isTab ? 140 : 20;
          const extraRpx = isTab ? 20 : 0;
          const bottomPx = rpxToPx(baseRpx + extraRpx, winW) + safeBottom;
          const finalBottom = Math.max(0, bottomPx);
          console.log('[mini-player] bottomPx:', finalBottom, 'isTab:', isTab, 'safeBottom:', safeBottom, 'winW:', winW);
          this.setData({ bottomPx: finalBottom + 'px' });
        },
        fail: () => {
          console.log('[mini-player] getWindowInfo fail, fallback rpx');
          this.setData({ bottomPx: (isTab ? 160 : 20) + 'rpx' });
        }
      });

      this.syncState();
      this._startTimer();
    },
    detached() {
      this._stopTimer();
    }
  },

  pageLifetimes: {
    show() {
      // 页面显示时立即同步一次，并恢复轮询
      this.syncState();
      this._startTimer();
    },
    hide() {
      // 页面隐藏时暂停轮询，节省开销
      this._stopTimer();
    }
  },

  methods: {
    _startTimer() {
      if (this._timer) return;
      this._timer = setInterval(() => this.syncState(), 800);
    },

    _stopTimer() {
      if (this._timer) {
        clearInterval(this._timer);
        this._timer = null;
      }
    },

    // 从全局状态同步：currentSong / isPlaying / 进度
    syncState() {
      const g = app.globalData;
      const song = g.currentSong;
      if (!song) {
        if (this.data.show) this.setData({ show: false });
        return;
      }
      const duration = g.duration || 0;
      const currentTime = g.currentTime || 0;
      const percent = duration > 0 ? Math.min(100, (currentTime / duration) * 100) : 0;
      const playing = !!g.isPlaying;
      const patch = {};
      if (!this.data.show) patch.show = true;
      if (this.data.isPlaying !== playing) patch.isPlaying = playing;
      const curId = this.data.currentSong ? this.data.currentSong.id : null;
      if (song.id !== curId) patch.currentSong = song;
      if (Math.abs(this.data.progressPercent - percent) > 0.5) patch.progressPercent = percent;
      if (Object.keys(patch).length) this.setData(patch);
    },

    // 点击整体跳转全屏播放器
    goPlayer() {
      if (app.globalData.currentSong) {
        wx.navigateTo({ url: '/pages/player/player' });
      }
    },

    // 播放/暂停（catchtap 阻止冒泡到 goPlayer）
    togglePlay() {
      player.toggle();
      this.setData({ isPlaying: !!app.globalData.isPlaying });
    },

    // 下一首
    nextSong() {
      player.playNext();
      this.syncState();
    }
  }
});

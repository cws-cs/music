const auth = require('../../utils/auth');
const app = getApp();

Page({
  data: {
    userInfo: null,
    quality: '标准音质',
    playMode: '顺序播放',
    playReminder: true,
    autoCache: false,
    cacheSize: '0MB'
  },

  onLoad: function () {
    this.loadUserInfo();
    this.loadSettings();
    this.calculateCacheSize();
  },

  onShow: function () {
    this.loadUserInfo();
  },

  loadUserInfo: function () {
    const user = auth.getUserInfo();
    this.setData({ userInfo: user });
  },

  loadSettings: function () {
    try {
      const settings = wx.getStorageSync('app_settings') || {};
      this.setData({
        quality: settings.quality || '标准音质',
        playMode: settings.playMode || '顺序播放',
        playReminder: settings.playReminder !== undefined ? settings.playReminder : true,
        autoCache: settings.autoCache || false
      });
    } catch (err) {
      console.error('加载设置失败:', err);
    }
  },

  saveSettings: function () {
    try {
      wx.setStorageSync('app_settings', {
        quality: this.data.quality,
        playMode: this.data.playMode,
        playReminder: this.data.playReminder,
        autoCache: this.data.autoCache
      });
    } catch (err) {
      console.error('保存设置失败:', err);
    }
  },

  calculateCacheSize: function () {
    try {
      const info = wx.getStorageInfoSync();
      const sizeKB = info.currentSize || 0;
      const sizeMB = (sizeKB / 1024).toFixed(1);
      this.setData({ cacheSize: sizeMB + 'MB' });
    } catch (err) {
      this.setData({ cacheSize: '0MB' });
    }
  },

  goBack: function () {
    const pages = getCurrentPages();
    if (pages.length > 1) {
      wx.navigateBack();
    } else {
      wx.switchTab({ url: '/pages/home/home' });
    }
  },

  selectQuality: function () {
    const qualities = ['标准音质', '高品质', '无损音质'];
    wx.showActionSheet({
      itemList: qualities,
      success: (res) => {
        this.setData({ quality: qualities[res.tapIndex] });
        this.saveSettings();
      }
    });
  },

  selectPlayMode: function () {
    const modes = ['顺序播放', '单曲循环', '随机播放'];
    wx.showActionSheet({
      itemList: modes,
      success: (res) => {
        this.setData({ playMode: modes[res.tapIndex] });
        this.saveSettings();
      }
    });
  },

  togglePlayReminder: function (e) {
    const value = e.detail.value;
    this.setData({ playReminder: value });
    this.saveSettings();
  },

  toggleAutoCache: function (e) {
    const value = e.detail.value;
    this.setData({ autoCache: value });
    this.saveSettings();
  },

  clearCache: function () {
    wx.showModal({
      title: '确认清除',
      content: '确定要清除所有缓存吗？',
      success: (res) => {
        if (res.confirm) {
          try {
            wx.clearStorageSync();
            this.loadSettings();
            this.calculateCacheSize();
            wx.showToast({ title: '清除成功', icon: 'success' });
          } catch (err) {
            console.error('清除缓存失败:', err);
            wx.showToast({ title: '清除失败', icon: 'none' });
          }
        }
      }
    });
  },

  showAbout: function () {
    wx.showModal({
      title: '关于音乐时光',
      content: '音乐时光 v1.0.0\n\n一款精美的音乐播放器应用，让你随时随地享受美好音乐。',
      showCancel: false,
      confirmText: '知道了'
    });
  },

  goImageManager: function () {
    wx.navigateTo({ url: '/pages/image-manager/image-manager' });
  },

  handleLogout: function () {
    wx.showModal({
      title: '确认退出',
      content: '确定要退出登录吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            await auth.logout();
          } catch (err) {
            console.error('退出登录失败:', err);
          } finally {
            app.logout();
            this.setData({ userInfo: null });
            wx.showToast({ title: '已退出', icon: 'success' });
            setTimeout(() => {
              wx.redirectTo({ url: '/pages/login/login' });
            }, 1000);
          }
        }
      }
    });
  }
});

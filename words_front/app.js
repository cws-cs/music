App({
  globalData: {
    userInfo: null,
    token: '',
    isLoggedIn: false,
    currentSong: null,
    isPlaying: false,
    playList: [],
    playIndex: 0,
    playMode: 'list_loop',
    favoriteSongIds: [],
    nextPlayQueue: [],
    userPlaylists: [],
    currentTime: 0,
    duration: 0,
    safeAreaBottom: 0,
    systemInfo: null
  },

  onLaunch: function () {
    this.loadUserInfo();
    this.loadPlayState();
    this.loadFavorites();
    this.loadSystemInfo();
    this.syncFavorites();

    if (!this.globalData.isLoggedIn) {
      wx.redirectTo({ url: '/pages/login/login' });
    }
  },

  loadSystemInfo: function () {
    wx.getWindowInfo({
      success: (systemInfo) => {
        this.globalData.systemInfo = systemInfo;
        if (systemInfo.safeArea) {
          this.globalData.safeAreaBottom = Math.max(0, systemInfo.screenHeight - systemInfo.safeArea.bottom);
        } else {
          this.globalData.safeAreaBottom = systemInfo.windowHeight || 0;
        }
      }
    });
  },

  onShow: function () {
    this.loadUserInfo();
  },

  loadUserInfo: function () {
    const userInfo = wx.getStorageSync('userInfo');
    const token = wx.getStorageSync('token');
    if (userInfo && token) {
      this.globalData.userInfo = userInfo;
      this.globalData.token = token;
      this.globalData.isLoggedIn = true;
    }
  },

  loadPlayState: function () {
    const currentSong = wx.getStorageSync('currentSong');
    const playMode = wx.getStorageSync('playMode');
    if (currentSong) {
      this.globalData.currentSong = currentSong;
    }
    if (playMode) {
      this.globalData.playMode = playMode;
    }
  },

  loadFavorites: function () {
    const favorites = wx.getStorageSync('favoriteSongIds');
    if (favorites) {
      this.globalData.favoriteSongIds = favorites;
    }
  },

  syncFavorites: function () {
    var self = this;
    wx.request({
      url: 'http://localhost:8000/api/v1/favorites/songs/',
      method: 'GET',
      success: function (res) {
        if (res.statusCode === 200 && res.data && res.data.code === 200) {
          var results = res.data.data && res.data.data.results ? res.data.data.results : (res.data.results || []);
          var keys = results.map(function (f) {
            var s = f.song || {};
            var source = s.source || 'local';
            var id = s.id;
            return source + '_' + id;
          });
          self.globalData.favoriteSongIds = keys;
          wx.setStorageSync('favoriteSongIds', keys);
        }
      },
      fail: function (err) {
        console.warn('syncFavorites failed:', err);
      }
    });
  },

  login: function (userInfo, token) {
    this.globalData.userInfo = userInfo;
    this.globalData.token = token;
    this.globalData.isLoggedIn = true;
    wx.setStorageSync('userInfo', userInfo);
    wx.setStorageSync('token', token);
  },

  logout: function () {
    this.globalData.userInfo = null;
    this.globalData.token = '';
    this.globalData.isLoggedIn = false;
    wx.removeStorageSync('userInfo');
    wx.removeStorageSync('token');
  },

  setCurrentSong: function (song) {
    this.globalData.currentSong = song;
    wx.setStorageSync('currentSong', song);
  },

  setPlayMode: function (mode) {
    this.globalData.playMode = mode;
    wx.setStorageSync('playMode', mode);
  },

  getFavoriteKey: function (song) {
    if (typeof song === 'string') return song;
    if (!song) return null;
    var source = song.source || 'local';
    var id = song.id || song.song_id;
    if (!id) return null;
    return source + '_' + id;
  },

  toggleFavorite: function (song) {
    var key = this.getFavoriteKey(song);
    if (!key) return false;
    var index = this.globalData.favoriteSongIds.indexOf(key);
    if (index > -1) {
      this.globalData.favoriteSongIds.splice(index, 1);
    } else {
      this.globalData.favoriteSongIds.push(key);
    }
    wx.setStorageSync('favoriteSongIds', this.globalData.favoriteSongIds);
    return index === -1;
  },

  isFavorite: function (song) {
    var key = this.getFavoriteKey(song);
    if (!key) return false;
    return this.globalData.favoriteSongIds.indexOf(key) > -1;
  },

  // ===== 下一首播放队列 =====
  addToNextQueue: function (song) {
    if (!song || !song.id) return false;
    var key = this.getFavoriteKey(song);
    // 去重：已在队列中则不重复添加
    var exists = this.globalData.nextPlayQueue.some(function (s) {
      return this.getFavoriteKey(s) === key;
    }.bind(this));
    if (exists) return false;
    this.globalData.nextPlayQueue.push(song);
    return true;
  },

  getNextFromQueue: function () {
    if (this.globalData.nextPlayQueue.length === 0) return null;
    return this.globalData.nextPlayQueue.shift();
  },

  peekNextFromQueue: function () {
    return this.globalData.nextPlayQueue.length > 0
      ? this.globalData.nextPlayQueue[0] : null;
  },

  removeFromQueue: function (index) {
    if (index >= 0 && index < this.globalData.nextPlayQueue.length) {
      this.globalData.nextPlayQueue.splice(index, 1);
    }
  },

  clearNextQueue: function () {
    this.globalData.nextPlayQueue = [];
  },

  getQueueLength: function () {
    return this.globalData.nextPlayQueue.length;
  }
});

const request = require('../../utils/request');
const auth = require('../../utils/auth');
const player = require('../../utils/player');
const download = require('../../utils/download');
const app = getApp();

Page({
  data: {
    userInfo: null,
    stats: {
      favorite_count: 0,
      playlist_count: 0,
      total_listen_count: 0
    },
    recentSongs: [],
    currentSong: null,
    isPlaying: false,
    downloadCount: 0
  },

  onLoad: function () {
    this.loadUserInfo();
  },

  onShow: function () {
    this.loadUserInfo();
    this.setData({
      currentSong: app.globalData.currentSong,
      isPlaying: app.globalData.isPlaying,
      downloadCount: download.getDownloadList().length
    });
    
    if (typeof this.getTabBar === 'function' && this.getTabBar()) {
      this.getTabBar().setData({
        currentIndex: 3,
        currentSong: app.globalData.currentSong,
        isPlaying: app.globalData.isPlaying
      });
    }
  },

  loadUserInfo: async function () {
    const user = auth.getUserInfo();
    if (!user) {
      this.setData({ userInfo: null });
      return;
    }

    try {
      const res = await request.get('/users/profile/');
      const profile = res.data;
      const userInfo = {
        userId: profile.user_id,
        username: profile.username,
        email: profile.email,
        avatar_url: profile.avatar,
        is_vip: profile.is_vip || false,
        vip_expire_time: profile.vip_expire_time || null,
        vip_level: profile.vip_level || 0
      };
      this.setData({ userInfo });
      auth.saveUserInfo(userInfo);
      app.globalData.userInfo = userInfo;
    } catch (err) {
      console.error('加载用户信息失败:', err);
      this.setData({ userInfo: user });
    }
    await this.loadStats();
  },

  loadStats: async function () {
    try {
      const res = await request.get('/users/profile/');
      const profile = res.data;
      this.setData({
        stats: {
          favorite_count: profile.favorite_count || 0,
          playlist_count: profile.playlist_count || 0,
          total_listen_count: profile.total_listen_count || 0
        }
      });
    } catch (err) {
      console.error('加载统计数据失败:', err);
    }
  },

  goLogin: function () {
    wx.navigateTo({ url: '/pages/login/login' });
  },

  goFavorites: function () {
    wx.switchTab({ url: '/pages/favorites/favorites' });
  },

  goPlaylist: function () {
    wx.switchTab({ url: '/pages/playlist/playlist' });
  },

  goHistory: function () {
    wx.navigateTo({ url: '/pages/history/history' });
  },

  goSettings: function () {
    wx.navigateTo({ url: '/pages/settings/settings' });
  },

  goVip: function () {
    wx.navigateTo({ url: '/pages/vip/vip' });
  },

  goDownload: function () {
    wx.navigateTo({ url: '/pages/cache/cache' });
  },

  playSong: function (e) {
    const song = e.currentTarget.dataset.song;
    if (!song) return;
    app.setCurrentSong(song);
    player.play(song);
    wx.navigateTo({ url: '/pages/player/player' });
  },

  handleLogout: async function () {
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
          }
        }
      }
    });
  },

  goPlayer: function () {
    wx.navigateTo({ url: '/pages/player/player' });
  },

  togglePlay: function (e) {
    e && e.stopPropagation && e.stopPropagation();
    player.toggle();
    this.setData({
      isPlaying: app.globalData.isPlaying
    });
  },

  changeAvatar: function () {
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePath = res.tempFiles[0].tempFilePath;
        this.uploadAvatar(tempFilePath);
      },
      fail: () => {
        wx.showToast({ title: '请选择图片', icon: 'none' });
      }
    });
  },

  uploadAvatar: async function (filePath) {
    wx.showLoading({ title: '上传中...' });
    try {
      const token = wx.getStorageSync('token');

      const uploadTask = wx.uploadFile({
        url: 'http://localhost:8000/api/v1/upload/image/',
        filePath: filePath,
        name: 'file',
        formData: {
          image_type: 'avatar',
          name: '用户头像'
        },
        header: {
          'Authorization': `Bearer ${token}`
        },
        success: (res) => {
          const result = JSON.parse(res.data);
          if (result.image_url) {
            this.updateUserAvatar(result.image_url);
          } else {
            wx.showToast({ title: result.detail || '上传失败', icon: 'none' });
          }
        },
        fail: () => {
          wx.showToast({ title: '上传失败', icon: 'none' });
        },
        complete: () => {
          wx.hideLoading();
        }
      });
    } catch (err) {
      console.error('上传头像失败:', err);
      wx.hideLoading();
      wx.showToast({ title: '上传失败', icon: 'none' });
    }
  },

  updateUserAvatar: async function (avatarUrl) {
    try {
      await request.patch('/users/profile/', { avatar_url: avatarUrl });
      
      const userInfo = this.data.userInfo;
      userInfo.avatar_url = avatarUrl;
      this.setData({ userInfo });
      
      auth.saveUserInfo(userInfo);
      wx.showToast({ title: '头像更新成功', icon: 'success' });
    } catch (err) {
      console.error('更新头像失败:', err);
      wx.showToast({ title: '更新失败', icon: 'none' });
    }
  }
});

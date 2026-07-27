const request = require('../../utils/request');
const player = require('../../utils/player');
const app = getApp();

Page({
  data: {
    keyword: '',
    hasSearched: false,
    autoFocus: true,
    searchResults: {
      results: [],
      count: 0
    },
    hotSearch: [
      { keyword: '周杰伦', is_hot: true, trend: 'up' },
      { keyword: '晴天', is_hot: true, trend: 'up' },
      { keyword: '邓紫棋 乘风破浪', trend: 'up' },
      { keyword: '林俊杰', trend: null },
      { keyword: '薛之谦 天外来物', trend: 'down' },
      { keyword: '毛不易 消愁', trend: 'down' },
      { keyword: '华晨宇 我管你', trend: 'down' },
      { keyword: '古风纯音乐', trend: null },
      { keyword: '深夜治愈歌单', trend: 'up' },
      { keyword: '孙燕姿 遇见', trend: null }
    ],
    historyList: []
  },

  onLoad: function () {
    this.loadHistory();
  },

  loadHistory: function () {
    const history = wx.getStorageSync('searchHistory') || [];
    this.setData({ historyList: history.slice(0, 10) });
  },

  onInput: function (e) {
    this.setData({ keyword: e.detail.value });
  },

  clearKeyword: function () {
    this.setData({ keyword: '', hasSearched: false });
  },

  handleSearch: async function () {
    const { keyword } = this.data;
    if (!keyword.trim()) return;
    if (this._searching) return;
    this._searching = true;

    this.saveHistory(keyword);
    this.setData({ hasSearched: true });

    wx.showLoading({ title: '搜索中...', mask: true });
    try {
      const defaultCover = 'https://picsum.photos/seed/music/393/393';
      
      const [localRes, neteaseRes] = await Promise.all([
        request.get('/music/search/', {
          keyword: keyword.trim(),
          type: 'song',
          limit: 20
        }).catch(() => ({ data: { results: [], count: 0 } })),
        request.get('/music/netease/search/', {
          keywords: keyword.trim(),
          limit: 30
        }).catch(() => ({ data: { songs: [], count: 0 } }))
      ]);

      const localResults = (localRes.data.results || []).map(s => ({
        ...s,
        source: 'local',
        cover_url: s.cover_url || defaultCover
      }));

      const neteaseResults = (neteaseRes.data.songs || []).map(s => ({
        ...s,
        source: 'netease',
        cover_url: s.cover_url || defaultCover
      }));

      const allResults = [...localResults, ...neteaseResults];

      this.setData({
        searchResults: {
          results: allResults,
          count: allResults.length
        }
      });
    } catch (err) {
      console.error('搜索失败:', err);
      wx.showToast({ title: '搜索失败，请稍后重试', icon: 'none', mask: true });
    } finally {
      wx.hideLoading();
      this._searching = false;
    }
  },

  searchKeyword: function (e) {
    const keyword = e.currentTarget.dataset.keyword;
    this.setData({ keyword });
    this.handleSearch();
  },

  saveHistory: function (keyword) {
    let history = wx.getStorageSync('searchHistory') || [];
    const index = history.indexOf(keyword);
    if (index > -1) {
      history.splice(index, 1);
    }
    history.unshift(keyword);
    if (history.length > 20) {
      history = history.slice(0, 20);
    }
    wx.setStorageSync('searchHistory', history);
    this.loadHistory();
  },

  clearHistory: function () {
    wx.showModal({
      title: '提示',
      content: '确定要清空搜索历史吗？',
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync('searchHistory');
          this.setData({ historyList: [] });
        }
      }
    });
  },

  playSong: function (e) {
    const song = e.currentTarget.dataset.song;
    if (!song) return;

    const songData = {
      id: song.id,
      title: song.title,
      artist_name: song.artist_name,
      cover_url: song.cover_url,
      audio_url: song.audio_url,
      duration: song.duration || 0,
      source: song.source
    };

    app.setCurrentSong(songData);
    app.globalData.playList = this.data.searchResults.results;
    app.globalData.playIndex = app.globalData.playList.findIndex(s => s.id === song.id);
    if (app.globalData.playIndex === -1) {
      app.globalData.playList = [songData];
      app.globalData.playIndex = 0;
    }

    player.playBySong(songData);
  },

  addToNextPlay: function (e) {
    const song = e.currentTarget.dataset.song;
    if (!song) return;
    const songData = {
      id: song.id,
      title: song.title,
      artist_name: song.artist_name,
      cover_url: song.cover_url,
      audio_url: song.audio_url,
      duration: song.duration || 0,
      source: song.source
    };
    player.addToNext(songData);
  },

  goBack: function () {
    wx.navigateBack();
  }
});
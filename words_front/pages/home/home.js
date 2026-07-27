const request = require('../../utils/request');
const player = require('../../utils/player');
const app = getApp();

Page({
  data: {
    hotSongs: [],
    newSongs: [],
    categories: [],
    playlists: [],
    banners: [],
    recommendSongs: [],
    chartSongs: [],
    currentSong: null,
    isPlaying: false,
    progressPercent: 0,
    headerPaddingTop: 80
  },

  onLoad: function () {
    // 首页使用自定义导航栏，需要根据状态栏高度下移顶部
    wx.getWindowInfo({
      success: (res) => {
        const top = res.statusBarHeight ? res.statusBarHeight + 16 : 80;
        this.setData({ headerPaddingTop: top });
      }
    });
    this.loadData();
  },

  onShow: function () {
    if (typeof this.getTabBar === 'function' && this.getTabBar()) {
      this.getTabBar().setData({ currentIndex: 0 });
    }
  },

  setupPlayerListener: function () {
    const audioContext = player.getAudioContext();
    if (audioContext) {
      audioContext.onTimeUpdate(() => {
        const currentTime = audioContext.currentTime || 0;
        const duration = audioContext.duration || 0;
        const percent = duration > 0 ? (currentTime / duration) * 100 : 0;
        this.setData({ progressPercent: percent });
      });
    }
  },

  updatePlayerState: function () {
    this.setData({
      currentSong: app.globalData.currentSong,
      isPlaying: app.globalData.isPlaying
    });
  },

  async loadData() {
    wx.showLoading({ title: '加载中...' });
    try {
      const recommendRes = await request.get('/music/recommend/');
      const playlistsRes = await request.get('/playlists/official/');

      const defaultCover = 'https://picsum.photos/seed/music/393/393';

      const banners = [
        { id: 1, image: 'https://picsum.photos/seed/banner-concert/393/160', title: '夏日音乐节', desc: '畅享现场音乐魅力' },
        { id: 2, image: 'https://picsum.photos/seed/banner-newsong/393/160', title: '新歌首发', desc: '最新好歌抢先听' },
        { id: 3, image: 'https://picsum.photos/seed/banner-vocal/393/160', title: '歌手专访', desc: '走近音乐背后的故事' }
      ];

      const hotSongs = (recommendRes.data.hot_songs || []).slice(0, 6).map((s) => ({
        ...s,
        cover_url: s.cover_url || defaultCover,
        play_count: s.play_count || '326万'
      }));

      const chartSongs = hotSongs.slice(0, 5).map((s, idx) => ({
        ...s,
        rank: idx + 1
      }));

      const newSongs = (recommendRes.data.new_songs || []).slice(0, 6).map((s) => ({
        ...s,
        cover_url: s.cover_url || defaultCover
      }));

      const playlists = (playlistsRes.data.results || []).slice(0, 3).map((p) => ({
        ...p,
        cover_url: p.cover_url || defaultCover
      }));

      const gradientMap = {
        '流行': 'linear-gradient(135deg, #3b82f6 0%, #0ea5e9 100%)',
        '摇滚': 'linear-gradient(135deg, #ef4444 0%, #f97316 100%)',
        '民谣': 'linear-gradient(135deg, #10b981 0%, #06b6d4 100%)',
        '电子': 'linear-gradient(135deg, #8b5cf6 0%, #ec4899 100%)',
        '古典': 'linear-gradient(135deg, #f59e0b 0%, #ef4444 100%)',
        'R&B': 'linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%)',
        '古风': 'linear-gradient(135deg, #8b5cf6 0%, #f59e0b 100%)',
        '轻音乐': 'linear-gradient(135deg, #10b981 0%, #3b82f6 100%)',
        '治愈': 'linear-gradient(135deg, #f472b6 0%, #fb7185 100%)',
        '经典': 'linear-gradient(135deg, #f59e0b 0%, #eab308 100%)'
      };

      const apiCategories = recommendRes.data.categories || [];
      const categories = apiCategories.length > 0
        ? apiCategories.map((c) => ({ ...c, gradient: gradientMap[c.name] || gradientMap['流行'] }))
        : [
            { id: 1, name: '流行', icon: '🎵', gradient: gradientMap['流行'] },
            { id: 2, name: '摇滚', icon: '🤘', gradient: gradientMap['摇滚'] },
            { id: 3, name: '民谣', icon: '🎸', gradient: gradientMap['民谣'] },
            { id: 4, name: '电子', icon: '🔊', gradient: gradientMap['电子'] },
            { id: 5, name: '古典', icon: '🎻', gradient: gradientMap['古典'] },
            { id: 6, name: 'R&B', icon: '🎤', gradient: gradientMap['R&B'] }
          ];

      const recommendSongs = (recommendRes.data.songs || []).slice(0, 10).map((s, idx) => ({
        ...s,
        cover_url: s.cover_url || defaultCover,
        recIndex: (idx + 1).toString().padStart(2, '0'),
        is_hot: Math.random() > 0.7,
        is_new: Math.random() > 0.7
      }));

      this.setData({
        hotSongs,
        chartSongs,
        newSongs,
        categories,
        playlists,
        banners,
        recommendSongs
      });
    } catch (err) {
      console.error('加载数据失败:', err);
      wx.showToast({ title: '加载失败，请稍后重试', icon: 'none', mask: true });
    } finally {
      wx.hideLoading();
    }
  },

  goSearch() {
    wx.navigateTo({ url: '/pages/search/search' });
  },

  showNotification() {
    wx.showToast({ title: '暂无新通知', icon: 'none', mask: true });
  },

  goCategory(e) {
    const name = e.currentTarget.dataset.name;
    wx.navigateTo({ url: `/pages/category/category?name=${name}` });
  },

  goCategoryDetail(e) {
    const name = e.currentTarget.dataset.name;
    wx.navigateTo({ url: `/pages/category/category?name=${name}` });
  },

  refreshRecommend() {
    this.loadData();
  },

  goPlaylist() {
    wx.navigateTo({ url: '/pages/category/category' });
  },

  goPlaylistDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/playlist-detail/playlist-detail?id=${id}&type=official`
    });
  },

  playSong(e) {
    const song = e.currentTarget.dataset.song;
    if (!song) return;

    const songData = {
      id: song.id,
      title: song.title,
      artist_name: song.artist_name,
      cover_url: song.cover_url,
      audio_url: song.audio_url,
      duration: song.duration || 0,
      source: 'local'
    };

    app.setCurrentSong(songData);
    app.globalData.playList = [...this.data.hotSongs, ...this.data.newSongs];
    app.globalData.playIndex = app.globalData.playList.findIndex(s => s.id === song.id);
    if (app.globalData.playIndex === -1) {
      app.globalData.playList = [songData];
      app.globalData.playIndex = 0;
    }

    player.play(songData);
    this.setData({
      currentSong: songData,
      isPlaying: true,
      progressPercent: 0
    });
  },

  addToNextPlay(e) {
    const song = e.currentTarget.dataset.song;
    if (!song) return;
    const songData = {
      id: song.id,
      title: song.title,
      artist_name: song.artist_name,
      cover_url: song.cover_url,
      audio_url: song.audio_url,
      duration: song.duration || 0,
      source: song.source || 'local'
    };
    player.addToNext(songData);
  },

  goPlayer() {
    if (app.globalData.currentSong) {
      wx.navigateTo({ url: '/pages/player/player' });
    }
  },

  togglePlay(e) {
    e.stopPropagation();
    player.toggle();
    this.setData({ isPlaying: !this.data.isPlaying });
  },

  nextSong(e) {
    e.stopPropagation();
    player.next();
    this.updatePlayerState();
  },

  onPullDownRefresh() {
    this.loadData().finally(() => {
      wx.stopPullDownRefresh();
    });
  }
});
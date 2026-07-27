const request = require('../../utils/request');
const player = require('../../utils/player');
const app = getApp();

Page({
  data: {
    favorites: []
  },

  onLoad: function () {
    this.loadFavorites();
  },

  onShow: function () {
    this.loadFavorites();
  },

  loadFavorites: async function () {
    wx.showLoading({ title: '加载中...' });
    try {
      const storedImage = wx.getStorageSync('defaultImage');
      const defaultCover = storedImage || '/images/default.png';
      const res = await request.get('/favorites/songs/');
      const favorites = (res.data.results || []).map((f) => ({
        id: f.song.id,
        ...f,
        song: {
          ...f.song,
          source: f.song.source || 'local',
          cover_url: f.song.cover_url || defaultCover
        }
      }));
      this.setData({ favorites });
    } catch (err) {
      console.error('加载收藏失败:', err);
      wx.showToast({ title: '加载失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  goBack: function () {
    wx.navigateBack();
  },

  playSong: function (e) {
    const index = e.currentTarget.dataset.index;
    const favorites = this.data.favorites;
    if (index < 0 || index >= favorites.length) return;

    const song = favorites[index].song;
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

    const songList = favorites.map(f => f.song);
    app.setCurrentSong(songData);
    app.globalData.playList = songList;
    app.globalData.playIndex = index;

    if (song.source === 'netease') {
      player.playBySong(songData);
    } else {
      player.play(songData);
    }
  },

  playAll: function () {
    const favorites = this.data.favorites;
    if (favorites.length === 0) return;

    const songList = favorites.map(f => f.song);
    const firstSong = songList[0];
    const songData = {
      id: firstSong.id,
      title: firstSong.title,
      artist_name: firstSong.artist_name,
      cover_url: firstSong.cover_url,
      audio_url: firstSong.audio_url,
      duration: firstSong.duration || 0,
      source: firstSong.source || 'local'
    };

    app.setCurrentSong(songData);
    app.globalData.playList = songList;
    app.globalData.playIndex = 0;

    if (firstSong.source === 'netease') {
      player.playBySong(songData);
    } else {
      player.play(songData);
    }
  },

  toggleFavorite: async function (e) {
    const index = e.currentTarget.dataset.index;
    const favorites = this.data.favorites;
    if (index < 0 || index >= favorites.length) return;

    const item = favorites[index];
    const song = item.song;
    if (!song) return;

    const songId = song.id || song.song_id;
    const source = song.source || 'local';

    // 乐观更新：先从列表移除
    const newFavorites = [...favorites];
    newFavorites.splice(index, 1);
    this.setData({ favorites: newFavorites });

    try {
      await request.del(`/favorites/songs/${songId}/?source=${source}`);
      app.toggleFavorite(song);
      wx.showToast({ title: '已取消收藏', icon: 'none' });
    } catch (err) {
      console.error('取消收藏失败:', err);
      // 失败回滚
      this.setData({ favorites });
      wx.showToast({ title: '操作失败', icon: 'none' });
    }
  },

  showMore: function () {
    wx.showToast({ title: '更多功能', icon: 'none' });
  },

  addToNextPlay: function (e) {
    const index = e.currentTarget.dataset.index;
    const favorites = this.data.favorites;
    if (index < 0 || index >= favorites.length) return;
    const song = favorites[index].song;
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
  }
});

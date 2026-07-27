const request = require('../../utils/request');
const player = require('../../utils/player');
const app = getApp();

Page({
  data: {
    historyList: []
  },

  onLoad: function () {
    this.loadHistory();
  },

  onShow: function () {
    this.loadHistory();
  },

  loadHistory: async function () {
    wx.showLoading({ title: '加载中...' });
    try {
      const storedImage = wx.getStorageSync('defaultImage');
      const defaultCover = storedImage || '/images/default.png';
      const res = await request.get('/history/');
      const historyList = (res.data.results || []).map((h) => {
        let song = null;
        if (h.song) {
          song = {
            ...h.song,
            cover_url: h.song.cover_url || defaultCover,
            source: 'local'
          };
        } else if (h.online_song_id) {
          song = {
            id: h.online_song_id,
            title: h.online_title || '',
            artist_name: h.online_artist || '',
            cover_url: h.online_cover || defaultCover,
            duration: h.online_duration || 0,
            source: h.online_source || 'netease'
          };
        }
        return {
          ...h,
          song: song
        };
      }).filter(h => h.song);
      this.setData({ historyList });
    } catch (err) {
      console.error('加载播放历史失败:', err);
      wx.showToast({ title: '加载失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  goBack: function () {
    const pages = getCurrentPages();
    if (pages.length > 1) {
      wx.navigateBack();
    } else {
      // 页面栈为空时回到首页
      wx.switchTab({ url: '/pages/home/home' });
    }
  },

  playSong: function (e) {
    const index = e.currentTarget.dataset.index;
    const historyList = this.data.historyList;
    if (index < 0 || index >= historyList.length) return;

    const item = historyList[index];
    const song = item.song;
    if (!song) return;

    const songId = song.id || song.song_id;
    const songData = {
      id: songId,
      title: song.title,
      artist_name: song.artist_name,
      cover_url: song.cover_url,
      audio_url: song.audio_url,
      duration: song.duration || 0,
      source: song.source || 'local'
    };

    const songList = historyList.map(h => h.song);
    app.setCurrentSong(songData);
    app.globalData.playList = songList;
    app.globalData.playIndex = songList.findIndex(s => (s.id || s.song_id) === songId);
    if (app.globalData.playIndex === -1) {
      app.globalData.playList = [songData];
      app.globalData.playIndex = 0;
    }

    if (song.source === 'netease') {
      player.playBySong(songData);
    } else {
      player.play(songData);
    }
  },

  playAll: function () {
    const historyList = this.data.historyList;
    if (historyList.length === 0) return;

    const songList = historyList.map(h => h.song);
    const firstSong = songList[0];
    const songId = firstSong.id || firstSong.song_id;
    const songData = {
      id: songId,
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

  clearHistory: function () {
    wx.showModal({
      title: '确认清空',
      content: '确定要清空播放历史吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            await request.del('/history/clear/');
            this.setData({ historyList: [] });
            wx.showToast({ title: '已清空', icon: 'success' });
          } catch (err) {
            console.error('清空失败:', err);
            wx.showToast({ title: '清空失败', icon: 'none' });
          }
        }
      }
    });
  },

  addToNextPlay: function (e) {
    const index = e.currentTarget.dataset.index;
    const historyList = this.data.historyList;
    if (index < 0 || index >= historyList.length) return;
    const song = historyList[index].song;
    if (!song) return;
    const songData = {
      id: song.id || song.song_id,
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

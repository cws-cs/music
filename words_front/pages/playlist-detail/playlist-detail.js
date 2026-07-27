const request = require('../../utils/request');
const player = require('../../utils/player');
const auth = require('../../utils/auth');
const app = getApp();

Page({
  data: {
    playlistId: null,
    playlistType: 'official',
    playlist: {},
    songs: [],
    isFavorite: false,
    currentSong: null,
    isPlaying: false
  },

  onLoad: function (options) {
    const { id, type } = options;
    this.setData({
      playlistId: id,
      playlistType: type || 'official'
    });
    this.loadPlaylistDetail();
  },

  onShow: function () {
    this.setData({
      currentSong: app.globalData.currentSong,
      isPlaying: app.globalData.isPlaying
    });
  },

  loadPlaylistDetail: async function () {
    const { playlistId, playlistType } = this.data;
    if (!playlistId) return;

    wx.showLoading({ title: '加载中...', mask: true });
    try {
      const storedImage = wx.getStorageSync('defaultImage');
      const defaultCover = storedImage || '/images/default.png';

      let url = '';
      if (playlistType === 'official') {
        url = `/playlists/official/${playlistId}/`;
      } else {
        url = `/playlists/user/${playlistId}/`;
      }

      const res = await request.get(url);
      const playlist = res.data;
      const songs = (playlist.songs || []).map((s) => ({
        ...s,
        cover_url: s.cover_url || defaultCover
      }));

      this.setData({
        playlist: {
          ...playlist,
          cover_url: playlist.cover_url || defaultCover
        },
        songs
      });
    } catch (err) {
      console.error('加载歌单详情失败:', err);
      wx.showToast({ title: '加载失败，请稍后重试', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  playAll: function () {
    const { songs } = this.data;
    if (songs.length === 0) {
      wx.showToast({ title: '歌单中没有歌曲', icon: 'none' });
      return;
    }

    const firstSong = songs[0];
    const songData = {
      id: firstSong.id,
      title: firstSong.title,
      artist_name: firstSong.artist_name,
      cover_url: firstSong.cover_url,
      audio_url: firstSong.audio_url,
      duration: firstSong.duration || 0,
      source: 'local'
    };

    app.setCurrentSong(songData);
    app.globalData.playList = songs;
    app.globalData.playIndex = 0;

    player.play(songData);
    this.setData({
      currentSong: songData,
      isPlaying: true
    });
  },

  playSong: function (e) {
    const index = e.currentTarget.dataset.index;
    const song = this.data.songs[index];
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
    app.globalData.playList = this.data.songs;
    app.globalData.playIndex = index;

    player.play(songData);
    this.setData({
      currentSong: songData,
      isPlaying: true
    });
  },

  toggleFavorite: function () {
    if (!auth.checkLogin()) return;
    this.setData({ isFavorite: !this.data.isFavorite });
    wx.showToast({
      title: this.data.isFavorite ? '已收藏' : '已取消收藏',
      icon: 'none'
    });
  },

  goBack: function () {
    wx.navigateBack();
  },

  showMore: function () {
    wx.showActionSheet({
      itemList: ['分享歌单', '歌单信息'],
      success: (res) => {
        if (res.tapIndex === 0) {
          wx.showToast({ title: '分享功能开发中', icon: 'none' });
        } else if (res.tapIndex === 1) {
          const playlist = this.data.playlist;
          wx.showModal({
            title: playlist.name,
            content: `描述：${playlist.description || '暂无描述'}\n歌曲：${playlist.song_count || 0}首\n播放：${playlist.play_count || 0}次`,
            showCancel: false
          });
        }
      }
    });
  },

  showShare: function () {
    wx.showToast({ title: '分享功能开发中', icon: 'none' });
  },

  showSongMenu: function (e) {
    const song = e.currentTarget.dataset.song;
    const songData = {
      id: song.id,
      title: song.title,
      artist_name: song.artist_name,
      cover_url: song.cover_url,
      audio_url: song.audio_url,
      duration: song.duration || 0,
      source: song.source || 'local'
    };
    wx.showActionSheet({
      itemList: ['下一首播放', '添加到歌单', '查看歌曲信息'],
      success: (res) => {
        if (res.tapIndex === 0) {
          player.addToNext(songData);
        } else if (res.tapIndex === 1) {
          wx.showToast({ title: '添加到歌单功能开发中', icon: 'none' });
        } else if (res.tapIndex === 2) {
          wx.showModal({
            title: song.title,
            content: `歌手：${song.artist_name}\n时长：${this.formatTime(song.duration || 0)}`,
            showCancel: false
          });
        }
      }
    });
  },

  formatTime: function (seconds) {
    if (!seconds) return '00:00';
    const min = Math.floor(seconds / 60);
    const sec = Math.floor(seconds % 60);
    return `${min.toString().padStart(2, '0')}:${sec.toString().padStart(2, '0')}`;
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
  }
});

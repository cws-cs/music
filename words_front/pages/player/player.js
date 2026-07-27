const request = require('../../utils/request');
const player = require('../../utils/player');
const common = require('../../utils/common');
const auth = require('../../utils/auth');
const download = require('../../utils/download');
const app = getApp();

Page({
  data: {
    currentSong: null,
    isPlaying: false,
    lyrics: [],
    currentIndex: -1,
    currentLyricId: '',
    currentTime: 0,
    duration: 0,
    progressPercent: 0,
    isFavorite: false,
    mode: 'loop',
    showPlaylistPanel: false,
    nextQueue: [],
    playListSongs: [],
    playListIndex: -1
  },

  onLoad: function () {
    const currentSong = app.globalData.currentSong;
    if (!currentSong) {
      wx.showToast({ title: '请先选择歌曲', icon: 'none' });
      setTimeout(() => {
        wx.navigateBack();
      }, 1500);
      return;
    }
    const songId = currentSong.id || currentSong.song_id;
    this.setData({
      currentSong: currentSong,
      isPlaying: app.globalData.isPlaying,
      mode: app.globalData.playMode === 'single_loop' ? 'single' : app.globalData.playMode === 'random' ? 'random' : 'loop',
      duration: currentSong.duration || 0,
      isFavorite: app.isFavorite(currentSong)
    });
    this.loadSongDetail();
    this.startTimeUpdate();
  },

  onShow: function () {
    const currentSong = app.globalData.currentSong;
    this.setData({
      isPlaying: app.globalData.isPlaying,
      mode: app.globalData.playMode === 'single_loop' ? 'single' : app.globalData.playMode === 'random' ? 'random' : 'loop',
      isFavorite: app.isFavorite(currentSong)
    });
  },

  onUnload: function () {
    this.stopTimeUpdate();
  },

  loadSongDetail: async function () {
    const currentSong = app.globalData.currentSong;
    if (!currentSong) {
      console.error('当前播放歌曲为空');
      return;
    }
    try {
      const defaultCover = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20album%20cover%20blue%20gradient&image_size=square';
      let songData = { ...currentSong };
      let lyricsText = '';

      if (currentSong.source === 'netease') {
        const lyricRes = await request.get('/netease/lyric/', { id: currentSong.id }).catch(() => ({ data: {} }));
        lyricsText = (lyricRes.data && lyricRes.data.lyric) || '';
        songData.cover_url = songData.cover_url || defaultCover;
      } else if (currentSong.id) {
        try {
          const res = await request.get(`/music/songs/${currentSong.id}/`);
          const song = res.data;
          songData = {
            ...songData,
            ...song,
            cover_url: song.cover_url || songData.cover_url || defaultCover
          };
          lyricsText = song.lyrics || '';
        } catch (detailErr) {
          console.warn('获取歌曲详情失败，使用已有数据:', detailErr);
          songData.cover_url = songData.cover_url || defaultCover;
        }
      } else {
        songData.cover_url = songData.cover_url || defaultCover;
      }

      app.setCurrentSong(songData);
      const lyrics = common.parseLyrics(lyricsText);
      this.setData({
        currentSong: songData,
        duration: songData.duration || 0,
        lyrics: lyrics,
        isFavorite: app.isFavorite(songData)
      });
      if (!app.globalData.playList.length) {
        app.globalData.playList = [songData];
        app.globalData.playIndex = 0;
      }
    } catch (err) {
      console.error('加载歌曲详情失败:', err);
      const defaultCover = 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20album%20cover%20blue%20gradient&image_size=square';
      this.setData({
        currentSong: {
          ...currentSong,
          cover_url: currentSong.cover_url || defaultCover
        },
        duration: currentSong.duration || 0,
        lyrics: [],
        isFavorite: app.isFavorite(currentSong)
      });
    }
  },

  startTimeUpdate: function () {
    this.timer = setInterval(() => {
      const currentTime = app.globalData.currentTime || 0;
      const duration = app.globalData.duration || this.data.duration;
      const isPlaying = app.globalData.isPlaying;

      // 只在值真正变化时才 setData，减少渲染压力
      const updates = {};
      if (Math.abs(currentTime - this.data.currentTime) > 0.3) {
        updates.currentTime = currentTime;
      }
      if (Math.abs(duration - this.data.duration) > 0.5) {
        updates.duration = duration;
      }
      if (isPlaying !== this.data.isPlaying) {
        updates.isPlaying = isPlaying;
      }
      if (Object.keys(updates).length > 0) {
        this.setData(updates);
      }

      // 用局部变量直接算，不依赖 setData 后的 this.data
      this.updateProgress(currentTime, duration);
      this.updateLyrics(currentTime);
    }, 300);
  },

  stopTimeUpdate: function () {
    if (this.timer) {
      clearInterval(this.timer);
      this.timer = null;
    }
  },

  updateProgress: function (currentTime, duration) {
    currentTime = currentTime != null ? currentTime : this.data.currentTime;
    duration = duration != null ? duration : this.data.duration;
    if (duration > 0) {
      const percent = (currentTime / duration) * 100;
      if (Math.abs(percent - this.data.progressPercent) > 0.1) {
        this.setData({ progressPercent: percent });
      }
    }
  },

  updateLyrics: function (currentTime) {
    currentTime = currentTime != null ? currentTime : this.data.currentTime;
    const { lyrics } = this.data;
    if (lyrics.length === 0) return;

    const index = common.getCurrentLyricIndex(lyrics, currentTime);

    if (index !== this.data.currentIndex) {
      this.setData({
        currentIndex: index,
        currentLyricId: `lyric-${index}`
      });
    }
  },

  formatTime: function (seconds) {
    return common.formatTime(seconds);
  },

  goBack: function () {
    wx.navigateBack();
  },

  togglePlay: function () {
    const currentSong = app.globalData.currentSong;
    if (!currentSong) return;

    if (app.globalData.isPlaying) {
      player.pause();
    } else {
      // 暂停后恢复：优先 resume 已有音频；没有 src 再智能拉取
      player.resume();
      // resume 里如果没有 src 且 currentSong 无 audio_url 不会播放，兜底再走 playBySong
      if (!app.globalData.isPlaying) {
        player.playBySong(currentSong);
      }
    }
    this.setData({ isPlaying: app.globalData.isPlaying });
  },

  prevSong: function () {
    player.playPrev();
    const currentSong = app.globalData.currentSong;
    this.setData({
      currentSong: currentSong,
      currentTime: 0,
      currentIndex: -1,
      isFavorite: app.isFavorite(currentSong)
    });
    this.loadSongDetail();
  },

  nextSong: function () {
    player.playNext();
    const currentSong = app.globalData.currentSong;
    this.setData({
      currentSong: currentSong,
      currentTime: 0,
      currentIndex: -1,
      isFavorite: app.isFavorite(currentSong)
    });
    this.loadSongDetail();
  },

  toggleFavorite: async function () {
    const currentSong = this.data.currentSong;
    if (!currentSong) {
      wx.showToast({ title: '当前没有播放歌曲', icon: 'none' });
      return;
    }
    const songId = currentSong.id || currentSong.song_id;
    if (!songId) {
      wx.showToast({ title: '无法获取歌曲ID', icon: 'none' });
      return;
    }

    const isFav = app.toggleFavorite(currentSong);
    this.setData({ isFavorite: isFav });

    const source = currentSong.source || 'local';
    const payload = {
      song_id: songId,
      source: source,
      title: currentSong.title || '',
      artist_name: currentSong.artist_name || '',
      cover_url: currentSong.cover_url || '',
      duration: currentSong.duration || 0
    };

    try {
      if (isFav) {
        await request.post('/favorites/songs/', payload);
        wx.showToast({ title: '收藏成功', icon: 'success' });
      } else {
        await request.del(`/favorites/songs/${songId}/?source=${source}`);
        wx.showToast({ title: '取消收藏', icon: 'none' });
      }
    } catch (err) {
      console.error('收藏操作失败:', err);
      app.toggleFavorite(currentSong);
      this.setData({ isFavorite: !isFav });
      wx.showToast({ title: '操作失败', icon: 'none' });
    }
  },

  toggleMode: function () {
    const modes = ['list_loop', 'single_loop', 'random'];
    const modeNames = ['loop', 'single', 'random'];
    const currentIndex = modes.indexOf(app.globalData.playMode);
    const nextIndex = (currentIndex + 1) % modes.length;
    player.setPlayMode(modes[nextIndex]);
    this.setData({ mode: modeNames[nextIndex] });
    const modeLabels = { 'list_loop': '列表循环', 'single_loop': '单曲循环', 'random': '随机播放' };
    wx.showToast({ title: modeLabels[modes[nextIndex]], icon: 'none', duration: 1000 });
  },

  onTouchStart: function (e) {
    this.handleTouch(e);
  },

  onTouchMove: function (e) {
    this.handleTouch(e);
  },

  onTouchEnd: function (e) {
    this.handleTouch(e);
  },

  handleTouch: function (e) {
    const query = wx.createSelectorQuery();
    query.select('.progress-bar').boundingClientRect((rect) => {
      if (!rect) return;
      const touch = e.touches ? e.touches[0] : e.changedTouches[0];
      if (!touch) return;
      const touchX = touch.clientX;
      const percent = Math.max(0, Math.min(1, (touchX - rect.left) / rect.width));
      const duration = this.data.duration || app.globalData.duration;
      const seekTime = percent * duration;
      
      player.seek(seekTime);
      this.setData({
        currentTime: seekTime,
        progressPercent: percent * 100
      });
    }).exec();
  },

  showPlaylist: function () {
    this.setData({
      showPlaylistPanel: true,
      nextQueue: [...app.globalData.nextPlayQueue],
      playListSongs: app.globalData.playList || [],
      playListIndex: app.globalData.playIndex
    });
  },

  closePlaylist: function () {
    this.setData({ showPlaylistPanel: false });
  },

  playFromQueue: function (e) {
    const index = e.currentTarget.dataset.index;
    const queue = app.globalData.nextPlayQueue;
    if (index < 0 || index >= queue.length) return;
    const song = queue[index];
    // 从队列中移除该歌曲及之前的（已被消费）
    app.globalData.nextPlayQueue = queue.slice(index + 1);
    this.setData({ showPlaylistPanel: false });
    player.playBySong(song);
    const currentSong = app.globalData.currentSong;
    this.setData({
      currentSong: currentSong,
      currentTime: 0,
      currentIndex: -1,
      isFavorite: app.isFavorite(currentSong)
    });
    this.loadSongDetail();
  },

  removeFromQueue: function (e) {
    const index = e.currentTarget.dataset.index;
    app.removeFromQueue(index);
    this.setData({ nextQueue: [...app.globalData.nextPlayQueue] });
  },

  clearQueue: function () {
    app.clearNextQueue();
    this.setData({ nextQueue: [] });
    wx.showToast({ title: '已清空播放队列', icon: 'none' });
  },

  playFromPlaylist: function (e) {
    const index = e.currentTarget.dataset.index;
    const list = app.globalData.playList;
    if (index < 0 || index >= list.length) return;
    app.globalData.playIndex = index;
    this.setData({ showPlaylistPanel: false });
    player.playBySong(list[index]);
    const currentSong = app.globalData.currentSong;
    this.setData({
      currentSong: currentSong,
      currentTime: 0,
      currentIndex: -1,
      isFavorite: app.isFavorite(currentSong)
    });
    this.loadSongDetail();
  },

  showMore: function () {
    const song = this.data.currentSong;
    const songId = song.id || song.song_id;
    const downloaded = download.isDownloaded(songId);
    const items = ['分享歌曲', '添加到歌单', downloaded ? '已下载' : '下载歌曲', '歌曲信息'];
    
    wx.showActionSheet({
      itemList: items,
      success: (res) => {
        if (res.tapIndex === 0) {
          wx.showToast({ title: '分享功能开发中', icon: 'none' });
        } else if (res.tapIndex === 1) {
          wx.showToast({ title: '添加到歌单功能开发中', icon: 'none' });
        } else if (res.tapIndex === 2) {
          if (downloaded) {
            wx.showToast({ title: '歌曲已下载', icon: 'none' });
          } else {
            this.handleDownload();
          }
        } else if (res.tapIndex === 3) {
          wx.showModal({
            title: song.title,
            content: `歌手：${song.artist_name}\n时长：${this.formatTime(song.duration || 0)}`,
            showCancel: false
          });
        }
      }
    });
  },

  // 下载歌曲
  handleDownload: async function () {
    const currentSong = this.data.currentSong;
    if (!currentSong) {
      wx.showToast({ title: '歌曲信息为空', icon: 'none' });
      return;
    }

    // 网易云歌曲需要先获取播放链接
    let songToDownload = { ...currentSong };
    if (!currentSong.audio_url && currentSong.source === 'netease') {
      wx.showLoading({ title: '获取播放链接...', mask: true });
      try {
        const res = await request.get('/netease/url/', { id: currentSong.id });
        const url = (res && res.data && res.data.url) || null;
        if (!url) {
          wx.hideLoading();
          wx.showToast({ title: '暂无可用音源', icon: 'none' });
          return;
        }
        songToDownload.audio_url = url;
        wx.hideLoading();
      } catch (e) {
        wx.hideLoading();
        wx.showToast({ title: '获取链接失败', icon: 'none' });
        return;
      }
    }

    if (!songToDownload.audio_url) {
      wx.showToast({ title: '暂无下载地址', icon: 'none' });
      return;
    }

    download.downloadSong(songToDownload).catch((err) => {
      console.error('下载失败:', err);
    });
  }
});
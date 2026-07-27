const download = require('../../utils/download');
const player = require('../../utils/player');
const common = require('../../utils/common');
const app = getApp();

Page({
  data: {
    songList: [],
    totalSize: '0 MB',
    songCount: 0,
    isEmpty: true
  },

  onShow: function () {
    this.loadDownloadList();
  },

  // 加载下载列表
  loadDownloadList: function () {
    const list = download.getDownloadList();
    const totalSize = download.formatSize(download.getTotalSize());
    
    this.setData({
      songList: list,
      totalSize: totalSize,
      songCount: list.length,
      isEmpty: list.length === 0
    });
  },

  // 播放歌曲
  playSong: function (e) {
    const index = e.currentTarget.dataset.index;
    const song = this.data.songList[index];
    if (!song) return;

    // 使用本地文件路径播放
    const playSong = {
      ...song,
      audio_url: song.filePath,
      isLocal: true
    };

    app.globalData.playList = this.data.songList.map(s => ({
      ...s,
      audio_url: s.filePath,
      isLocal: true
    }));
    app.globalData.playIndex = index;
    
    player.playBySong(playSong);

    wx.navigateTo({ url: '/pages/player/player' });
  },

  // 删除单首
  deleteSong: function (e) {
    const songId = e.currentTarget.dataset.id;
    const title = e.currentTarget.dataset.title;

    wx.showModal({
      title: '删除下载',
      content: `确定删除「${title}」吗？`,
      success: (res) => {
        if (res.confirm) {
          download.removeDownload(songId).then(() => {
            wx.showToast({ title: '已删除', icon: 'none' });
            this.loadDownloadList();
          }).catch(() => {
            wx.showToast({ title: '删除失败', icon: 'none' });
          });
        }
      }
    });
  },

  // 清空全部
  clearAll: function () {
    if (this.data.songCount === 0) return;

    wx.showModal({
      title: '清空下载',
      content: `确定删除全部 ${this.data.songCount} 首已下载歌曲吗？`,
      confirmColor: '#ff2d55',
      success: (res) => {
        if (res.confirm) {
          download.clearAll().then(() => {
            wx.showToast({ title: '已清空', icon: 'none' });
            this.loadDownloadList();
          });
        }
      }
    });
  },

  // 格式化时长
  formatDuration: function (seconds) {
    return common.formatTime(seconds || 0);
  },

  // 格式化大小
  formatSize: function (bytes) {
    return download.formatSize(bytes || 0);
  }
});

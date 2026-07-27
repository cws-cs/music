const cache = require('./cache');

const DOWNLOAD_LIST_KEY = 'downloaded_songs';

// 获取所有已下载歌曲
function getDownloadList() {
  return cache.get(DOWNLOAD_LIST_KEY, []);
}

// 保存下载列表
function saveDownloadList(list) {
  cache.set(DOWNLOAD_LIST_KEY, list);
}

// 检查歌曲是否已下载
function isDownloaded(songId) {
  const list = getDownloadList();
  return list.some(item => item.songId === songId || item.id === songId);
}

// 获取单首已下载歌曲信息
function getDownloadedSong(songId) {
  const list = getDownloadList();
  return list.find(item => item.songId === songId || item.id === songId) || null;
}

// 下载歌曲
function downloadSong(song) {
  return new Promise((resolve, reject) => {
    if (!song || !song.audio_url) {
      reject(new Error('歌曲音频地址为空'));
      return;
    }

    const songId = song.id || song.song_id;
    if (isDownloaded(songId)) {
      reject(new Error('歌曲已下载'));
      return;
    }

    wx.showLoading({ title: '下载中...', mask: true });

    const downloadTask = wx.downloadFile({
      url: song.audio_url,
      success: (res) => {
        if (res.statusCode === 200) {
          // 保存到本地永久存储
          wx.saveFile({
            tempFilePath: res.tempFilePath,
            success: (saveRes) => {
              // 记录下载信息
              const list = getDownloadList();
              const songInfo = {
                songId: songId,
                id: songId,
                title: song.title,
                artist_name: song.artist_name || song.artist || '',
                cover_url: song.cover_url || '',
                filePath: saveRes.savedFilePath,
                size: saveRes.size || 0,
                duration: song.duration || 0,
                source: song.source || 'local',
                downloadTime: Date.now()
              };
              list.unshift(songInfo);
              saveDownloadList(list);
              wx.hideLoading();
              wx.showToast({ title: '下载成功', icon: 'success' });
              resolve(songInfo);
            },
            fail: (err) => {
              wx.hideLoading();
              wx.showToast({ title: '保存失败', icon: 'none' });
              reject(err);
            }
          });
        } else {
          wx.hideLoading();
          wx.showToast({ title: '下载失败', icon: 'none' });
          reject(new Error('下载失败，状态码：' + res.statusCode));
        }
      },
      fail: (err) => {
        wx.hideLoading();
        wx.showToast({ title: '下载失败', icon: 'none' });
        reject(err);
      }
    });

    // 监听下载进度
    downloadTask.onProgressUpdate((res) => {
      if (res.progress % 20 === 0) {
        wx.showLoading({ title: `下载中 ${res.progress}%`, mask: true });
      }
    });
  });
}

// 删除已下载歌曲
function removeDownload(songId) {
  return new Promise((resolve, reject) => {
    const list = getDownloadList();
    const index = list.findIndex(item => item.songId === songId || item.id === songId);
    
    if (index === -1) {
      reject(new Error('歌曲不存在'));
      return;
    }

    const song = list[index];
    
    // 删除本地文件
    wx.removeSavedFile({
      filePath: song.filePath,
      success: () => {
        list.splice(index, 1);
        saveDownloadList(list);
        resolve(true);
      },
      fail: (err) => {
        // 文件删除失败也移除记录
        list.splice(index, 1);
        saveDownloadList(list);
        resolve(true);
      }
    });
  });
}

// 获取已下载歌曲总大小（字节）
function getTotalSize() {
  const list = getDownloadList();
  return list.reduce((total, item) => total + (item.size || 0), 0);
}

// 格式化文件大小
function formatSize(bytes) {
  if (bytes < 1024) {
    return bytes + ' B';
  } else if (bytes < 1024 * 1024) {
    return (bytes / 1024).toFixed(1) + ' KB';
  } else {
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  }
}

// 清空所有下载
function clearAll() {
  return new Promise((resolve) => {
    const list = getDownloadList();
    const tasks = list.map(song => {
      return new Promise((res) => {
        wx.removeSavedFile({
          filePath: song.filePath,
          complete: () => res()
        });
      });
    });

    Promise.all(tasks).then(() => {
      saveDownloadList([]);
      resolve(true);
    });
  });
}

// 获取歌曲本地路径（用于播放时优先本地）
function getLocalAudioPath(songId) {
  const song = getDownloadedSong(songId);
  return song ? song.filePath : null;
}

module.exports = {
  getDownloadList,
  isDownloaded,
  getDownloadedSong,
  downloadSong,
  removeDownload,
  getTotalSize,
  formatSize,
  clearAll,
  getLocalAudioPath
};

const app = getApp();
const download = require('./download');
let innerAudioContext = null;
// 记录"当前已加载进音频上下文的歌曲"，只在 play() 设 src 时更新。
// 不要用 app.globalData.currentSong 来判断是否同一首，它会被外部提前改写。
let loadedSong = null;
// 主动轮询播放进度的定时器，不依赖 onTimeUpdate 回调
let progressTimer = null;

function initPlayer() {
  if (!innerAudioContext) {
    innerAudioContext = wx.createInnerAudioContext();

    innerAudioContext.obeyMuteSwitch = false;
    innerAudioContext.volume = 1.0;

    console.log('音频上下文创建成功:', innerAudioContext);

    innerAudioContext.onPlay(() => {
      console.log('音频开始播放');
      app.globalData.isPlaying = true;
      startProgressTimer();
    });

    innerAudioContext.onPause(() => {
      console.log('音频暂停');
      app.globalData.isPlaying = false;
    });

    innerAudioContext.onStop(() => {
      console.log('音频停止');
      app.globalData.isPlaying = false;
      stopProgressTimer();
    });

    innerAudioContext.onEnded(() => {
      console.log('音频播放结束');
      stopProgressTimer();
      handleEnded();
    });

    // 保留 onTimeUpdate 作为补充（某些版本能触发），但主要靠定时器轮询
    innerAudioContext.onTimeUpdate(() => {
      const ct = innerAudioContext.currentTime || 0;
      const dur = innerAudioContext.duration || 0;
      if (ct > 0) app.globalData.currentTime = ct;
      if (dur > 0) app.globalData.duration = dur;
    });

    innerAudioContext.onError((err) => {
      console.error('播放器错误:', err);
      app.globalData.isPlaying = false;
      stopProgressTimer();
      const song = app.globalData.currentSong;
      const title = song ? song.title : '';
      wx.showToast({
        title: title ? `${title} 播放失败` : '播放失败',
        icon: 'none',
        duration: 2500
      });
    });

    innerAudioContext.onCanplay(() => {
      const dur = innerAudioContext.duration || 0;
      console.log('音频可以播放了, duration:', dur);
      if (dur > 0) {
        app.globalData.duration = dur;
      }
    });
  }
  return innerAudioContext;
}

// 主动轮询 currentTime / duration，不依赖 onTimeUpdate
function startProgressTimer() {
  stopProgressTimer();
  let warned30Seconds = false;
  progressTimer = setInterval(() => {
    if (!innerAudioContext) return;
    const ct = innerAudioContext.currentTime || 0;
    const dur = innerAudioContext.duration || 0;
    if (ct >= 0) app.globalData.currentTime = ct;
    if (dur > 0) app.globalData.duration = dur;
    
    const userInfo = app.globalData.userInfo;
    if (!userInfo || !userInfo.is_vip) {
      if (ct >= 28 && ct < 31 && !warned30Seconds) {
        warned30Seconds = true;
        wx.showToast({
          title: '非VIP用户只能试听30秒',
          icon: 'none',
          duration: 3000
        });
      }
    }
  }, 250);
}

function stopProgressTimer() {
  if (progressTimer) {
    clearInterval(progressTimer);
    progressTimer = null;
  }
}

function play(song) {
  const player = initPlayer();
  
  // 优先使用本地下载文件
  const songId = song.id || song.song_id;
  const localPath = download.getLocalAudioPath(songId);
  if (localPath && !song.isLocal) {
    console.log('使用本地文件播放:', song.title);
    song = { ...song, audio_url: localPath, isLocal: true };
  }
  
  app.setCurrentSong(song);

  console.log('播放歌曲:', song);
  console.log('音频URL:', song.audio_url);

  if (!song.audio_url) {
    console.log('无直链，转 playBySong 解锁/拉取');
    playBySong(song);
    return;
  }

  player.stop();

  let playUrl = song.audio_url;
  if (!song.isLocal && app.globalData.token) {
    const token = app.globalData.token;
    const separator = playUrl.includes('?') ? '&' : '?';
    playUrl = playUrl + separator + 'token=' + encodeURIComponent(token);
  }

  player.src = playUrl;
  player.title = song.title;
  loadedSong = song;

  console.log('设置src:', player.src);

  app.globalData.currentTime = 0;
  app.globalData.isPlaying = true;
  player.play();

  recordPlayHistory(song);
}

// 智能播放：有 audio_url 直接播；网易云歌曲缺 url 时自动拉直链（含 VIP/灰歌解锁）
async function playBySong(song) {
  if (!song) {
    wx.showToast({ title: '歌曲信息为空', icon: 'none' });
    return;
  }

  // 用 loadedSong 判断"当前音频里加载的是不是这首歌"
  const sameSong = loadedSong && loadedSong.id === song.id && innerAudioContext && innerAudioContext.src;

  app.setCurrentSong(song);

  if (sameSong) {
    if (!app.globalData.isPlaying) {
      console.log('同一首歌且已有 src，直接 resume');
      innerAudioContext.play();
      app.globalData.isPlaying = true;
      startProgressTimer();
    }
    return;
  }

  if (song.audio_url) {
    play(song);
    return;
  }

  // 兼容：songData 没显式带 source，但播放列表里对应项带了
  let source = song.source;
  if (!source && app.globalData.playList && song.id != null) {
    const found = app.globalData.playList.find(s => s.id === song.id);
    if (found) source = found.source;
  }

  if ((source === 'netease' || song.netease_id) && song.id != null) {
    wx.showLoading({ title: '获取播放链接...', mask: true });
    try {
      const request = require('./request');
      const res = await request.get('/netease/url/', { id: song.id });
      const url = (res && res.data && res.data.url) || null;
      if (!url) {
        wx.showToast({ title: '暂无可用音源', icon: 'none' });
        return;
      }
      const token = app.globalData.token;
      const proxyUrl = `http://127.0.0.1:8000/api/v1/netease/audio/?url=${encodeURIComponent(url)}&token=${encodeURIComponent(token || '')}`;
      play(Object.assign({}, song, { audio_url: proxyUrl }));
    } catch (e) {
      console.error('获取播放链接失败:', e);
      wx.showToast({ title: '获取链接失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
    return;
  }

  wx.showToast({ title: '音频地址为空', icon: 'none' });
}

function pause() {
  if (innerAudioContext && app.globalData.isPlaying) {
    app.globalData.isPlaying = false;
    innerAudioContext.pause();
  }
}

function toggle() {
  if (app.globalData.isPlaying) {
    pause();
  } else {
    resume();
  }
}

function resume() {
  if (app.globalData.isPlaying) {
    return;
  }
  if (innerAudioContext && innerAudioContext.src) {
    app.globalData.isPlaying = true;
    innerAudioContext.play();
    startProgressTimer();
    return;
  }
  if (loadedSong && loadedSong.audio_url) {
    play(loadedSong);
    return;
  }
  if (app.globalData.currentSong) {
    playBySong(app.globalData.currentSong);
  }
}

function stop() {
  if (innerAudioContext) {
    innerAudioContext.stop();
    app.globalData.isPlaying = false;
  }
  stopProgressTimer();
  loadedSong = null;
}

function seek(time) {
  if (innerAudioContext) {
    innerAudioContext.seek(time);
    // seek 后立即更新一次 currentTime，避免歌词跳变延迟
    app.globalData.currentTime = time;
  }
}

function handleEnded() {
  const mode = app.globalData.playMode;
  const list = app.globalData.playList;
  const index = app.globalData.playIndex;

  // 优先消费"下一首播放"队列
  const nextSong = app.getNextFromQueue();
  if (nextSong) {
    playBySong(nextSong);
    return;
  }

  if (mode === 'single_loop') {
    const player = initPlayer();
    player.seek(0);
    player.play();
    startProgressTimer();
  } else if (mode === 'random') {
    const randomIndex = Math.floor(Math.random() * list.length);
    app.globalData.playIndex = randomIndex;
    playBySong(list[randomIndex]);
  } else {
    if (index < list.length - 1) {
      app.globalData.playIndex = index + 1;
      playBySong(list[index + 1]);
    } else {
      app.globalData.playIndex = 0;
      playBySong(list[0]);
    }
  }
}

function playPrev() {
  const list = app.globalData.playList;
  const index = app.globalData.playIndex;

  if (app.globalData.playMode === 'random') {
    const randomIndex = Math.floor(Math.random() * list.length);
    app.globalData.playIndex = randomIndex;
    playBySong(list[randomIndex]);
  } else {
    const prevIndex = index > 0 ? index - 1 : list.length - 1;
    app.globalData.playIndex = prevIndex;
    playBySong(list[prevIndex]);
  }
}

function playNext() {
  // 优先消费"下一首播放"队列（用户手动切下一首也要消费）
  const nextSong = app.getNextFromQueue();
  if (nextSong) {
    playBySong(nextSong);
    return;
  }

  const list = app.globalData.playList;
  const index = app.globalData.playIndex;

  if (app.globalData.playMode === 'random') {
    const randomIndex = Math.floor(Math.random() * list.length);
    app.globalData.playIndex = randomIndex;
    playBySong(list[randomIndex]);
  } else {
    const nextIndex = index < list.length - 1 ? index + 1 : 0;
    app.globalData.playIndex = nextIndex;
    playBySong(list[nextIndex]);
  }
}

function setPlayMode(mode) {
  app.setPlayMode(mode);
}

// 添加到"下一首播放"队列
function addToNext(song) {
  if (!song || !song.id) {
    wx.showToast({ title: '歌曲信息不完整', icon: 'none' });
    return;
  }
  const added = app.addToNextQueue(song);
  if (added) {
    wx.showToast({ title: '已添加到下一首播放', icon: 'none', duration: 1500 });
  } else {
    wx.showToast({ title: '已在播放队列中', icon: 'none', duration: 1500 });
  }
}

function getAudioContext() {
  if (!innerAudioContext) {
    initPlayer();
  }
  return innerAudioContext;
}

function recordPlayHistory(song) {
  if (!song || !song.id) {
    console.warn('[历史] 歌曲信息不完整，跳过:', song);
    return;
  }
  try {
    const request = require('./request');
    request.post('/music/play/', {
      song_id: song.id,
      source: song.source,
      title: song.title,
      artist_name: song.artist_name,
      cover_url: song.cover_url,
      duration: song.duration || 0
    }).then(() => {
      console.log('[历史] 写入成功:', song.title, 'source=', song.source || 'local');
    }).catch((err) => {
      console.error('[历史] 写入失败:', err);
    });
  } catch (e) {
    console.error('记录播放历史失败:', e);
  }
}

module.exports = {
  initPlayer,
  play,
  playBySong,
  pause,
  toggle,
  resume,
  stop,
  seek,
  playPrev,
  playNext,
  setPlayMode,
  getAudioContext,
  addToNext
};

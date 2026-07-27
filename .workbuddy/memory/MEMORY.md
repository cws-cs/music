# 项目长期记忆

## 架构总览
音乐播放项目，前后端分离：
- 后端 words_api：Django 6 + DRF + MySQL + Redis，端口 8000
- 前端 words_front：微信小程序
- Node 服务 services/：NeteaseCloudMusicApi(:3000) + unm-shim(:4000)

## 网易云音源 + VIP/灰歌解锁（已接通，核心架构）
- 后端 words_api/apps/netease/ 提供 search/url/lyric/detail 四个公开接口；
  但前端搜索/URL 实际走的是 words_api/apps/music/ 下的 NeteaseSearchView/NeteaseUrlView。
- SongUrlView / NeteaseUrlView 两步降级：先打 NCMA /song/url，url 为空（VIP/灰歌）则调 unm-shim /match?id=，
  返回带 source 字段（netease/kuwo/kugou 等）。
- **接法决策**：接法 A（UNM 当 HTTP 代理）已证明失败——NCMA 走 HTTPS，UNM 无法 MITM，
  TLS ECONNRESET；且 NCMA 序列化 axios 循环引用错误崩溃。最终用接法 B：
  unm-shim/shim.js 调 @unblockneteasemusic/server 导出的 match(id, sources) 库函数。
- **封面 404 修复**：words_api/apps/music/views.py 里 NETEASE_API_BASE 曾错写成
  "https://music.163.com/api"，导致请求打到网易云官方 API；且用 pic_id 硬拼封面 URL 格式错误。
  已改为 "http://127.0.0.1:3000"，搜索改用 NCMA /cloudsearch，封面直接取 `al.picUrl`。
- unm-shim 默认音源优先级：['bilibili','kugou','kuwo','migu','qq']；
  migu 需 MIGU_COOKIE、qq 需 QQ_COOKIE，未配则跳过。
- 前端 utils/player.js playBySong(song)：缺 audio_url 且 source==='netease' 时自动拉 /netease/url/；
  handleEnded/playNext/playPrev 均改用它，切歌自动解锁。

## 服务启动（重启电脑后需手动）
- Django：cd words_api && python manage.py runserver 0.0.0.0:8000
- NCMA：cd services/NeteaseCloudMusicApi && PORT=3000 node app.js
- unm-shim：cd services/unm-shim && node shim.js

## 网络环境注意
- GitHub 被墙：NCMA 源码用 gitee 镜像 mengyifan0/NeteaseCloudMusicApi
- npm 全程用 --registry=https://registry.npmmirror.com

## 收藏功能（本地+在线双轨，已接通）
- 后端 apps/favorites/：SongFavorite 模型 song FK nullable + online_* 字段（同 PlayHistory 模式）；
  permission_classes=[] 匿名兜底（关联 __anonymous__ 用户）；
  POST 按 source 分流本地/在线，DELETE 支持 ?source= 查询参数。
- 前端 app.js：favoriteSongIds 用复合 key（source_id），getFavoriteKey(song) 生成 key；
  toggleFavorite/isFavorite 接收 song 对象而非 songId；
  syncFavorites() 启动时从后端同步收藏状态。
- 前端 player.js toggleFavorite：去掉 auth 守卫，传全量字段。
- 各页面 songData 必须带 source 字段（local/netease），否则收藏 key 会默认 local 导致冲突。

## 下一首播放功能（已实现）
- app.globalData.nextPlayQueue 数组管理"下一首播放队列"
- handleEnded（自然播完）和 playNext（手动切下一首）都优先消费队列队首；
  playPrev 不消费队列
- 各列表页（search/home/favorites/history/playlist-detail）有"⏭"按钮（catchtap 阻止冒泡）
  调 player.addToNext(songData)
- 播放器页面 ☰ 按钮弹出播放列表面板，展示队列+播放列表，可删除/清空队列

## 限制（必须遵守）
- 仅限本地学习，不可公网部署对外提供播放
- 外部音源随时失效，小众独家曲目可能匹配不到
- 播放链接短期有效，不可持久缓存，每次实时请求

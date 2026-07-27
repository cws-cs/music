const request = require('../../utils/request');
const app = getApp();

Page({
  data: {
    activeTab: '全部',
    playlists: [],
    categories: []
  },

  onLoad: function (options) {
    if (options && options.name) {
      this.setData({ activeTab: options.name });
    }
    this.loadData();
  },

  onShow: function () {
    if (typeof this.getTabBar === 'function' && this.getTabBar()) {
      this.getTabBar().setData({ currentIndex: 1 });
    }
  },

  async loadData() {
    wx.showLoading({ title: '加载中...' });
    try {
      const playlistsRes = await request.get('/playlists/official/');
      const categoriesRes = await request.get('/music/categories/');

      const defaultCover = 'https://picsum.photos/seed/music/393/393';

      const playlists = (playlistsRes.data.results || []).slice(0, 6).map((p) => ({
        ...p,
        cover_url: p.cover_url || defaultCover
      }));

      this.setData({
        playlists,
        categories: categoriesRes.data || []
      });
    } catch (err) {
      console.error('加载数据失败:', err);
      wx.showToast({ title: '加载失败，请稍后重试', icon: 'none', mask: true });
    } finally {
      wx.hideLoading();
    }
  },

  switchTab(e) {
    const tab = e.currentTarget.dataset.tab;
    this.setData({ activeTab: tab });
  },

  goPlaylistDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/playlist-detail/playlist-detail?id=${id}&type=official`
    });
  },

  goCategoryDetail(e) {
    const name = e.currentTarget.dataset.name;
    wx.showToast({ title: `${name}分类`, icon: 'none', mask: true });
  },

  goSearch() {
    wx.navigateTo({ url: '/pages/search/search' });
  }
});
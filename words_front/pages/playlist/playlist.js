const request = require('../../utils/request');
const auth = require('../../utils/auth');
const player = require('../../utils/player');
const app = getApp();

Page({
  data: {
    activeTab: 'official',
    officialPlaylists: [],
    userPlaylists: [],
    defaultCover: 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20playlist%20cover%20blue%20gradient&image_size=square',
    showModal: false,
    isEditing: false,
    editId: null,
    formData: {
      name: '',
      description: ''
    },
    currentSong: null,
    isPlaying: false
  },

  onLoad: function () {
    this.loadOfficialPlaylists();
  },

  onShow: function () {
    if (this.data.activeTab === 'my') {
      this.loadUserPlaylists();
    }
    this.setData({
      currentSong: app.globalData.currentSong,
      isPlaying: app.globalData.isPlaying
    });
    
    if (typeof this.getTabBar === 'function' && this.getTabBar()) {
      this.getTabBar().setData({
        currentIndex: 2,
        currentSong: app.globalData.currentSong,
        isPlaying: app.globalData.isPlaying
      });
    }
  },

  switchTab: function (e) {
    const tab = e.currentTarget.dataset.tab;
    this.setData({ activeTab: tab });
    if (tab === 'official') {
      this.loadOfficialPlaylists();
    } else {
      this.loadUserPlaylists();
    }
  },

  loadOfficialPlaylists: async function () {
    try {
      const defaultCovers = [
        'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20playlist%20cover%20pop%20colorful&image_size=square',
        'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20playlist%20cover%20chinese%20traditional&image_size=square',
        'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20playlist%20cover%20relaxing%20night&image_size=square',
        'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20playlist%20cover%20workout%20energetic&image_size=square',
        'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20playlist%20cover%20romantic%20love&image_size=square',
        'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20playlist%20cover%20classical%20piano&image_size=square'
      ];
      const res = await request.get('/playlists/official/');
      const officialPlaylists = (res.data.results || []).map((p, i) => ({
        ...p,
        cover_url: p.cover_url || defaultCovers[i % defaultCovers.length]
      }));
      this.setData({ officialPlaylists });
    } catch (err) {
      console.error('加载官方歌单失败:', err);
      wx.showToast({ title: '加载失败，请稍后重试', icon: 'none' });
    }
  },

  loadUserPlaylists: async function () {
    if (!auth.checkLogin()) {
      this.setData({ userPlaylists: [] });
      return;
    }
    try {
      const res = await request.get('/playlists/user/');
      this.setData({ userPlaylists: res.data || [] });
    } catch (err) {
      console.error('加载用户歌单失败:', err);
    }
  },

  goDetail: function (e) {
    const id = e.currentTarget.dataset.id;
    const type = e.currentTarget.dataset.type;
    wx.navigateTo({
      url: `/pages/playlist-detail/playlist-detail?id=${id}&type=${type}`
    });
  },

  showCreateModal: function () {
    if (!auth.checkLogin()) return;
    this.setData({
      showModal: true,
      isEditing: false,
      editId: null,
      formData: { name: '', description: '' }
    });
  },

  hideModal: function () {
    this.setData({ showModal: false });
  },

  onFormInput: function (e) {
    const field = e.currentTarget.dataset.field;
    this.setData({
      [`formData.${field}`]: e.detail.value
    });
  },

  submitPlaylist: async function () {
    const { formData, isEditing, editId } = this.data;
    if (!formData.name.trim()) {
      wx.showToast({ title: '请输入歌单名称', icon: 'none' });
      return;
    }

    try {
      if (isEditing) {
        await request.put(`/playlists/user/${editId}/`, {
          name: formData.name.trim(),
          description: formData.description.trim()
        });
        wx.showToast({ title: '更新成功', icon: 'success' });
      } else {
        await request.post('/playlists/user/', {
          name: formData.name.trim(),
          description: formData.description.trim()
        });
        wx.showToast({ title: '创建成功', icon: 'success' });
      }
      this.hideModal();
      this.loadUserPlaylists();
    } catch (err) {
      console.error('操作失败:', err);
      wx.showToast({ title: '操作失败，请稍后重试', icon: 'none' });
    }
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

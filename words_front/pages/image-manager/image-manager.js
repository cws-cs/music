const request = require('../../utils/request.js');

Page({
  data: {
    activeTab: 'cover',
    images: []
  },

  onShow: function () {
    this.loadImages();
  },

  switchTab: function (e) {
    const tab = e.currentTarget.dataset.tab;
    this.setData({ activeTab: tab });
    this.loadImages();
  },

  loadImages: async function () {
    wx.showLoading({ title: '加载中...' });
    try {
      const res = await request.get('/upload/list/', {
        type: this.data.activeTab
      });
      this.setData({ images: res.data.results || [] });
    } catch (err) {
      console.error('加载图片失败:', err);
      wx.showToast({ title: '加载失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  chooseImage: function () {
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePath = res.tempFiles[0].tempFilePath;
        this.uploadImage(tempFilePath);
      },
      fail: () => {
        wx.showToast({ title: '请选择图片', icon: 'none' });
      }
    });
  },

  uploadImage: async function (filePath) {
    wx.showLoading({ title: '上传中...' });
    try {
      const token = wx.getStorageSync('token');
      const formData = {
        image_type: this.data.activeTab,
        name: '自定义图片'
      };

      const uploadTask = wx.uploadFile({
        url: 'http://localhost:8000/api/v1/upload/image/',
        filePath: filePath,
        name: 'file',
        formData: formData,
        header: {
          'Authorization': `Bearer ${token}`
        },
        success: (res) => {
          const result = JSON.parse(res.data);
          if (result.image_url) {
            wx.showToast({ title: '上传成功', icon: 'success' });
            this.loadImages();
          } else {
            wx.showToast({ title: result.detail || '上传失败', icon: 'none' });
          }
        },
        fail: () => {
          wx.showToast({ title: '上传失败', icon: 'none' });
        },
        complete: () => {
          wx.hideLoading();
        }
      });

      uploadTask.onProgressUpdate((res) => {
        console.log('上传进度:', res.progress);
      });
    } catch (err) {
      console.error('上传图片失败:', err);
      wx.hideLoading();
      wx.showToast({ title: '上传失败', icon: 'none' });
    }
  },

  setDefault: function (e) {
    const url = e.currentTarget.dataset.url;
    wx.setStorageSync('defaultImage', url);
    wx.showToast({ title: '已设为默认图片', icon: 'success' });
    
    const pages = getCurrentPages();
    if (pages.length > 0) {
      const currentPage = pages[pages.length - 1];
      if (currentPage.onShow) {
        currentPage.onShow();
      }
    }
  },

  deleteImage: async function (e) {
    const id = e.currentTarget.dataset.id;
    wx.showModal({
      title: '确认删除',
      content: '确定要删除这张图片吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            await request.delete(`/upload/${id}/delete/`);
            wx.showToast({ title: '删除成功', icon: 'success' });
            this.loadImages();
          } catch (err) {
            wx.showToast({ title: '删除失败', icon: 'none' });
          }
        }
      }
    });
  }
});
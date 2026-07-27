const BASE_URL = 'http://localhost:8000/api/v1';

function showToast(title, icon = 'none') {
  wx.showToast({
    title,
    icon,
    duration: 2000,
    mask: true
  });
}

function request(options) {
  const app = getApp();
  const token = app.globalData.token;

  return new Promise((resolve, reject) => {
    wx.request({
      url: BASE_URL + options.url,
      method: options.method || 'GET',
      data: options.data || {},
      header: {
        'Content-Type': 'application/json',
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
      },
      success: (res) => {
        if (res.statusCode === 401) {
          app.logout();
          wx.navigateTo({ url: '/pages/login/login' });
          reject(res);
        } else if (res.statusCode === 200) {
          if (res.data.code === 200) {
            resolve(res.data);
          } else if (res.data.code === 401) {
            app.logout();
            wx.navigateTo({ url: '/pages/login/login' });
            reject(res.data);
          } else {
            showToast(res.data.message || '操作失败');
            reject(res.data);
          }
        } else {
          showToast('请求失败: ' + res.statusCode);
          reject(res);
        }
      },
      fail: (err) => {
        console.error('网络请求失败:', err);
        showToast('网络连接失败，请检查网络');
        reject(err);
      }
    });
  });
}

module.exports = {
  get: (url, data) => request({ url, method: 'GET', data }),
  post: (url, data) => request({ url, method: 'POST', data }),
  put: (url, data) => request({ url, method: 'PUT', data }),
  del: (url, data) => request({ url, method: 'DELETE', data })
};

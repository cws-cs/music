const request = require('./request');
const app = getApp();

function register(data) {
  return request.post('/users/register/', data).then(res => {
    if (res.data && res.data.access_token) {
      res.data.token = res.data.access_token;
    }
    return res;
  });
}

function login(data) {
  return request.post('/users/login/', data).then(res => {
    if (res.data && res.data.access_token) {
      res.data.token = res.data.access_token;
    }
    return res;
  });
}

function logout() {
  return request.post('/users/logout/');
}

function getProfile() {
  return request.get('/users/profile/');
}

function checkLogin() {
  return app.globalData.isLoggedIn;
}

function getUserInfo() {
  return app.globalData.userInfo;
}

function requireLogin(callback) {
  if (!checkLogin()) {
    wx.showModal({
      title: '提示',
      content: '请先登录',
      confirmText: '去登录',
      success: (res) => {
        if (res.confirm) {
          wx.navigateTo({ url: '/pages/login/login' });
        }
      }
    });
    return false;
  }
  if (callback) {
    callback();
  }
  return true;
}

function saveUserInfo(userInfo) {
  app.globalData.userInfo = userInfo;
  wx.setStorageSync('userInfo', userInfo);
}

module.exports = {
  register,
  login,
  logout,
  getProfile,
  checkLogin,
  getUserInfo,
  requireLogin,
  saveUserInfo
};

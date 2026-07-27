function set(key, data) {
  try {
    wx.setStorageSync(key, data);
    return true;
  } catch (e) {
    console.error('缓存设置失败:', e);
    return false;
  }
}

function get(key, defaultValue = null) {
  try {
    const data = wx.getStorageSync(key);
    return data !== '' ? data : defaultValue;
  } catch (e) {
    console.error('缓存获取失败:', e);
    return defaultValue;
  }
}

function remove(key) {
  try {
    wx.removeStorageSync(key);
    return true;
  } catch (e) {
    console.error('缓存删除失败:', e);
    return false;
  }
}

function clear() {
  try {
    wx.clearStorageSync();
    return true;
  } catch (e) {
    console.error('缓存清空失败:', e);
    return false;
  }
}

function getInfo() {
  try {
    const info = wx.getStorageInfoSync();
    return info;
  } catch (e) {
    console.error('缓存信息获取失败:', e);
    return null;
  }
}

module.exports = {
  set,
  get,
  remove,
  clear,
  getInfo
};

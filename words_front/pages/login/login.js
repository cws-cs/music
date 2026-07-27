const auth = require('../../utils/auth');
const app = getApp();

Page({
  data: {
    isRegister: false,
    loading: false,
    username: '',
    password: '',
    email: '',
    phone: '',
    isAgree: false
  },

  onUsernameInput(e) {
    this.setData({ username: e.detail.value });
  },

  onPasswordInput(e) {
    this.setData({ password: e.detail.value });
  },

  onEmailInput(e) {
    this.setData({ email: e.detail.value });
  },

  onPhoneInput(e) {
    this.setData({ phone: e.detail.value });
  },

  toggleAgree() {
    this.setData({ isAgree: !this.data.isAgree });
  },

  toggleMode() {
    this.setData({ 
      isRegister: !this.data.isRegister,
      username: '',
      password: '',
      email: '',
      phone: '',
      isAgree: false
    });
  },

  async handleSubmit() {
    if (this.data.isRegister) {
      if (!this.data.username) {
        wx.showToast({ title: '请输入用户名', icon: 'none' });
        return;
      }
      if (!this.data.email) {
        wx.showToast({ title: '请输入邮箱', icon: 'none' });
        return;
      }
      if (!this.data.password) {
        wx.showToast({ title: '请输入密码', icon: 'none' });
        return;
      }
      if (!this.data.isAgree) {
        wx.showToast({ title: '请同意服务条款', icon: 'none' });
        return;
      }

      this.setData({ loading: true });
      try {
        const res = await auth.register({
          username: this.data.username,
          email: this.data.email,
          password: this.data.password
        });
        const userInfo = {
          userId: res.data.user_id,
          username: res.data.username,
          email: res.data.email
        };
        app.login(userInfo, res.data.token);
        wx.switchTab({ url: '/pages/home/home' });
      } catch (err) {
        console.error('注册失败:', err);
      } finally {
        this.setData({ loading: false });
      }
    } else {
      if (!this.data.username) {
        wx.showToast({ title: '请输入用户名', icon: 'none' });
        return;
      }
      if (!this.data.password) {
        wx.showToast({ title: '请输入密码', icon: 'none' });
        return;
      }

      this.setData({ loading: true });
      try {
        const res = await auth.login({
          username: this.data.username,
          password: this.data.password
        });
        const userInfo = {
          userId: res.data.user_id,
          username: res.data.username,
          email: res.data.email
        };
        app.login(userInfo, res.data.token);
        wx.switchTab({ url: '/pages/home/home' });
      } catch (err) {
        console.error('登录失败:', err);
      } finally {
        this.setData({ loading: false });
      }
    }
  }
});
const app = getApp()
const request = require('../../utils/request')

Page({
  data: {
    currentPlan: 0,
    planPrices: [12, 68, 128],
    planNames: ['月度会员', '半年会员', '年度会员'],
    planKeys: ['month', 'half_year', 'year'],
    isVip: false,
    vipExpireTime: null
  },

  onLoad: function (options) {
    this.loadVipStatus()
  },

  onShow: function () {
    this.loadVipStatus()
  },

  loadVipStatus: async function () {
    if (!app.globalData.token) return
    try {
      const res = await request.get('/users/vip/status/')
      this.setData({
        isVip: res.data.is_vip || false,
        vipExpireTime: res.data.vip_expire_time || null
      })
    } catch (e) {
      console.error('获取VIP状态失败:', e)
    }
  },

  selectPlan: function (e) {
    const index = parseInt(e.currentTarget.dataset.index)
    this.setData({
      currentPlan: index
    })
    wx.vibrateShort({
      type: 'light'
    })
  },

  purchaseVIP: function () {
    if (!app.globalData.token) {
      wx.showToast({ title: '请先登录', icon: 'none' })
      wx.navigateTo({ url: '/pages/login/login' })
      return
    }

    const planName = this.data.planNames[this.data.currentPlan]
    const price = this.data.planPrices[this.data.currentPlan]
    const planKey = this.data.planKeys[this.data.currentPlan]
    
    wx.showModal({
      title: '确认开通',
      content: `您即将开通${planName}，费用为¥${price}`,
      confirmText: '确认支付',
      confirmColor: '#ffd700',
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '处理中...', mask: true })
          
          try {
            const resp = await request.post('/users/vip/purchase/', { plan: planKey })
            wx.hideLoading()
            
            wx.showToast({
              title: '开通成功',
              icon: 'success',
              duration: 2000
            })
            
            app.globalData.userInfo.is_vip = true
            this.setData({ isVip: true })
            
            setTimeout(() => {
              wx.navigateBack()
            }, 2000)
          } catch (e) {
            wx.hideLoading()
            wx.showToast({ title: '开通失败', icon: 'none' })
            console.error('VIP购买失败:', e)
          }
        }
      }
    })
  },

  showRecord: function () {
    wx.showToast({
      title: '暂无开通记录',
      icon: 'none'
    })
  },

  showHelp: function () {
    wx.showModal({
      title: '帮助中心',
      content: '如有疑问，请联系客服：music@support.com',
      showCancel: false
    })
  }
})
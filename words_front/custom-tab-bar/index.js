const app = getApp();

Component({
  data: {
    currentIndex: 0
  },

  lifetimes: {
    attached: function() {
      this.updateTabBar();
    }
  },

  pageLifetimes: {
    show: function() {
      this.updateTabBar();
    }
  },

  methods: {
    updateTabBar: function() {
      const pages = getCurrentPages();
      if (pages.length > 0) {
        const currentPage = pages[pages.length - 1];
        if (currentPage && currentPage.route) {
          const pagePath = '/' + currentPage.route;
          
          const tabPaths = [
            '/pages/home/home',
            '/pages/favorites/favorites',
            '/pages/category/category',
            '/pages/profile/profile'
          ];
          
          const index = tabPaths.indexOf(pagePath);
          if (index !== -1) {
            this.setData({ currentIndex: index });
          }
        }
      }
    },

    switchTab: function(e) {
      const path = e.currentTarget.dataset.path;
      wx.switchTab({ url: path });
    },

    goPlayer: function() {
      wx.navigateTo({ url: '/pages/player/player' });
    }
  }
});
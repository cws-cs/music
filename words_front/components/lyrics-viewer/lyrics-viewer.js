Component({
  properties: {
    lyrics: {
      type: Array,
      value: []
    },
    currentIndex: {
      type: Number,
      value: -1
    }
  },

  data: {
    currentLineId: ''
  },

  observers: {
    currentIndex: function (newVal) {
      if (newVal >= 0) {
        this.setData({
          currentLineId: 'line-' + newVal
        });
      } else {
        this.setData({
          currentLineId: ''
        });
      }
    }
  }
});

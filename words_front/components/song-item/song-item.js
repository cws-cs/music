Component({
  properties: {
    song: {
      type: Object,
      required: true
    },
    index: {
      type: Number,
      value: 0
    }
  },

  methods: {
    handleTap: function () {
      this.triggerEvent('tap', { song: this.properties.song, index: this.properties.index });
    }
  }
});

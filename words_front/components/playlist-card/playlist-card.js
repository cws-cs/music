Component({
  properties: {
    playlist: {
      type: Object,
      required: true
    }
  },

  methods: {
    handleTap: function () {
      this.triggerEvent('tap', { playlist: this.properties.playlist });
    }
  }
});

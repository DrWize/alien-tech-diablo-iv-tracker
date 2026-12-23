  // iCUE provides one media-selector value per card and stores it with the widget.
  const backgroundProperties = {
    helltide: () => typeof helltideImage === "undefined" ? undefined : helltideImage,
    expansionHelltide: () => typeof expansionHelltideImage === "undefined" ? undefined : expansionHelltideImage,
    worldBoss: () => typeof worldBossImage === "undefined" ? undefined : worldBossImage,
    legion: () => typeof legionImage === "undefined" ? undefined : legionImage,
  };
  const backgroundViewers = new Map();

  function backgroundParameters(value) {
    if (!value || typeof value.pathToAsset !== "string") return null;
    let path;
    try { path = decodeURIComponent(value.pathToAsset); } catch (_) { return null; }
    if (!/\.(?:png|jpe?g|webp)$/i.test(path)) return null;
    if (!Number.isFinite(value.baseWidth) || value.baseWidth <= 0 || !Number.isFinite(value.baseHeight) || value.baseHeight <= 0) return null;
    return {
      path: value.pathToAsset,
      baseWidth: value.baseWidth,
      baseHeight: value.baseHeight,
      scale: Number.isFinite(value.scale) && value.scale > 0 ? value.scale : 1,
      positionX: Number.isFinite(value.positionX) ? value.positionX : 0,
      positionY: Number.isFinite(value.positionY) ? value.positionY : 0,
      angle: Number.isFinite(value.angle) ? value.angle : 0,
    };
  }

  function applyEventBackgrounds() {
    if (typeof MediaViewer === "undefined") return;
    for (const [key, getValue] of Object.entries(backgroundProperties)) {
      const container = cards[key].root.querySelector(".event-art");
      let state = backgroundViewers.get(key);
      const params = backgroundParameters(getValue());
      if (!params) {
        if (state) {
          state.viewer.destroy();
          backgroundViewers.delete(key);
        }
        continue;
      }
      if (!state) {
        const viewer = new MediaViewer({
          container,
          onMediaError: () => {
            // A broken image leaves the packaged image underneath visible.
            if (viewer.mediaElement?.complete && !viewer.mediaElement.naturalWidth) viewer.clear();
          },
        });
        state = { viewer, signature: "" };
        backgroundViewers.set(key, state);
      }
      const signature = JSON.stringify([params, container.clientWidth, container.clientHeight]);
      if (state.signature === signature) continue;
      state.signature = signature;
      state.viewer.loadMedia(params);
    }
  }

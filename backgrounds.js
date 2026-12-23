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
    for (const [key, getValue] of Object.entries(backgroundProperties)) {
      const card = cards[key].root;
      const art = card.querySelector(".event-art");
      const container = card.querySelector(".event-media");
      const zoom = boundedSetting(key + "Zoom", 100, 50, 300);
      const x = boundedSetting(key + "OffsetX", 0, -100, 100);
      const y = boundedSetting(key + "OffsetY", 0, -100, 100);
      const transform = zoom === 100 && x === 0 && y === 0 ? "" : `translate(${x}%, ${y}%) scale(${zoom / 100})`;
      if (art.style.transform !== transform) art.style.transform = transform;
      if (typeof MediaViewer === "undefined" || card.hidden) continue;
      let state = backgroundViewers.get(key);
      const params = backgroundParameters(getValue());
      if (!params) {
        if (state) {
          state.viewer.destroy();
          backgroundViewers.delete(key);
          art.classList.remove("has-custom-image");
        }
        continue;
      }
      if (!state) {
        const viewer = new MediaViewer({
          container,
          onMediaLoaded: image => {
            if (viewer.mediaElement === image) art.classList.add("has-custom-image");
          },
          onMediaError: () => {
            // A broken image leaves the packaged image underneath visible.
            if (viewer.mediaElement?.complete && !viewer.mediaElement.naturalWidth) {
              viewer.clear();
              art.classList.remove("has-custom-image");
            }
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

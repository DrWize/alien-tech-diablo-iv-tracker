  function boundedSetting(name, fallback, min, max) {
    const raw = property(name, fallback);
    const value = Number(raw);
    return Number.isFinite(value) ? Math.min(max, Math.max(min, value)) : fallback;
  }

  function enabledSetting(name, fallback = true) {
    const value = property(name, fallback);
    return value !== false && value !== "false" && value !== 0 && value !== "0";
  }

  let upcomingAlertsEnabled = true;
  function isUpcomingAlert(key, remaining) {
    return upcomingAlertsEnabled && (key === "worldBoss" || key === "legion") && remaining > 0 && remaining <= 5 * MINUTE;
  }

  function applyCardSettings() {
    const grid = document.getElementById("event-grid");
    const fontSize = boundedSetting("countdownFontSize", 48, 20, 80);
    document.documentElement.style.setProperty("--countdown-font-size", `${fontSize}px`);
    upcomingAlertsEnabled = enabledSetting("upcomingAlerts");
    let visibleCount = 0;
    for (const [key, card] of Object.entries(cards)) {
      const visible = enabledSetting(key + "Visible");
      if (card.root.hidden === visible) card.root.hidden = !visible;
      if (visible) visibleCount++;
      else if (selection?.key === key) updateSelection(null);
    }
    grid.dataset.visibleCount = String(visibleCount);
    grid.style.setProperty("--visible-count", String(Math.max(1, visibleCount)));
  }

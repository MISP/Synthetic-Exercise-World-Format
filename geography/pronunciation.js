// Enhance the guide's MP3 links and the atlas's country details on demand.
(() => {
  let active;
  function enablePronunciation(link) {
    const name = link.textContent;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "pronunciation";
    function label(playing) {
      button.textContent = (playing ? "■ " : "▶︎ ") + name;
      button.title = (playing ? "Stop" : "Play") + " pronunciation of " + name;
      button.setAttribute("aria-label", button.title);
    }
    label(false);
    link.replaceWith(button);
    button.addEventListener("click", async () => {
      const sameButton = active?.button === button;
      active?.stop();
      if (sameButton) return;

      const audio = new Audio(link.href);
      function stop() {
        audio.pause();
        label(false);
        active = null;
      }
      active = {button, stop};
      label(true);
      audio.onended = () => {
        if (active?.stop === stop) stop();
      };
      try {
        await audio.play();
      } catch {
        // Switching names can interrupt a pending play request.
        if (active?.stop !== stop) return;
        stop();
        link.textContent = "Open MP3 for " + name;
        button.replaceWith(link);
        link.focus();
      }
    });
  }

  window.enablePronunciation = enablePronunciation;
  document.querySelectorAll('a[href^="pronunciation/"][href$=".mp3"]').forEach(enablePronunciation);
})();

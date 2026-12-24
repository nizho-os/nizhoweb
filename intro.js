/* The Nizho film: 58 seconds, made from screen recordings of the Nizho image in a virtual machine,
   with camera moves and a few words added. It plays once, muted, on a visitor's first visit, unless
   they asked their system to reduce motion or their browser to save data. It always has Pause and Skip, and any element with
   data-film plays it again. It loads nothing from other sites. The film exists in four shapes, and the
   one closest to the window is played, so it fills a laptop, a tablet and a phone. */
(function () {
  'use strict';
  var KEY = 'nizho-film-seen';
  /* One film for the first visit, one for the Watch buttons. ground is the flat colour at the film's edges. */
  var FIRST = { name: 'nizho-intro', ground: [245, 246, 248] };
  var FULL = FIRST;
  var SHAPES = [['wide', 1920 / 900], ['normal', 1680 / 1050], ['tablet', 1080 / 1440], ['phone', 900 / 1720]];

  function source(film) {
    var now = window.innerWidth / window.innerHeight, best = SHAPES[0], off = Infinity;
    SHAPES.forEach(function (s) {
      var d = Math.abs(Math.log(now / s[1]));
      if (d < off) { off = d; best = s; }
    });
    return 'media/' + film.name + '-' + best[0] + '.mp4';
  }

  function seen() { try { return localStorage.getItem(KEY) === '1'; } catch (e) { return false; } }
  function markSeen() { try { localStorage.setItem(KEY, '1'); } catch (e) {} }
  function reduceMotion() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  function saveData() { return !!(navigator.connection && navigator.connection.saveData); }

  var open = null;

  function play(film, asked) {
    if (open) return;
    var lastFocus = document.activeElement, ground = 'rgb(' + film.ground.join(',') + ')';
    var box = document.createElement('div');
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-label', 'Nizho film');
    box.style.cssText = 'position:fixed;inset:0;z-index:1000;background:' + ground + ';display:flex;align-items:center;justify-content:center';

    var v = document.createElement('video');
    v.src = source(film); v.muted = true; v.playsInline = true; v.autoplay = true; v.preload = 'auto';
    v.setAttribute('aria-describedby', 'nizho-film-text');
    v.style.cssText = 'width:100%;height:100%;object-fit:contain;background:' + ground;

    var text = document.createElement('p');
    text.id = 'nizho-film-text';
    text.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)';
    text.textContent = 'A silent film. Privacy settings usually start off; Nizho turns them on for you. ' +
      'It shows the real setup screen listing six privacy settings as configured, the choice of a light or dark look, ' +
      'the top bar saying 6 of 6 settings are in place, the Privacy Dashboard, and the update screen explaining that ' +
      'going back to an older version leaves your files alone. Developer preview, recorded in a virtual machine, no installer yet.';

    var bar = document.createElement('div');
    bar.style.cssText = 'position:absolute;right:max(16px,env(safe-area-inset-right));bottom:max(min(16px,2.5vh),env(safe-area-inset-bottom));display:flex;gap:12px';
    function button(label) {
      var b = document.createElement('button');
      b.type = 'button'; b.textContent = label;
      b.style.cssText = 'font:500 15px/1 Inter,system-ui,sans-serif;color:#111317;background:#fff;border:1px solid #d6dae0;' +
        'border-radius:999px;padding:clamp(6px,1.7vh,11px) 18px;cursor:pointer';
      return b;
    }
    var keys = !(window.matchMedia && window.matchMedia('(hover: none)').matches);
    var pause = button(keys ? 'Pause (Space)' : 'Pause');
    var skip = button(keys ? 'Skip (Esc)' : 'Skip');
    bar.appendChild(pause); bar.appendChild(skip);
    box.appendChild(v); box.appendChild(text); box.appendChild(bar);
    document.body.appendChild(box);
    var overflow = document.documentElement.style.overflow;
    document.documentElement.style.overflow = 'hidden';
    open = box;

    function setPaused(p) {
      if (p) v.pause(); else { var r = v.play(); if (r && r.catch) r.catch(function () {}); }
      pause.textContent = (p ? 'Play' : 'Pause') + (keys ? ' (Space)' : '');
    }
    /* Browsers can show the film's edge colour a little differently from the page's: take it from the film. */
    function matchColour() {
      try {
        var c = document.createElement('canvas'); c.width = c.height = 1;
        var x = c.getContext('2d'); x.drawImage(v, 2, 2, 1, 1, 0, 0, 1, 1);
        var p = x.getImageData(0, 0, 1, 1).data;
        var near = film.ground.every(function (g, i) { return Math.abs(g - p[i]) < 16; });
        if (p[3] === 255 && near) box.style.background = v.style.background = 'rgb(' + p[0] + ',' + p[1] + ',' + p[2] + ')';
      } catch (e) {}
    }
    /* A turned phone or a resized window gets the shape that fits, from the same moment. */
    function refit() {
      var next = source(film);
      if (!open || v.getAttribute('src') === next) return;
      var at = v.currentTime, stopped = v.paused;
      v.src = next;
      v.addEventListener('loadedmetadata', function () { v.currentTime = at; setPaused(stopped); }, { once: true });
    }
    function close(refused) {
      if (!open) return;
      window.removeEventListener('resize', refit);
      if (refused !== true) markSeen();
      v.pause(); v.removeAttribute('src'); v.load();
      document.removeEventListener('keydown', onKey, true);
      box.remove(); open = null;
      document.documentElement.style.overflow = overflow;
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    }
    function onKey(e) {
      if (e.key === 'Escape') { e.preventDefault(); close(); }
      else if (e.key === ' ' || e.key === 'Spacebar') { e.preventDefault(); setPaused(!v.paused); }
      else if (e.key === 'Tab') {
        e.preventDefault();
        (document.activeElement === pause ? skip : pause).focus();
      }
    }
    pause.addEventListener('click', function () { setPaused(!v.paused); });
    skip.addEventListener('click', close);
    v.addEventListener('loadeddata', matchColour);
    window.addEventListener('resize', refit);
    v.addEventListener('ended', close);
    v.addEventListener('error', close);
    document.addEventListener('keydown', onKey, true);
    pause.focus();
    /* If the browser will not start a film nobody asked for, show the page. The Watch button still plays it. */
    var r = v.play(); if (r && r.catch) r.catch(function (e) {
      if (!e || e.name !== 'NotAllowedError') return;
      if (asked) setPaused(true); else close(true);
    });
  }

  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('[data-film]');
    if (t) { e.preventDefault(); play(FULL, true); }
  });

  function firstVisit() {
    if (!seen() && !reduceMotion() && !saveData()) play(FIRST, false);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', firstVisit);
  else firstVisit();
})();

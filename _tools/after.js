/* IO Games: shown under every finished puzzle, today's or a past one.
   Adds "how you stack up" (percentile and a leaderboard for that puzzle), links to the other daily puzzles,
   and a "Past puzzles" list so earlier puzzles can be played any time.
   Reads the game's own saved progress from this device; asks the play counter for everyone else's results. */
(function () {
  "use strict";
  var API = "{{API}}", CUR = "{{GAME}}";
  var GAMES = {{GAMES}};
  function get(k) { try { var r = localStorage.getItem(k); return r ? JSON.parse(r) : null; } catch (e) { return null; } }
  function fmt(s) { var m = Math.floor(s / 60), x = s % 60; return m + ":" + (x < 10 ? "0" : "") + x; }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  var me = GAMES.filter(function (g) { return g.id === CUR; })[0];
  var result = document.getElementById("result");
  if (!me || !result) return;
  var TIME_ONLY = CUR === "assist";

  function scoreOf(id, S) {
    if (id === "wordtangle" || id === "pemdash" || id === "pokerrows") return (S.checks || 0) + (S.hintCount || 0);
    if (id === "meld") return (S.breaks || 0) + (S.hints || 0);
    if (id === "crazypath") return (S.backs || 0) + (S.hints || 0);
    if (id === "assist") return 0; /* ranked on time alone; hints are already added to the time */
    return (S.checks || 0) + (S.hints || 0);
  }
  function finished(S) { return !!S && (S.status === "solved" || S.status === "failed"); }
  function today(g) {
    var cur = get(g.key + ":current") || get(g.key + ":last") || 1;
    return { id: cur, S: get(g.key + ":p:" + cur) };
  }
  /* the puzzle on screen: today's, or a past one opened from the archive */
  function shown() {
    var m = (document.getElementById("pnum") || {}).textContent;
    var id = parseInt(String(m || "").replace(/\D/g, ""), 10) || today(me).id;
    return { id: id, S: get(me.key + ":p:" + id) };
  }
  function current() { return get(me.key + ":current") || 1; }
  function isPast(id) { return id < current(); }
  function scoreText(sc, secs) {
    if (sc < 0) return "Unfinished";
    /* results recorded before times were kept have no time: show strokes alone */
    var st = sc + (sc === 1 ? " stroke" : " strokes");
    return TIME_ONLY ? fmt(secs) : secs > 0 ? st + " &middot; " + fmt(secs) : st;
  }

  var css =
    '.iog-after{display:grid;gap:12px}' +
    '.iog-after .iog-rank{padding:12px 14px;background:var(--bg);border:2px solid var(--edge);display:grid;gap:8px}' +
    '.iog-after .iog-rank b{color:var(--gold)}' +
    '.iog-after .iog-rank .iog-bar{height:10px;background:var(--panel);border:2px solid var(--edge);position:relative}' +
    '.iog-after .iog-rank .iog-bar i{position:absolute;inset:0 auto 0 0;background:var(--teal)}' +
    '.iog-after .iog-rank .iog-note{font:.75rem/1.4 var(--mono);color:var(--muted)}' +
    '.iog-after .iog-lb{list-style:none;margin:2px 0 0;padding:0;display:grid;gap:2px;font:.8125rem/1.3 var(--mono)}' +
    '.iog-after .iog-lb li{display:grid;grid-template-columns:3.2em 1fr auto;gap:8px;padding:6px 8px;background:var(--panel)}' +
    '.iog-after .iog-lb li.iog-you{outline:2px solid var(--gold);color:var(--gold);font-weight:700}' +
    '.iog-after .iog-lb li.iog-gap{background:none;padding:0 8px;color:var(--muted)}' +
    '.iog-after .iog-lb .iog-n{color:var(--muted)}.iog-after .iog-lb li.iog-you .iog-n{color:var(--gold)}' +
    '.iog-after .iog-more-h{font:700 .75rem/1.3 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--teal);margin:0}' +
    '.iog-after .iog-more,.iog-pastlist{list-style:none;margin:0;padding:0;display:grid;gap:8px}' +
    '.iog-after .iog-more a,.iog-pastlist a{display:flex;justify-content:space-between;align-items:center;gap:10px;min-height:48px;padding:8px 14px;background:var(--bg);border:2px solid var(--edge);color:var(--ink);text-decoration:none;font:700 .9375rem/1.2 var(--mono)}' +
    '.iog-after .iog-more a:hover,.iog-pastlist a:hover{border-color:var(--teal)}' +
    '.iog-after .iog-more .iog-st,.iog-pastlist .iog-st{font:.75rem/1.2 var(--mono);color:var(--muted);text-transform:uppercase;letter-spacing:.08em;white-space:nowrap}' +
    '.iog-after .iog-more .iog-st.iog-done,.iog-pastlist .iog-st.iog-done{color:var(--teal);text-transform:none;letter-spacing:0}' +
    '.iog-pastlist a.iog-here{border-color:var(--gold)}' +
    '.iog-after .iog-home{font:700 .8125rem/1.3 var(--mono);color:var(--gold);text-underline-offset:3px}' +
    '.iog-after .iog-next{display:flex;justify-content:center;align-items:center;min-height:48px;padding:8px 14px;background:var(--btn);color:var(--btn-ink);border:3px solid var(--shadow);font:700 .9375rem/1.2 var(--mono);text-decoration:none}' +
    '.iog-name{display:grid;gap:8px;margin-top:6px;padding-top:12px;border-top:2px dashed var(--edge);font:.875rem/1.4 var(--body)}' +
    '.iog-name b{color:var(--ink)}' +
    '.iog-nform{display:flex;gap:8px}.iog-nform[hidden]{display:none}' +
    '.iog-ninput{flex:1;min-width:0;min-height:44px;padding:8px 12px;font:16px var(--body);color:var(--ink);background:var(--panel);border:2px solid var(--edge);border-radius:8px}' +
    '.iog-nform button,.iog-nchange{min-height:44px;padding:8px 16px;font:700 .875rem var(--body);color:var(--btn-ink);background:var(--btn);border:2px solid var(--shadow);border-radius:8px;cursor:pointer}' +
    '.iog-nchange{min-height:36px;padding:4px 12px;justify-self:start;background:var(--cell);color:var(--ink);border-color:var(--edge)}' +
    '.iog-nnote{font:.75rem/1.4 var(--body);color:var(--muted)}' +
    '.iog-who{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
    '.iog-fb{display:grid;grid-template-columns:minmax(0,1fr);gap:10px;padding:14px;border:2px dashed var(--edge);border-radius:10px;font:.875rem/1.45 var(--body)}.iog-fb[hidden]{display:none}' +
    '.iog-fb b{font:800 1rem/1.3 var(--body);color:var(--ink)}' +
    '.iog-fbq{display:grid;gap:6px}.iog-fbq>span{font:700 .75rem/1.2 var(--body);color:var(--muted)}.iog-fbq>div{display:flex;flex-wrap:wrap;gap:6px}' +
    '.iog-fbq button{min-height:40px;padding:6px 12px;border-radius:999px;border:2px solid var(--edge);background:var(--panel);color:var(--ink);font:700 .8125rem var(--body);cursor:pointer}' +
    '.iog-fbq button[aria-pressed="true"]{background:var(--btn);color:var(--btn-ink);border-color:var(--shadow)}' +
    '.iog-fb textarea{min-width:0;padding:8px 12px;font:16px/1.4 var(--body);color:var(--ink);background:var(--panel);border:2px solid var(--edge);border-radius:8px;resize:vertical}' +
    '.iog-fbnote{font-size:.75rem;color:var(--muted)}' +
    '.iog-fbsend{justify-self:start;min-height:44px;padding:8px 16px;font:700 .875rem var(--body);color:var(--btn-ink);background:var(--btn);border:2px solid var(--shadow);border-radius:8px;cursor:pointer}.iog-fbsend:disabled{opacity:.5;cursor:default}' +
    'details.iog-pastbox{margin-top:4px}details.iog-pastbox .iog-pastlist{margin:10px 0 0!important;padding:0!important}details.iog-pastbox p{margin:10px 0 0;font:.8125rem/1.45 var(--mono);color:var(--muted)}';
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  var box = document.createElement("div");
  box.className = "iog-after";
  box.innerHTML =
    '<div class="iog-rank" aria-live="polite"><span class="iog-txt">Checking how everyone else did&hellip;</span></div>' +
    '<form class="iog-fb" hidden></form>' +
    '<a class="iog-next" id="pastNext" hidden></a>' +
    '<p class="iog-more-h">More daily puzzles</p><ul class="iog-more"></ul>' +
    '<a class="iog-home" href="/#daily">&lsaquo; All puzzles at iogames.us</a>';
  var share = document.getElementById("sharePre");
  result.insertBefore(box, share);

  /* "Past puzzles": every earlier puzzle of this game, newest first, playable any time */
  var past = document.createElement("details");
  past.className = "how iog-pastbox"; past.id = "past";
  past.innerHTML = '<summary>Past puzzles</summary><p>Play any earlier puzzle and see its leaderboard. Past puzzles don&#39;t change your streak.</p><ul class="iog-pastlist"></ul>';
  past.hidden = true;
  var foot = document.querySelector("footer");
  if (foot) foot.parentNode.insertBefore(past, foot); else document.querySelector("main").appendChild(past);
  if (/[?&]p=\d/.test(location.search) || location.hash === "#past") past.open = true;

  var pastSig = "";
  function fillPast() {
    var cur = current(), here = shown().id, ul = past.querySelector(".iog-pastlist");
    var sig = cur + ":" + here + ":" + result.hidden;
    if (sig === pastSig) return;
    pastSig = sig;
    past.hidden = cur <= 1;
    past.querySelector("summary").textContent = "Past puzzles (" + Math.max(0, cur - 1) + ")";
    ul.innerHTML = "";
    var nextUp = 0;
    for (var id = cur - 1; id >= 1; id--) {
      var S = get(me.key + ":p:" + id), done = finished(S);
      if (!done && !nextUp && id !== here) nextUp = id;
      var label = done ? (S.status === "solved" ? scoreText(scoreOf(CUR, S), Math.round((S.elapsed || 0) / 1000)) : "Finished")
        : S && S.started ? "Started" : "Play";
      var li = document.createElement("li");
      li.innerHTML = '<a href="?p=' + id + '"' + (id === here ? ' class="iog-here" aria-current="page"' : "") + '><span>#' + id + '</span><span class="iog-st' + (done ? " iog-done" : "") + '">' + label + "</span></a>";
      ul.appendChild(li);
    }
    var b = box.querySelector("#pastNext");
    if (cur > 1) {
      b.hidden = false;
      if (nextUp) { b.href = "?p=" + nextUp; b.innerHTML = "Play past puzzle #" + nextUp + " &rsaquo;"; }
      else { b.href = "#past"; b.innerHTML = "You've played every past puzzle"; b.onclick = function (e) { e.preventDefault(); past.open = true; past.scrollIntoView({ behavior: "smooth" }); }; }
    } else b.hidden = true;
  }

  function fillMore() {
    var ul = box.querySelector(".iog-more");
    ul.innerHTML = "";
    GAMES.forEach(function (g) {
      if (g.id === CUR) return;
      var t = today(g), done = finished(t.S);
      var li = document.createElement("li");
      li.innerHTML = '<a href="/' + g.id + '/"><span></span><span class="iog-st' + (done ? " iog-done" : "") + '">' + (done ? "Done today" : "Play") + "</span></a>";
      li.querySelector("span").textContent = g.name;
      ul.appendChild(li);
    });
  }

  /* lower score is better, then faster time; an unfinished puzzle ranks below every solve */
  function worse(a, b) {
    if (a[0] < 0 && b[0] >= 0) return true;
    if (a[0] >= 0 && b[0] < 0) return false;
    if (a[0] !== b[0]) return a[0] > b[0];
    /* a result with no time (recorded before times were kept) ranks behind timed ones with the same score */
    if (!a[1] !== !b[1]) return !a[1];
    return a[1] > b[1];
  }

  /* the games read keys from the whole page (letters, digits, Backspace) for keyboard play;
     keep typing inside our own text boxes away from them */
  window.addEventListener("keydown", function (e) {
    var t = e.target;
    if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA") && t.closest && t.closest(".iog-name, .iog-fb")) e.stopPropagation();
  }, true);

  /* nickname: optional, kept on this device and shown on leaderboards; the counter checks it again */
  var NAMEKEY = "iogames-name";
  function myName() { try { return localStorage.getItem(NAMEKEY) || ""; } catch (e) { return ""; } }
  function cleanName(n) {
    n = String(n || "").replace(/\s+/g, " ").trim();
    return /^[A-Za-z0-9 ._'-]{2,16}$/.test(n) ? n : "";
  }
  function nameBox() {
    if (!canName) return "";
    var n = myName();
    return '<div class="iog-name">' + (n
      ? '<span>Playing as <b>' + esc(n) + '</b>.</span> <button type="button" class="iog-nchange">Change</button>'
      : '<b>Put your name on the leaderboard</b>') +
      '<form class="iog-nform"' + (n ? " hidden" : "") + '><input class="iog-ninput" maxlength="16" autocomplete="nickname" placeholder="Nickname" aria-label="Nickname" value="' + esc(n) + '">' +
      '<button type="submit">Save</button></form>' +
      '<span class="iog-nnote">Shown to other players on leaderboards. Leave it blank to stay anonymous.</span></div>';
  }
  function wireName(t, mine) {
    var box = box0().querySelector(".iog-name"); if (!box) return;
    var form = box.querySelector(".iog-nform"), input = box.querySelector(".iog-ninput"), ch = box.querySelector(".iog-nchange");
    if (ch) ch.addEventListener("click", function () { form.hidden = false; ch.hidden = true; input.focus(); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var raw = input.value, n = cleanName(raw);
      if (raw.trim() && !n) { box.querySelector(".iog-nnote").textContent = "Use 2 to 16 letters, numbers, spaces or . _ ' -"; return; }
      try { if (n) localStorage.setItem(NAMEKEY, n); else localStorage.removeItem(NAMEKEY); } catch (err) {}
      /* put the name on the result this device already sent for this puzzle */
      if (n && API) {
        try { fetch(API, { method: "POST", mode: "no-cors", headers: { "Content-Type": "text/plain" }, body: JSON.stringify({ kind: "name", game: CUR, puzzle: t.id, score: mine[0] < 0 ? -1 : mine[0], secs: mine[1], name: n }) }).catch(function () {}); } catch (err) {}
      }
      asked = null; fillRank();
    });
  }
  function box0() { return box; }

  /* "How was this puzzle?": two taps and an optional comment, sent with no name; once per puzzle on this device */
  function feedbackBox(id) {
    var f = box.querySelector(".iog-fb"), key = me.key + ":fb:" + id;
    if (!f || f.dataset.id === String(id)) return;
    f.dataset.id = String(id);
    var sent = null; try { sent = localStorage.getItem(key); } catch (e) {}
    if (sent) { f.innerHTML = "<span>Thanks for the feedback on this puzzle.</span>"; f.hidden = false; return; }
    var pick = { fun: "", diff: "" };
    function group(name, label, opts) {
      return '<div class="iog-fbq" role="group" aria-label="' + label + '"><span>' + label + '</span><div>' +
        opts.map(function (o) { return '<button type="button" data-q="' + name + '" data-v="' + o[0] + '" aria-pressed="false">' + o[1] + "</button>"; }).join("") + "</div></div>";
    }
    f.innerHTML = "<b>How was this puzzle?</b>" +
      group("fun", "Fun", [["loved", "Loved it"], ["ok", "It was OK"], ["notforme", "Not for me"]]) +
      group("diff", "Difficulty", [["easy", "Too easy"], ["right", "Just right"], ["hard", "Too hard"]]) +
      '<textarea maxlength="500" rows="2" placeholder="Anything else? (optional)" aria-label="Comment, optional"></textarea>' +
      '<span class="iog-fbnote">Sent without your name. Please leave out personal details.</span>' +
      '<button type="submit" class="iog-fbsend" disabled>Send feedback</button>';
    f.hidden = false;
    f.querySelectorAll("button[data-q]").forEach(function (b) {
      b.addEventListener("click", function () {
        pick[b.dataset.q] = pick[b.dataset.q] === b.dataset.v ? "" : b.dataset.v;
        f.querySelectorAll('button[data-q="' + b.dataset.q + '"]').forEach(function (x) { x.setAttribute("aria-pressed", String(pick[x.dataset.q] === x.dataset.v)); });
        ready();
      });
    });
    var ta = f.querySelector("textarea"), send = f.querySelector(".iog-fbsend");
    function ready() { send.disabled = !(pick.fun || pick.diff || ta.value.trim()); }
    ta.addEventListener("input", ready);
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      if (send.disabled) return;
      try { fetch(API, { method: "POST", mode: "no-cors", headers: { "Content-Type": "text/plain" }, body: JSON.stringify({ kind: "feedback", game: CUR, puzzle: id, fun: pick.fun, diff: pick.diff, note: ta.value.trim().slice(0, 500) }) }).catch(function () {}); } catch (err) {}
      try { localStorage.setItem(key, "1"); } catch (err) {}
      f.innerHTML = "<span>Thanks for the feedback. It helps decide what to make next.</span>";
    });
  }

  var asked = null, canName = false;
  function fillRank() {
    var t = shown(), S = t.S;
    if (!finished(S)) return;
    if (asked === t.id) return;
    asked = t.id;
    var txt = box.querySelector(".iog-rank");
    var mine = [S.status === "solved" ? scoreOf(CUR, S) : -1, Math.round((S.elapsed || 0) / 1000)];
    if (!API) { txt.hidden = true; return; }
    var pastP = isPast(t.id), who = pastP ? "players on this puzzle" : "today's players";
    txt.hidden = false;
    txt.innerHTML = '<span class="iog-txt">Checking how everyone else did&hellip;</span>';
    /* wait a moment so this device's own result has reached the counter */
    setTimeout(function () {
      fetch(API + "?game=" + encodeURIComponent(CUR) + "&puzzle=" + t.id).then(function (r) { return r.json(); }).then(function (d) {
        var dist = d && d.results && d.results.dist;
        /* nicknames need the counter version that stores them; until then the box stays hidden */
        canName = !!(d && d.results && d.results.names);
        if (d && d.features && d.features.feedback) feedbackBox(t.id);
        if (!dist) { txt.hidden = true; return; }
        var others = dist.slice(), own = -1;
        for (var i = 0; i < others.length; i++) if (others[i][0] === mine[0] && Math.abs(others[i][1] - mine[1]) <= 1 && (!others[i][2] || others[i][2] === myName())) { own = i; break; }
        if (own >= 0) others.splice(own, 1);
        var n = others.length;
        if (!n) {
          txt.innerHTML = "<span>You're the first to finish " + (pastP ? "this puzzle" : "today's puzzle") + ". Check back later to see how you stack up.</span>" + nameBox();
          wireName(t, mine);
          return;
        }
        var beat = others.filter(function (o) { return worse(o, mine); }).length;
        var ahead = others.filter(function (o) { return worse(mine, o); }).length;
        var pct = Math.round(100 * beat / n);
        var line = mine[0] < 0
          ? "Tough one. " + (n === 1 ? "1 other player has" : n + " other players have") + " finished this puzzle."
          : "You did better than <b>" + pct + "%</b> of " + who + ".";
        /* leaderboard: everyone's result for this puzzle, best first, with yours highlighted */
        var all = others.map(function (o) { return { r: o, you: false }; });
        all.push({ r: mine, you: true });
        all.sort(function (a, b) {
          if (worse(a.r, b.r)) return 1;
          if (worse(b.r, a.r)) return -1;
          return a.you ? -1 : b.you ? 1 : 0;
        });
        var TOP = 10, rows = "", myRank = ahead + 1;
        all.forEach(function (e, k) {
          var rank = 1 + all.filter(function (x) { return worse(e.r, x.r); }).length;
          if (k < TOP || e.you) {
            if (k >= TOP && e.you) rows += '<li class="iog-gap" aria-hidden="true"><span>&middot;&middot;&middot;</span></li>';
            rows += '<li' + (e.you ? ' class="iog-you"' : "") + '><span class="iog-n">#' + rank + '</span><span class="iog-who">' + (e.you ? (myName() ? esc(myName()) + " (you)" : "You") : (e.r[2] ? esc(e.r[2]) : "Anonymous")) + '</span><span>' + scoreText(e.r[0], e.r[1]) + "</span></li>";
          }
        });
        txt.innerHTML = '<span class="iog-txt">' + line + '</span>' +
          (mine[0] >= 0 ? '<div class="iog-bar" role="img" aria-label="' + pct + ' percent"><i style="width:' + pct + '%"></i></div>' : "") +
          '<span class="iog-note">Leaderboard for puzzle #' + t.id + ": you're #" + myRank + " of " + (n + 1) + ". " + (TIME_ONLY ? "Fastest time wins." : "Fewer strokes wins, then the faster time.") + "</span>" +
          '<ol class="iog-lb">' + rows + "</ol>" + nameBox();
        wireName(t, mine);
      }).catch(function () { txt.hidden = true; });
    }, 1500);
  }

  function update() { fillPast(); if (!result.hidden) { fillMore(); fillRank(); } }
  new MutationObserver(update).observe(result, { attributes: true, attributeFilter: ["hidden"] });
  var pn = document.getElementById("pnum");
  if (pn) new MutationObserver(update).observe(pn, { childList: true, characterData: true, subtree: true });
  update();
  /* the past list needs today's puzzle number; the game stores it once the counter answers */
  var tries = 0, iv = setInterval(function () { fillPast(); if (++tries > 20) clearInterval(iv); }, 500);
})();

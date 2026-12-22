"""'Get new puzzles by email' box, shared by the home page and the finished screen of every game.

The box appears only when the counter says it accepts sign-ups (features.email), and not again on a device
that has signed up. Addresses go to the counter, which keeps them in the Emails tab of the plays sheet."""

CSS = """.iog-mail { display: grid; grid-template-columns: minmax(0, 1fr); gap: 8px; padding: 14px; border: 2px dashed var(--edge); border-radius: 10px; font: .875rem/1.45 var(--body); }
.iog-mail[hidden] { display: none; }
.iog-mail b { font: 800 1rem/1.3 var(--body); color: var(--ink); }
.iog-mail .row { display: flex; gap: 8px; min-width: 0; }
.iog-mail input[type=email] { flex: 1; min-width: 0; min-height: 44px; padding: 8px 12px; font: 16px var(--body); color: var(--ink); background: var(--panel); border: 2px solid var(--edge); border-radius: 8px; }
.iog-mail button { min-height: 44px; padding: 8px 16px; font: 700 .875rem var(--body); color: var(--btn-ink); background: var(--btn); border: 2px solid var(--shadow); border-radius: 8px; cursor: pointer; white-space: nowrap; }
.iog-mail .hp { position: absolute; left: -9999px; width: 1px; height: 1px; opacity: 0; }
.iog-mail .note { font-size: .75rem; color: var(--muted); }
.iog-mail .note.bad { color: var(--ember); }
"""

JS = """function iogMail(box, source, api) {
  /* shows the sign-up box once the counter accepts sign-ups; remembers a sign-up on this device */
  try { if (localStorage.getItem("iogames-email")) return; } catch (e) {}
  if (!box || box.dataset.ready) return;
  box.dataset.ready = "1";
  box.innerHTML = '<b>Get new puzzles by email</b><span>Hear when a new game launches. No spam, and you can unsubscribe any time.</span>' +
    '<div class="row"><input type="email" required autocomplete="email" placeholder="you@example.com" aria-label="Email address">' +
    '<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><button type="submit">Notify me</button></div>' +
    '<span class="note" aria-live="polite"></span>';
  box.hidden = false;
  box.addEventListener("submit", function (e) {
    e.preventDefault();
    var input = box.querySelector("input[type=email]"), note = box.querySelector(".note");
    var email = input.value.trim();
    if (!/^[^\\s@<>",;]+@[^\\s@<>",;]+\\.[A-Za-z]{2,}$/.test(email)) { note.textContent = "That doesn't look like an email address."; note.className = "note bad"; return; }
    try { fetch(api, { method: "POST", mode: "no-cors", headers: { "Content-Type": "text/plain" }, body: JSON.stringify({ kind: "email", email: email, source: source, website: box.querySelector(".hp").value }) }).catch(function () {}); } catch (err) {}
    try { localStorage.setItem("iogames-email", "1"); } catch (err) {}
    box.innerHTML = "<b>You're on the list.</b><span>We'll email you when a new game launches.</span>";
  });
}
"""

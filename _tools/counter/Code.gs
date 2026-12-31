/**
 * IO Games puzzle counter.
 * Records anonymous completions (date, game, puzzle number, result, score, seconds) and
 * moves each game to its next puzzle overnight, but only if the current puzzle was played.
 * Also answers "how did everyone else do on this puzzle" so players can see their percentile,
 * and how many puzzles each game had finished in the last 7 days, so the home page can feature the most played.
 * No IP addresses or cookies are stored. A player may choose a nickname to show on leaderboards;
 * it is checked here (2 to 16 plain characters, no profanity) and kept with their results. No email addresses are stored.
 * Players can also rate a puzzle (fun, difficulty, optional comment); it goes to the Feedback tab with no name attached,
 * and anything in a comment that looks like an email address or phone number is removed before it is saved.
 * Spellbounce (spellbounce.iogames.us) sends feedback here too, per level, without joining the daily queue (FEEDBACK_ONLY).
 */

// Number of puzzles in each game's queue. Update these when new puzzles are added to the site.
var GAMES = { wordtangle: 39, pemdash: 32, meld: 32, crazypath: 32, pokerrows: 32, nextinline: 35, scales: 32, assist: 32, floginim: 32 };
var TZ = 'America/New_York';

// Games outside the daily queue that only send feedback. The number is the highest level number accepted;
// "Puzzle" in the Feedback tab is the level number (0 for general feedback or a player-made level).
var FEEDBACK_ONLY = { spellbounce: 500 };

// Run once from the editor: creates the sheets, sets each game to puzzle 1 and adds the nightly trigger.
function setup() {
  var ss = SpreadsheetApp.getActive();
  if (!ss.getSheetByName('Plays')) ss.insertSheet('Plays').appendRow(['Date', 'Game', 'Puzzle', 'Result', 'Score', 'Seconds', 'Name']);
  if (!ss.getSheetByName('Log')) ss.insertSheet('Log').appendRow(['Date', 'Game', 'Puzzle', 'Plays', 'Action']);
  var props = PropertiesService.getScriptProperties();
  Object.keys(GAMES).forEach(function (g) {
    if (!props.getProperty(g + ':current')) props.setProperty(g + ':current', '1');
  });
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'advance') ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('advance').timeBased().everyDays(1).atHour(0).nearMinute(5).inTimezone(TZ).create();
}

// Words that blank out a nickname (checked inside the name with spaces and punctuation removed). Add to it as needed.
var BLOCKED = ['fuck', 'shit', 'cunt', 'bitch', 'dick', 'cock', 'pussy', 'whore', 'slut', 'nazi', 'hitler', 'rape', 'porn',
  'nigg', 'fag', 'retard', 'penis', 'vagina', 'tits', 'twat', 'wank', 'kkk'];
function cleanName(n) {
  n = String(n || '').replace(/\s+/g, ' ').trim();
  if (!/^[A-Za-z0-9 ._'-]{2,16}$/.test(n)) return '';
  var flat = n.toLowerCase().replace(/[^a-z0-9]/g, '').replace(/0/g, 'o').replace(/1/g, 'i').replace(/3/g, 'e').replace(/4/g, 'a').replace(/5/g, 's');
  var squeezed = flat.replace(/(.)\1+/g, '$1'); // "fuuuck" -> "fuck"
  for (var i = 0; i < BLOCKED.length; i++) if (flat.indexOf(BLOCKED[i]) >= 0 || squeezed.indexOf(BLOCKED[i]) >= 0) return '';
  return n;
}

function validGame(g) { return Object.prototype.hasOwnProperty.call(GAMES, g); }
function validPuzzle(g, n) { return n >= 1 && n <= GAMES[g] && n % 1 === 0; }

// The games read today's puzzle numbers from here.
// With ?game=<name>&puzzle=<n> it also returns every finished result for that puzzle as [score, seconds, nickname],
// with score -1 for a puzzle the player ran out of checks on.
function doGet(e) {
  var props = PropertiesService.getScriptProperties();
  var out = {};
  var recent = recentPlays();
  Object.keys(GAMES).forEach(function (g) {
    out[g] = { current: Number(props.getProperty(g + ':current') || 1), total: GAMES[g], plays7: recent[g] || 0 };
  });
  out.features = { names: true, feedback: true };
  var p = (e && e.parameter) || {};
  var game = String(p.game || ''), puzzle = Number(p.puzzle);
  if (validGame(game) && validPuzzle(game, puzzle)) {
    var key = 'dist:' + game + ':' + puzzle;
    var cache = CacheService.getScriptCache();
    var hit = cache.get(key);
    var dist;
    if (hit) {
      dist = JSON.parse(hit);
    } else {
      dist = SpreadsheetApp.getActive().getSheetByName('Plays').getDataRange().getValues().slice(1)
        .filter(function (r) { return r[1] === game && Number(r[2]) === puzzle; })
        .map(function (r) { return [r[3] === 'solved' ? Number(r[4]) : -1, Number(r[5]) || 0, String(r[6] || '')]; });
      cache.put(key, JSON.stringify(dist), 30);
    }
    out.results = { game: game, puzzle: puzzle, dist: dist, names: true };
  }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}

// Finished puzzles per game over the last 7 days, so the home page can put the most played games first.
// Kept for 5 minutes so the sheet is not read on every page load.
function recentPlays() {
  var cache = CacheService.getScriptCache();
  var hit = cache.get('recent');
  if (hit) return JSON.parse(hit);
  var since = Utilities.formatDate(new Date(Date.now() - 7 * 86400000), TZ, 'yyyy-MM-dd');
  var counts = {};
  SpreadsheetApp.getActive().getSheetByName('Plays').getDataRange().getValues().slice(1).forEach(function (r) {
    var day = r[0] instanceof Date ? Utilities.formatDate(r[0], TZ, 'yyyy-MM-dd') : String(r[0]);
    if (day >= since) counts[r[1]] = (counts[r[1]] || 0) + 1;
  });
  cache.put('recent', JSON.stringify(counts), 300);
  return counts;
}

// The games send one message per finished puzzle per device.
function doPost(e) {
  var body;
  try { body = JSON.parse(e.postData.contents); } catch (err) { return done(); }
  var game = String(body.game || '');
  var puzzle = Number(body.puzzle);
  if (body.kind === 'feedback' && Object.prototype.hasOwnProperty.call(FEEDBACK_ONLY, game)) {
    if (!(puzzle >= 0 && puzzle <= FEEDBACK_ONLY[game] && puzzle % 1 === 0)) puzzle = 0;
    return feedback(game, puzzle, body);
  }
  if (!validGame(game) || !validPuzzle(game, puzzle)) return done();
  if (body.kind === 'feedback') return feedback(game, puzzle, body);
  var result = body.result === 'solved' ? 'solved' : 'failed';
  var score = typeof body.score === 'number' && body.score >= 0 && body.score < 100 ? body.score : '';
  var secs = typeof body.secs === 'number' && body.secs >= 0 && body.secs < 86400 ? Math.round(body.secs) : '';
  var day = Utilities.formatDate(new Date(), TZ, 'yyyy-MM-dd');
  var name = cleanName(body.name);
  var sheet = SpreadsheetApp.getActive().getSheetByName('Plays');
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    if (sheet.getRange(1, 7).getValue() !== 'Name') sheet.getRange(1, 7).setValue('Name');
    if (body.kind === 'name') {
      // a player chose a nickname after finishing: put it on their most recent matching result that has none
      if (name) {
        var last = sheet.getLastRow(), from = Math.max(2, last - 300);
        var rows = sheet.getRange(from, 1, last - from + 1, 7).getValues();
        for (var i = rows.length - 1; i >= 0; i--) {
          var r = rows[i];
          var sc = r[3] === 'solved' ? Number(r[4]) : -1;
          if (r[1] === game && Number(r[2]) === puzzle && !r[6] && sc === Number(body.score) && Math.abs((Number(r[5]) || 0) - Number(body.secs)) <= 1) {
            sheet.getRange(from + i, 7).setValue(name);
            break;
          }
        }
      }
    } else {
      sheet.appendRow([day, game, puzzle, result, score, secs, name]);
    }
  } finally {
    lock.releaseLock();
  }
  CacheService.getScriptCache().remove('dist:' + game + ':' + puzzle);
  return done();
}

// "How was today's puzzle?": one row per rating in the Feedback tab (made on first use). No name or contact details:
// email addresses and phone numbers are cut out of comments, and at most 500 ratings a day are kept.
var FUN = ['loved', 'ok', 'notforme'], DIFF = ['easy', 'right', 'hard'];
function feedback(game, puzzle, body) {
  var fun = FUN.indexOf(body.fun) >= 0 ? body.fun : '';
  var diff = DIFF.indexOf(body.diff) >= 0 ? body.diff : '';
  var note = String(body.note || '').replace(/[\u0000-\u001f]+/g, ' ').slice(0, 500)
    .replace(/[^\s@]+@[^\s@]+\.[^\s@]+/g, '[email removed]')
    .replace(/\+?\d[\d\s().-]{6,}\d/g, '[number removed]')
    .replace(/^[=+\-@]/, "'")  // never let a comment become a spreadsheet formula
    .trim();
  if (!fun && !diff && !note) return done();
  var ss = SpreadsheetApp.getActive();
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sheet = ss.getSheetByName('Feedback');
    if (!sheet) { sheet = ss.insertSheet('Feedback'); sheet.appendRow(['Date', 'Game', 'Puzzle', 'Fun', 'Difficulty', 'Comment']); }
    var day = Utilities.formatDate(new Date(), TZ, 'yyyy-MM-dd');
    var props = PropertiesService.getScriptProperties(), key = 'feedback:' + day;
    var n = Number(props.getProperty(key) || 0);
    if (n < 500) { sheet.appendRow([day, game, puzzle, fun, diff, note]); props.setProperty(key, String(n + 1)); }
  } finally {
    lock.releaseLock();
  }
  return done();
}

function done() {
  return ContentService.createTextOutput('ok');
}

// Runs every night just after midnight Eastern.
function advance() {
  var ss = SpreadsheetApp.getActive();
  var rows = ss.getSheetByName('Plays').getDataRange().getValues().slice(1);
  var log = ss.getSheetByName('Log');
  var props = PropertiesService.getScriptProperties();
  var day = Utilities.formatDate(new Date(), TZ, 'yyyy-MM-dd');
  Object.keys(GAMES).forEach(function (g) {
    var cur = Number(props.getProperty(g + ':current') || 1);
    var plays = rows.filter(function (r) { return r[1] === g && Number(r[2]) === cur; }).length;
    var action = 'kept';
    if (plays > 0 && cur < GAMES[g]) { props.setProperty(g + ':current', String(cur + 1)); action = 'advanced'; }
    else if (plays > 0) { action = 'queue empty, kept'; }
    log.appendRow([day, g, cur, plays, action]);
  });
}

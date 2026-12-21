/**
 * piste-ai.com の Microsoft Clarity 定量データ（Data Export API）を毎朝 1 回取得し、
 * このスプレッドシートに書き足す。ローカルの tools/clarity_export.py と同じ指標・同じ列。
 *
 * 初回だけ行うこと:
 *   1. 「プロジェクトの設定」→「スクリプト プロパティ」に CLARITY_TOKEN を追加（Clarity の Data Export トークン）
 *   2. 関数 setup を 1 回実行（権限の承認と、毎朝 6 時台のトリガー作成）
 *
 * API の上限は 1 プロジェクト 10 回/日。1 回の実行で 5 回使う。当日分が記録済みなら何も呼ばない。
 */
var API = 'https://www.clarity.ms/export-data/api/v1/project-live-insights';
var DIMENSIONS = [['total', null], ['url', 'URL'], ['device', 'Device'], ['channel', 'Channel'], ['source', 'Source']];
var DAILY_FIELDS = ['date', 'sessions', 'bot_sessions', 'users', 'pages_per_session', 'scroll_depth',
  'total_time', 'active_time', 'dead_click_pct', 'rage_click_pct', 'quickback_pct',
  'excessive_scroll_pct', 'script_error_pct', 'error_click_pct'];
var PCT_METRICS = {
  DeadClickCount: 'dead_click_pct', RageClickCount: 'rage_click_pct', QuickbackClick: 'quickback_pct',
  ExcessiveScroll: 'excessive_scroll_pct', ScriptErrorCount: 'script_error_pct', ErrorClickCount: 'error_click_pct'
};
var DETAIL_FIELDS = ['date', 'dimension', 'metric', 'name', 'values_json'];
var LOG_FIELDS = ['datetime', 'result', 'detail'];

/** 毎朝のトリガーから呼ばれる。 */
function runDaily() {
  collect_(1, false);
}

/** 手動用: 当日分が記録済みでも取り直す（同じ日に 2 回以上は実行しない）。 */
function runDailyForce() {
  collect_(1, true);
}

/** 手動用: 直近 3 日分の集計を detail シートにだけ記録する（穴埋め用。全体と URL 別の 2 回だけ使う）。 */
function runLast3Days() {
  var token = token_();
  var date = today_();
  var rows = [];
  [['total', null], ['url', 'URL']].forEach(function (d) {
    var res = fetch_(token, 3, d[1]);
    if (res.status !== 200) throw new Error('3日分の取得に失敗: ' + (d[1] || '全体') + ' HTTP ' + res.status);
    rows = rows.concat(detailRows_(date, '3days_' + d[0], res.payload));
  });
  appendRows_(sheet_('detail', DETAIL_FIELDS), rows);
  log_('OK', '3日分 ' + rows.length + ' 行');
}

/** 初回に 1 回実行: シートの用意と、毎朝 6 時台のトリガー作成。 */
function setup() {
  sheet_('daily', DAILY_FIELDS);
  sheet_('detail', DETAIL_FIELDS);
  sheet_('log', LOG_FIELDS);
  token_();
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'runDaily') ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('runDaily').timeBased().everyDays(1).atHour(6).inTimezone('Asia/Tokyo').create();
  log_('SETUP', 'トリガーを作成（毎日 6 時台）');
}

function collect_(numOfDays, force) {
  var date = today_();
  var daily = sheet_('daily', DAILY_FIELDS);
  try {
    if (!force && hasDate_(daily, date)) {
      log_('SKIP', '本日分は記録済み');
      return;
    }
    var token = token_();
    var results = {}, statuses = [];
    for (var i = 0; i < DIMENSIONS.length; i++) {
      var key = DIMENSIONS[i][0], dim = DIMENSIONS[i][1];
      var res = fetch_(token, numOfDays, dim);
      statuses.push((dim || '全体') + ': HTTP ' + res.status);
      if (res.status === 401 || res.status === 403) throw new Error('AUTH_ERROR: トークンが無効か期限切れです（HTTP ' + res.status + '）');
      if (res.status === 429) throw new Error('RATE_LIMIT: 本日の API 上限（10回/日）に達しています');
      if (res.status === 200) results[key] = res.payload;
    }
    if (!results.total) throw new Error('FETCH_ERROR: 全体集計が取得できませんでした: ' + statuses.join(' / '));

    var row = summaryRow_(date, results.total);
    removeDate_(daily, date);
    daily.appendRow(DAILY_FIELDS.map(function (k) { return row[k]; }));

    var detail = sheet_('detail', DETAIL_FIELDS);
    var rows = [];
    DIMENSIONS.slice(1).forEach(function (d) {
      if (results[d[0]]) rows = rows.concat(detailRows_(date, d[0], results[d[0]]));
    });
    appendRows_(detail, rows);
    log_('OK', 'sessions=' + row.sessions + ' users=' + row.users + ' / ' + statuses.join(' / '));
  } catch (e) {
    log_('ERROR', String(e && e.message || e));
    throw e;
  }
}

function fetch_(token, numOfDays, dimension) {
  var url = API + '?numOfDays=' + numOfDays + (dimension ? '&dimension1=' + dimension : '');
  var res = UrlFetchApp.fetch(url, {
    method: 'get',
    headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' },
    muteHttpExceptions: true
  });
  var status = res.getResponseCode(), payload = null;
  if (status === 200) payload = JSON.parse(res.getContentText());
  return { status: status, payload: payload };
}

function metricsByName_(payload) {
  var out = {};
  (Array.isArray(payload) ? payload : []).forEach(function (m) { out[m.metricName] = m.information || []; });
  return out;
}

function first_(m, name) {
  return (m[name] && m[name][0]) || {};
}

function val_(v) {
  return v === undefined || v === null ? '' : v;
}

function summaryRow_(date, total) {
  var m = metricsByName_(total);
  var t = first_(m, 'Traffic'), e = first_(m, 'EngagementTime');
  var row = {
    date: date,
    sessions: val_(t.totalSessionCount),
    bot_sessions: val_(t.totalBotSessionCount),
    users: val_(t.distinctUserCount),
    pages_per_session: val_(t.pagesPerSessionPercentage),
    scroll_depth: val_(first_(m, 'ScrollDepth').averageScrollDepth),
    total_time: val_(e.totalTime),
    active_time: val_(e.activeTime)
  };
  Object.keys(PCT_METRICS).forEach(function (name) {
    row[PCT_METRICS[name]] = val_(first_(m, name).sessionsWithMetricPercentage);
  });
  return row;
}

/** 内訳を 1 項目 1 行に展開する。name は URL・デバイス名などの値、残りは JSON で持つ。 */
function detailRows_(date, key, payload) {
  var nameKeys = ['Url', 'URL', 'Device', 'Channel', 'Source'];
  var rows = [];
  var m = metricsByName_(payload);
  Object.keys(m).forEach(function (metric) {
    m[metric].forEach(function (info) {
      var name = '', rest = {};
      Object.keys(info).forEach(function (k) {
        if (nameKeys.indexOf(k) >= 0) name = info[k]; else rest[k] = info[k];
      });
      rows.push([date, key, metric, val_(name), JSON.stringify(rest)]);
    });
  });
  return rows;
}

function token_() {
  var token = (PropertiesService.getScriptProperties().getProperty('CLARITY_TOKEN') || '').trim();
  if (!token) throw new Error('TOKEN_MISSING: スクリプト プロパティ CLARITY_TOKEN が未設定です');
  return token;
}

function today_() {
  return Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyy-MM-dd');
}

function sheet_(name, headers) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(name) || ss.insertSheet(name);
  if (sh.getLastRow() === 0) {
    sh.appendRow(headers);
    sh.setFrozenRows(1);
  }
  if (name === 'daily' || name === 'detail') sh.getRange('A:A').setNumberFormat('@');
  return sh;
}

function dates_(sh) {
  var last = sh.getLastRow();
  if (last < 2) return [];
  return sh.getRange(2, 1, last - 1, 1).getDisplayValues().map(function (r) { return r[0]; });
}

function hasDate_(sh, date) {
  return dates_(sh).indexOf(date) >= 0;
}

function removeDate_(sh, date) {
  var d = dates_(sh);
  for (var i = d.length - 1; i >= 0; i--) if (d[i] === date) sh.deleteRow(i + 2);
}

function appendRows_(sh, rows) {
  if (rows.length) sh.getRange(sh.getLastRow() + 1, 1, rows.length, rows[0].length).setValues(rows);
}

function log_(result, detail) {
  sheet_('log', LOG_FIELDS).appendRow([Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyy-MM-dd HH:mm:ss'), result, detail]);
}

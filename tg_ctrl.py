import json, pathlib, time, urllib.request
_CFG = {}
_KB = {"keyboard": [[{"text": "\U0001f7e2 V\u00e9tel"}, {"text": "\U0001f534 Elad\u00e1s"}], [{"text": "\u25b6\ufe0f Start"}, {"text": "\u23f8\ufe0f Sz\u00fcnet"}], [{"text": "\U0001f4ca \u00c1llapot"}]], "resize_keyboard": True, "is_persistent": True}
def _load_st():
    try: return json.loads(pathlib.Path(_CFG["sf"]).read_text(encoding="utf-8-sig"))
    except Exception: return {}
def _api(m, p, to=10):
    tok = _CFG.get("tok")
    if not tok: return {}
    try:
        u = f"https://api.telegram.org/bot{tok}/{m}"
        req = urllib.request.Request(u, data=json.dumps(p).encode("utf-8"), headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}, method="POST")
        with urllib.request.urlopen(req, timeout=to) as r: return json.loads(r.read().decode("utf-8"))
    except Exception: return {}
def send_menu(text, reply_markup=None):
    if not _CFG.get("tok") or not _CFG.get("cid"): return
    _api("sendMessage", {"chat_id": _CFG["cid"], "text": text, "reply_markup": reply_markup or _KB}, to=10)
def format_status(rs):
    st = _load_st()
    mode = "\u23f8\ufe0f SZ\u00dcNETEL (Start-ra v\u00e1r)" if rs.get("manual_buy_paused") else "\u25b6\ufe0f AKT\u00cdV"
    px, usdt, sol = st.get("price", 0), st.get("free_usdt", 0), st.get("free_crypto", 0)
    d1, h4 = ("OK" if st.get("trend_1d_ok") else "NO"), ("OK" if st.get("trend_4h_ok") else "NO")
    ls = [f"\U0001f4ca \u00c1llapot | V\u00e9tel: {mode}", f"SOL \u00e1r: ${px} | 1D: {d1}, 4H: {h4}", f"Szabad: ${usdt} USDT | {sol} SOL"]
    if st.get("has_position"):
        ep, pnl, sl = st.get("entry_price"), st.get("profit_usdt", 0), st.get("stop_loss_price")
        tr = rs.get("trailing_stop_px") or st.get("trailing_stop_px")
        tr_t = f"${tr}" if tr else "Inakt\u00edv"
        ls += [f"Poz\u00edci\u00f3: beker\u00fcl\u00e9s ${ep} | PnL: ${pnl}", f"Stop-Loss: ${sl} | Trailing: {tr_t}"]
    else: ls.append("Poz\u00edci\u00f3: nincs nyitva (USDT-ben)")
    return "\n".join(ls)
def init_menu(rs, tok, cid, sf):
    _CFG.update({"tok": tok, "cid": str(cid), "sf": str(sf)})
    if not tok or not cid: return
    ups = _api("getUpdates", {"timeout": 0, "allowed_updates": ["message", "callback_query"]}, to=8).get("result") or []
    if ups: rs["tg_last_update_id"] = max(int(u.get("update_id", 0)) for u in ups)
    send_menu("\U0001f916 Robot elindult!\n" + format_status(rs))
def poll_once(rs, pt=3):
    if not _CFG.get("tok") or not _CFG.get("cid"): time.sleep(pt); return False
    off = int(rs.get("tg_last_update_id") or 0) + 1
    r = _api("getUpdates", {"offset": off, "timeout": pt, "allowed_updates": ["message", "callback_query"]}, to=pt+6)
    wake = False
    for u in (r.get("result") or []):
        uid = int(u.get("update_id", 0))
        if uid > int(rs.get("tg_last_update_id") or 0): rs["tg_last_update_id"] = uid
        cb = u.get("callback_query")
        if cb:
            cm = cb.get("message") or {}
            if str((cm.get("chat") or {}).get("id") or "") != _CFG["cid"]: continue
            _api("answerCallbackQuery", {"callback_query_id": cb.get("id")}, to=6)
            mid, cd = cm.get("message_id"), cb.get("data") or ""
            if cd == "confirm_sell":
                _api("editMessageText", {"chat_id": _CFG["cid"], "message_id": mid, "text": "\u23f3 Manu\u00e1lis elad\u00e1s ind\u00edt\u00e1sa..."}, to=8)
                rs["manual_sell_requested"] = True; rs["manual_buy_paused"] = True; wake = True
            elif cd == "cancel_sell":
                _api("editMessageText", {"chat_id": _CFG["cid"], "message_id": mid, "text": "\u274c Manu\u00e1lis elad\u00e1s megszak\u00edtva."}, to=8)
            elif cd == "confirm_buy":
                _api("editMessageText", {"chat_id": _CFG["cid"], "message_id": mid, "text": "\u23f3 Manu\u00e1lis v\u00e9tel ind\u00edt\u00e1sa..."}, to=8)
                rs["manual_buy_requested"] = True; wake = True
            elif cd == "cancel_buy":
                _api("editMessageText", {"chat_id": _CFG["cid"], "message_id": mid, "text": "\u274c Manu\u00e1lis v\u00e9tel megszak\u00edtva."}, to=8)
            continue
        msg = u.get("message")
        if not msg or str((msg.get("chat") or {}).get("id") or "") != _CFG["cid"]: continue
        txt = (msg.get("text") or "").strip(); tl = txt.lower()
        if tl in ("/eladas", "eladas", "elad\u00e1s") or "\U0001f534" in txt:
            st = _load_st()
            if st.get("has_position"):
                sol, px, pnl = st.get("free_crypto", 0), st.get("price", 0), st.get("profit_usdt", 0)
                ikb = {"inline_keyboard": [[{"text": "\u2705 Igen, eladom", "callback_data": "confirm_sell"}, {"text": "\u274c M\u00e9gse", "callback_data": "cancel_sell"}]]}
                send_menu(f"\u26a0\ufe0f Biztosan eladod a {sol} SOL poz\u00edci\u00f3t piaci \u00e1ron (~${px}, PnL: ${pnl})?\n(Ut\u00e1na a v\u00e9tel sz\u00fcnetel a Start gombig.)", reply_markup=ikb)
            else: send_menu("\u2139\ufe0f Jelenleg nincs nyitott SOL poz\u00edci\u00f3.")
        elif tl in ("/vetel", "vetel", "v\u00e9tel") or "\U0001f7e2" in txt:
            st = _load_st()
            if float(st.get("free_usdt") or 0) < 10:
                send_menu(f"\u26a0\ufe0f Nincs el\u00e9g szabad USDT (min $10, jelenleg: ${st.get('free_usdt', 0)}).")
            else:
                usdt, px = st.get("free_usdt", 0), st.get("price", 0)
                dca_txt = " (R\u00c1V\u00c9TEL a megl\u00e9v\u0151 poz\u00edci\u00f3ra)" if st.get("has_position") else ""
                ikb = {"inline_keyboard": [[{"text": "\u2705 Igen, veszek", "callback_data": "confirm_buy"}, {"text": "\u274c M\u00e9gse", "callback_data": "cancel_buy"}]]}
                send_menu(f"\u26a0\ufe0f Biztosan veszel SOL-t piaci \u00e1ron (~${px}, szabad: ${usdt} USDT){dca_txt}?\n(A robot SL/Trailing v\u00e9delme automatikusan friss\u00fcl.)", reply_markup=ikb)
        elif tl in ("/start", "start") or "\u25b6" in txt:
            rs["manual_buy_paused"] = False; rs["manual_sell_requested"] = False
            send_menu("\u25b6\ufe0f Automatikus v\u00e9tel AKT\u00cdV! A robot figyeli a besz\u00e1ll\u00e1si felt\u00e9teleket."); wake = True
        elif tl in ("/szunet", "szunet", "sz\u00fcnet") or "\u23f8" in txt:
            rs["manual_buy_paused"] = True
            send_menu("\u23f8\ufe0f \u00daj v\u00e9telek SZ\u00dcNETELTETVE (megl\u00e9v\u0151 poz\u00edci\u00f3 v\u00e9delme \u00e9l).\nFolytat\u00e1shoz nyomd meg a \u25b6\ufe0f Start gombot."); wake = True
        elif tl in ("/status", "/allapot", "status", "allapot", "\u00e1llapot") or "\U0001f4ca" in txt:
            send_menu(format_status(rs))
    return wake
def sleep_poll(rs, total_s):
    dl = time.time() + float(total_s)
    while time.time() < dl:
        rem = dl - time.time()
        if rem <= 0: break
        t0 = time.time()
        if poll_once(rs, pt=min(3, max(1, int(rem)))): return
        if time.time() - t0 < 1.0: time.sleep(min(2.0, max(0.2, dl - time.time())))

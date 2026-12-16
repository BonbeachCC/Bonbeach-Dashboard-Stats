"""TEMPORARY diagnostic: for one player, list every Bonbeach game since the
25 Aug export and whether they're named in it (top-level appearances) and
whether they show up in the innings (periods) — the dashboard only counts
the latter."""
import json, os, time
import fetch_playhq_data as f

TARGET = os.environ.get("CHECK_PLAYER", "cunningham, shaun")
counted = f.load_counted_game_ids()
out = []
for season in f.get_seasons():
    teams = f.get_teams_for_season(season["id"])
    bb = f.filter_bonbeach_teams(teams)
    if not bb:
        continue
    bb_ids = {t["id"] for t in bb}
    names = {t["id"]: t.get("name") for t in teams}
    grades = {t["grade"]["id"] for t in bb if t.get("grade")}
    rows = []
    for gid in grades:
        for g in f.get_grade_fixture(gid):
            if not any(t.get("id") in bb_ids for t in g.get("teams", [])):
                continue
            date, _ = f._match_start_date_time(g)
            if not date or date < "2026-08-25" or date > f.today_iso():
                continue
            s = f.get_game_summary(g["id"]); time.sleep(0.25)
            named = in_periods = False
            team_name = None
            if s:
                ids = set()
                for a in s.get("appearances", []) or []:
                    if f.player_key(a.get("lastName") or "", a.get("firstName") or "") == TARGET:
                        named = True; ids.add(a.get("id")); team_name = names.get(a.get("teamId"))
                for p in s.get("periods", []) or []:
                    for tb in p.get("teams", []) or []:
                        for a in tb.get("appearances", []) or []:
                            if a.get("id") in ids:
                                in_periods = True
            if named or in_periods:
                rows.append({"date": date, "status": g.get("status"), "round": g.get("_round_name"),
                    "team": team_name, "named_in_team": named, "in_innings": in_periods,
                    "counted_by_dashboard": g.get("id") in counted, "url": g.get("url")})
    if rows:
        out.append({"season": season.get("name"), "games": sorted(rows, key=lambda r: r["date"])})
os.makedirs("diagnostics", exist_ok=True)
json.dump(out, open("diagnostics/player_check.json", "w"), indent=1)
print(json.dumps(out, indent=1))

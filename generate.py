#!/usr/bin/env python3
"""Fetch the official F1 ICS calendar and publish Chinese subscription files."""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple
from zoneinfo import ZoneInfo

OFFICIAL_ICS_URL = (
    "https://ics.ecal.com/ecal-sub/69d8226d9b63a5000231074a/Formula%201.ics"
)
OFFICIAL_CALENDAR_PAGE = "https://calendar.formula1.com/"
OFFICIAL_SCHEDULE_PAGE = "https://www.formula1.com/en/racing/{season}"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
BEIJING = ZoneInfo("Asia/Shanghai")
ROOT = Path(__file__).resolve().parent

LOCATION_ZH = {
    "Bahrain": "巴林",
    "Saudi Arabia": "沙特阿拉伯",
    "Australia": "澳大利亚",
    "Japan": "日本",
    "China": "中国",
    "United States": "美国",
    "Canada": "加拿大",
    "Monaco": "摩纳哥",
    "Portugal": "葡萄牙",
    "United Kingdom": "英国",
    "Austria": "奥地利",
    "Belgium": "比利时",
    "Hungary": "匈牙利",
    "Italy": "意大利",
    "Spain": "西班牙",
    "Azerbaijan": "阿塞拜疆",
    "Turkey": "土耳其",
    "Singapore": "新加坡",
    "Mexico": "墨西哥",
    "Brazil": "巴西",
    "Qatar": "卡塔尔",
    "United Arab Emirates": "阿联酋",
    "Netherlands": "荷兰",
    "France": "法国",
    "Germany": "德国",
}

# Longer / more specific keys first so Miami and Las Vegas do not fall through to United States.
GP_RULES = [
    ("PRE-SEASON TESTING", "季前测试", "testing", None, "巴林国际赛道", "Asia/Bahrain"),
    ("LAS VEGAS", "拉斯维加斯大奖赛", "las-vegas", "拉斯维加斯", "拉斯维加斯大道赛道", "America/Los_Angeles"),
    ("MIAMI", "迈阿密大奖赛", "miami", "迈阿密", "迈阿密国际赛道", "America/New_York"),
    ("ABU DHABI", "阿布扎比大奖赛", "abu-dhabi", "阿布扎比", "亚斯码头赛道", "Asia/Dubai"),
    ("SAO PAULO", "圣保罗大奖赛", "brazil", "圣保罗", "若泽·卡洛斯·帕塞赛道", "America/Sao_Paulo"),
    ("SÃO PAULO", "圣保罗大奖赛", "brazil", "圣保罗", "若泽·卡洛斯·帕塞赛道", "America/Sao_Paulo"),
    ("UNITED STATES", "美国大奖赛", "united-states", "奥斯汀", "美洲赛道", "America/Chicago"),
    ("SAUDI ARABIAN", "沙特阿拉伯大奖赛", "saudi-arabia", "吉达", "吉达滨海赛道", "Asia/Riyadh"),
    ("AUSTRALIAN", "澳大利亚大奖赛", "australia", "墨尔本", "阿尔伯特公园赛道", "Australia/Melbourne"),
    ("JAPANESE", "日本大奖赛", "japan", "铃鹿", "铃鹿赛道", "Asia/Tokyo"),
    ("CHINESE", "中国大奖赛", "china", "上海", "上海国际赛车场", "Asia/Shanghai"),
    ("BAHRAIN", "巴林大奖赛", "bahrain", "萨基尔", "巴林国际赛道", "Asia/Bahrain"),
    ("CANADA", "加拿大大奖赛", "canada", "蒙特利尔", "吉尔·维伦纽夫赛道", "America/Toronto"),
    ("MONACO", "摩纳哥大奖赛", "monaco", "蒙特卡洛", "摩纳哥赛道", "Europe/Monaco"),
    ("PORTUGAL", "葡萄牙大奖赛", "portugal", "波尔蒂芒", "阿尔加维国际赛道", "Europe/Lisbon"),
    ("BRITISH", "英国大奖赛", "great-britain", "银石", "银石赛道", "Europe/London"),
    ("AUSTRIAN", "奥地利大奖赛", "austria", "施皮尔贝格", "红牛环赛道", "Europe/Vienna"),
    ("BELGIAN", "比利时大奖赛", "belgium", "斯帕", "斯帕-弗朗科尔尚赛道", "Europe/Brussels"),
    ("HUNGARIAN", "匈牙利大奖赛", "hungary", "布达佩斯", "亨格罗宁赛道", "Europe/Budapest"),
    ("D'ITALIA", "意大利大奖赛", "italy", "蒙扎", "蒙扎国家赛车场", "Europe/Rome"),
    ("ITALIAN", "意大利大奖赛", "italy", "蒙扎", "蒙扎国家赛车场", "Europe/Rome"),
    ("ESPAÑA", "西班牙大奖赛", "spain", "马德里", "马德里 Madring 赛道", "Europe/Madrid"),
    ("SPANISH", "西班牙大奖赛", "spain", "马德里", "马德里 Madring 赛道", "Europe/Madrid"),
    ("AZERBAIJAN", "阿塞拜疆大奖赛", "azerbaijan", "巴库", "巴库市街赛道", "Asia/Baku"),
    ("TURKISH", "土耳其大奖赛", "turkey", "伊斯坦布尔", "伊斯坦布尔公园赛道", "Europe/Istanbul"),
    ("SINGAPORE", "新加坡大奖赛", "singapore", "滨海湾", "滨海湾市街赛道", "Asia/Singapore"),
    ("MEXICO", "墨西哥大奖赛", "mexico", "墨西哥城", "罗德里格斯兄弟赛道", "America/Mexico_City"),
    ("MÉXICO", "墨西哥大奖赛", "mexico", "墨西哥城", "罗德里格斯兄弟赛道", "America/Mexico_City"),
    ("QATAR", "卡塔尔大奖赛", "qatar", "卢赛尔", "卢赛尔国际赛道", "Asia/Qatar"),
    ("DUTCH", "荷兰大奖赛", "netherlands", "赞德沃特", "赞德沃特赛道", "Europe/Amsterdam"),
    ("EMILIA", "艾米利亚-罗马涅大奖赛", "emilia-romagna", "伊莫拉", "恩佐与迪诺·法拉利赛道", "Europe/Rome"),
]

SESSION_RULES = [
    (r"Practice 1 \(TBC\)", "第1天测试", "testing", True),
    (r"Practice 2 \(TBC\)", "第2天测试", "testing", True),
    (r"Practice 3 \(TBC\)", "第3天测试", "testing", True),
    (r"Practice 4 \(TBC\)", "第4天测试", "testing", True),
    (r"Sprint Qualification", "冲刺排位赛", "sprint_qualifying", False),
    (r"Sprint Qualifying", "冲刺排位赛", "sprint_qualifying", False),
    (r"Sprint Shootout", "冲刺排位赛", "sprint_qualifying", False),
    (r"Sprint Race", "冲刺赛", "sprint", False),
    (r"^Sprint$", "冲刺赛", "sprint", False),
    (r"Practice 1", "第一次练习赛", "practice", False),
    (r"Practice 2", "第二次练习赛", "practice", False),
    (r"Practice 3", "第三次练习赛", "practice", False),
    (r"Qualifying", "排位赛", "qualifying", False),
    (r"^Race$", "正赛", "race", False),
]


def fetch_official_ics(url: str = OFFICIAL_ICS_URL) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/calendar"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def unfold_ics(raw: str) -> str:
    return re.sub(r"\r?\n[ \t]", "", raw.replace("\r\n", "\n").replace("\r", "\n"))


def parse_field(block: str, name: str) -> Tuple[str, str]:
    match = re.search(rf"^{re.escape(name)}(;[^:]*)?:(.*)$", block, re.M)
    if not match:
        return "", ""
    params = match.group(1) or ""
    return params, match.group(2).strip()


def parse_ics_datetime(params: str, value: str) -> Tuple[datetime, bool]:
    if "VALUE=DATE" in params or (value and "T" not in value):
        day = datetime.strptime(value[:8], "%Y%m%d").replace(tzinfo=timezone.utc)
        return day, True
    if value.endswith("Z"):
        return datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc), False
    return datetime.strptime(value, "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc), False


def match_gp(summary: str, location: str) -> Dict[str, Optional[str]]:
    upper = summary.upper()
    for key, name_zh, slug, city, circuit, tz in GP_RULES:
        if key in upper:
            return {
                "name_zh": name_zh,
                "slug": slug,
                "city": city,
                "circuit": circuit,
                "tz": tz,
                "kind": "testing" if slug == "testing" else "grand-prix",
            }
    loc_zh = LOCATION_ZH.get(location, location)
    return {
        "name_zh": f"{loc_zh}大奖赛" if location else "大奖赛",
        "slug": re.sub(r"[^a-z0-9]+", "-", location.lower()).strip("-") or "unknown",
        "city": loc_zh,
        "circuit": loc_zh,
        "tz": "UTC",
        "kind": "grand-prix",
    }


def match_session(session_en: str) -> Dict[str, object]:
    for pattern, name_zh, kind, tbc in SESSION_RULES:
        if re.search(pattern, session_en, re.I):
            return {"name_zh": name_zh, "kind": kind, "tbc": tbc, "name_en": session_en}
    return {"name_zh": session_en, "kind": "other", "tbc": "TBC" in session_en.upper(), "name_en": session_en}


def parse_events(raw: str) -> List[dict]:
    text = unfold_ics(raw)
    events = []
    for chunk in text.split("BEGIN:VEVENT")[1:]:
        block = chunk.split("END:VEVENT")[0]
        _, summary = parse_field(block, "SUMMARY")
        _, location = parse_field(block, "LOCATION")
        start_params, dtstart = parse_field(block, "DTSTART")
        end_params, dtend = parse_field(block, "DTEND")
        _, uid = parse_field(block, "UID")
        _, last_modified = parse_field(block, "LAST-MODIFIED")
        _, sequence = parse_field(block, "SEQUENCE")
        if " - " not in summary:
            continue
        gp_en, session_en = summary.rsplit(" - ", 1)
        start, all_day = parse_ics_datetime(start_params, dtstart)
        end, _ = parse_ics_datetime(end_params, dtend)
        year_match = re.search(r"(20\d{2})", summary)
        season = int(year_match.group(1)) if year_match else start.year
        gp = match_gp(summary, location)
        session = match_session(session_en)
        events.append(
            {
                "uid": uid,
                "summary_en": summary,
                "gp_en": re.sub(r"^[^\w]+", "", gp_en).strip(),
                "session_en": session_en,
                "location_en": location,
                "location_zh": LOCATION_ZH.get(location, location),
                "start": start,
                "end": end,
                "all_day": all_day,
                "season": season,
                "last_modified": last_modified,
                "sequence": sequence or "0",
                **gp,
                "session_zh": session["name_zh"],
                "session_kind": session["kind"],
                "tbc": session["tbc"],
            }
        )
    events.sort(key=lambda item: (item["start"], item["summary_en"]))
    assign_rounds(events)
    mark_sprint_weekends(events)
    return events


def assign_rounds(events: List[dict]) -> None:
    rounds = {}
    next_round = 1
    for event in events:
        if event["kind"] == "testing":
            event["round"] = None
            continue
        key = (event["season"], event["slug"])
        if key not in rounds:
            rounds[key] = next_round
            next_round += 1
        event["round"] = rounds[key]


def mark_sprint_weekends(events: List[dict]) -> None:
    sprint_keys = {
        (event["season"], event["slug"])
        for event in events
        if event["session_kind"] in {"sprint", "sprint_qualifying"}
    }
    for event in events:
        event["sprint_weekend"] = (event["season"], event["slug"]) in sprint_keys


def ics_escape(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )


def fold_line(line: str) -> str:
    encoded = line.encode("utf-8")
    if len(encoded) <= 75:
        return line
    parts: List[str] = []
    remaining = encoded
    first = True
    while remaining:
        limit = 75 if first else 74
        chunk = remaining[:limit]
        while chunk:
            try:
                chunk.decode("utf-8")
                break
            except UnicodeDecodeError:
                chunk = chunk[:-1]
        parts.append(chunk.decode("utf-8"))
        remaining = remaining[len(chunk) :]
        first = False
    return "\r\n ".join(parts)


def format_utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def format_date(dt: datetime) -> str:
    return dt.strftime("%Y%m%d")


def format_cn_range(event: dict) -> str:
    if event["all_day"]:
        start = event["start"].strftime("%Y年%-m月%-d日")
        end_day = (event["end"] - timedelta(days=1)).strftime("%Y年%-m月%-d日")
        if start == end_day:
            return f"{start}（全天，具体时段待官方确认）"
        return f"{start} 至 {end_day}（全天，具体时段待官方确认）"
    start = event["start"].astimezone(BEIJING)
    end = event["end"].astimezone(BEIJING)
    if start.date() == end.date():
        return f"{start.strftime('%Y年%-m月%-d日 %H:%M')}–{end.strftime('%H:%M')}（北京时间）"
    return (
        f"{start.strftime('%Y年%-m月%-d日 %H:%M')}–"
        f"{end.strftime('%Y年%-m月%-d日 %H:%M')}（北京时间）"
    )


def format_local_range(event: dict) -> str:
    if event["all_day"]:
        return "当地具体开赛时间待官方确认"
    tz = ZoneInfo(event["tz"] or "UTC")
    start = event["start"].astimezone(tz)
    end = event["end"].astimezone(tz)
    city = event["city"] or event["location_zh"]
    if start.date() == end.date():
        return f"{start.strftime('%Y年%-m月%-d日 %H:%M')}–{end.strftime('%H:%M')}（{city}当地时间）"
    return (
        f"{start.strftime('%Y年%-m月%-d日 %H:%M')}–"
        f"{end.strftime('%Y年%-m月%-d日 %H:%M')}（{city}当地时间）"
    )


def event_title(event: dict) -> str:
    if event["kind"] == "testing":
        title = f"「F1 {event['name_zh']}」{event['session_zh']}"
    elif event["round"]:
        title = f"「F1 第{event['round']}站 {event['name_zh']}」{event['session_zh']}"
    else:
        title = f"「F1 {event['name_zh']}」{event['session_zh']}"
    if event["tbc"]:
        title += "（待定）"
    return title


def event_description(event: dict, updated: str) -> str:
    lines = []
    if event["kind"] == "testing":
        lines.append("类型：季前测试")
    else:
        weekend = "冲刺周末" if event["sprint_weekend"] else "常规周末"
        lines.append(f"分站：第{event['round']}站 · {event['name_zh']}")
        lines.append(f"周末类型：{weekend}")
    place = event["location_zh"]
    if event["city"]:
        place = f"{place} · {event['city']}"
    lines.append(f"地点：{place}")
    if event["circuit"]:
        lines.append(f"赛道：{event['circuit']}")
    lines.append(f"赛程：{event['session_zh']}")
    lines.append(f"时间：{format_cn_range(event)}")
    if not event["all_day"]:
        lines.append(f"当地：{format_local_range(event)}")
    lines.append("")
    lines.append("数据来源：F1 官方赛历")
    lines.append(OFFICIAL_CALENDAR_PAGE)
    if event["kind"] != "testing":
        lines.append(OFFICIAL_SCHEDULE_PAGE.format(season=event["season"]) + f"/{event['slug']}")
    else:
        lines.append(OFFICIAL_SCHEDULE_PAGE.format(season=event["season"]))
    lines.append(f"更新时间：{updated}")
    return "\n".join(lines)


def weekday_cn(dt: datetime) -> str:
    names = "一二三四五六日"
    local = dt.astimezone(BEIJING) if dt.tzinfo else dt
    return f"周{names[local.weekday()]}"


def build_calendar(events: Iterable[dict], cal_name: str, cal_desc: str, updated_stamp: str) -> str:
    now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "PRODID:-//F1Calendar ZH//Official F1 Chinese Calendar//CN",
        "VERSION:2.0",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{ics_escape(cal_name)}",
        "X-WR-TIMEZONE:Asia/Shanghai",
        f"X-WR-CALDESC:{ics_escape(cal_desc)}",
        "REFRESH-INTERVAL;VALUE=DURATION:PT6H",
        "X-PUBLISHED-TTL:PT6H",
        "BEGIN:VTIMEZONE",
        "TZID:Asia/Shanghai",
        "X-LIC-LOCATION:Asia/Shanghai",
        "BEGIN:STANDARD",
        "TZOFFSETFROM:+0800",
        "TZOFFSETTO:+0800",
        "TZNAME:CST",
        "DTSTART:19700101T000000",
        "END:STANDARD",
        "END:VTIMEZONE",
    ]
    for event in events:
        title = event_title(event)
        desc = event_description(event, updated_stamp)
        location = event["circuit"] or event["location_zh"]
        created = event["last_modified"] or now
        lines.extend(
            [
                "BEGIN:VEVENT",
                f"UID:f1zh-{event['uid']}@f1calendar",
                f"DTSTAMP:{now}",
                f"CREATED:{created}",
                f"LAST-MODIFIED:{created}",
            ]
        )
        if event["all_day"]:
            lines.append(f"DTSTART;VALUE=DATE:{format_date(event['start'])}")
            lines.append(f"DTEND;VALUE=DATE:{format_date(event['end'])}")
        else:
            lines.append(f"DTSTART:{format_utc(event['start'])}")
            lines.append(f"DTEND:{format_utc(event['end'])}")
        lines.extend(
            [
                f"SUMMARY:{ics_escape(title)}",
                f"DESCRIPTION:{ics_escape(desc)}",
                f"LOCATION:{ics_escape(location)}",
                "STATUS:CONFIRMED" if not event["tbc"] else "STATUS:TENTATIVE",
                "TRANSP:TRANSPARENT",
                f"SEQUENCE:{event['sequence']}",
                "CLASS:PUBLIC",
            ]
        )
        if not event["all_day"]:
            lines.extend(
                [
                    "BEGIN:VALARM",
                    "TRIGGER:-PT30M",
                    "ACTION:DISPLAY",
                    f"DESCRIPTION:{ics_escape(title + ' 即将开始')}",
                    "END:VALARM",
                ]
            )
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold_line(line) for line in lines) + "\r\n"


def schedule_payload(events: List[dict], updated: str) -> dict:
    weekends = []
    grouped: Dict[Tuple[int, str], List[dict]] = defaultdict(list)
    order = []
    for event in events:
        key = (event["season"], event["slug"])
        if key not in grouped:
            order.append(key)
        grouped[key].append(event)

    for key in order:
        items = grouped[key]
        first = items[0]
        sessions = []
        for event in items:
            start_bj = None if event["all_day"] else event["start"].astimezone(BEIJING).isoformat()
            sessions.append(
                {
                    "title": event_title(event),
                    "session": event["session_zh"],
                    "kind": event["session_kind"],
                    "tbc": event["tbc"],
                    "allDay": event["all_day"],
                    "startUtc": event["start"].astimezone(timezone.utc).isoformat(),
                    "endUtc": event["end"].astimezone(timezone.utc).isoformat(),
                    "startBeijing": start_bj,
                    "beijingLabel": format_cn_range(event),
                    "weekday": weekday_cn(event["start"] if event["all_day"] else event["start"]),
                }
            )
        weekends.append(
            {
                "season": first["season"],
                "round": first["round"],
                "name": first["name_zh"],
                "slug": first["slug"],
                "location": first["location_zh"],
                "city": first["city"],
                "circuit": first["circuit"],
                "sprintWeekend": first["sprint_weekend"],
                "kind": first["kind"],
                "sessions": sessions,
            }
        )
    seasons = sorted({event["season"] for event in events})
    return {
        "updated": updated,
        "source": OFFICIAL_ICS_URL,
        "sourcePage": OFFICIAL_CALENDAR_PAGE,
        "seasons": seasons,
        "eventCount": len(events),
        "weekends": weekends,
    }


def write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def generate(raw: str, out_dir: Path) -> dict:
    events = parse_events(raw)
    if not events:
        raise SystemExit("官方日历里没有解析到任何赛程，已停止生成。")

    updated = datetime.now(BEIJING).strftime("%Y-%m-%d %H:%M")
    seasons = " / ".join(str(year) for year in sorted({event["season"] for event in events}))
    desc = f"根据 F1 官方赛历生成的中文订阅，当前覆盖 {seasons} 赛季。更新时间：{updated}"

    calendars = {
        "calendar.ics": (
            events,
            "F1 中文赛历",
            desc + "。包含练习赛、排位赛、冲刺赛、正赛与季前测试。",
        ),
        "cal_race.ics": (
            [event for event in events if event["session_kind"] == "race"],
            "F1 中文赛历 · 正赛",
            desc + "。仅包含各站正赛。",
        ),
        "cal_weekend.ics": (
            [
                event
                for event in events
                if event["session_kind"] in {"qualifying", "sprint_qualifying", "sprint", "race"}
            ],
            "F1 中文赛历 · 正赛与排位",
            desc + "。包含排位赛、冲刺排位赛、冲刺赛和正赛。",
        ),
        "cal_practice.ics": (
            [event for event in events if event["session_kind"] in {"practice", "testing"}],
            "F1 中文赛历 · 练习赛",
            desc + "。包含练习赛与季前测试。",
        ),
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    for filename, (subset, name, calendar_desc) in calendars.items():
        write_text(out_dir / filename, build_calendar(subset, name, calendar_desc, updated))

    payload = schedule_payload(events, updated)
    write_text(out_dir / "schedule.json", json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    write_text(out_dir / "updated.txt", updated + "\n")
    return payload


def verify(payload: dict, events_count: int) -> None:
    races = [
        session
        for weekend in payload["weekends"]
        for session in weekend["sessions"]
        if session["kind"] == "race"
    ]
    if payload["eventCount"] != events_count:
        raise SystemExit("生成后的场次数与解析结果不一致。")
    if len(races) < 1:
        raise SystemExit("没有生成任何正赛，请检查官方日历格式是否变化。")
    print(f"已生成 {payload['eventCount']} 场官方赛程，其中正赛 {len(races)} 场。")
    print(f"更新时间：{payload['updated']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 F1 中文日历订阅文件")
    parser.add_argument("--from-file", type=Path, help="使用本地官方 ICS，而不是重新下载")
    parser.add_argument("--out", type=Path, default=ROOT, help="输出目录")
    args = parser.parse_args()

    if args.from_file:
        raw = args.from_file.read_text(encoding="utf-8")
    else:
        raw = fetch_official_ics()
        (args.out / "official.en.ics").write_text(raw, encoding="utf-8")

    payload = generate(raw, args.out)
    verify(payload, payload["eventCount"])


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"生成失败：{exc}", file=sys.stderr)
        raise

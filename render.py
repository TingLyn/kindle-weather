#!/usr/bin/env python3
"""Render a 600x800 grayscale weather PNG for a Kindle KT2 screensaver.

Data: Open-Meteo (no API key). Location defaults to Suzhou, override with
WEATHER_LAT / WEATHER_LON / WEATHER_PLACE env vars.
Output: public/weather.png (8-bit grayscale, 600x800)
"""
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone

from PIL import Image, ImageDraw, ImageFont

LAT = os.environ.get("WEATHER_LAT", "31.2989")
LON = os.environ.get("WEATHER_LON", "120.5853")
PLACE = os.environ.get("WEATHER_PLACE", "苏州")
TZ = timezone(timedelta(hours=8))

WMO = {
    0: "晴", 1: "晴间多云", 2: "多云", 3: "阴", 45: "雾", 48: "雾凇",
    51: "毛毛雨", 53: "毛毛雨", 55: "毛毛雨", 56: "冻毛毛雨", 57: "冻毛毛雨",
    61: "小雨", 63: "中雨", 65: "大雨", 66: "冻雨", 67: "冻雨",
    71: "小雪", 73: "中雪", 75: "大雪", 77: "雪粒",
    80: "阵雨", 81: "阵雨", 82: "暴雨", 85: "阵雪", 86: "阵雪",
    95: "雷阵雨", 96: "雷阵雨伴冰雹", 99: "雷阵雨伴冰雹",
}
WEEK = "一二三四五六日"


def fetch():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={LAT}&longitude={LON}"
        "&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m"
        "&hourly=temperature_2m,precipitation_probability,weather_code"
        "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&timezone=Asia%2FShanghai&forecast_days=7"
    )
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold
        else "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def center(draw, cx, y, text, fnt, fill=0):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def main():
    data = fetch()
    cur, daily, hourly = data["current"], data["daily"], data["hourly"]
    now = datetime.now(TZ)

    img = Image.new("L", (600, 800), 255)
    d = ImageDraw.Draw(img)

    center(d, 300, 28, PLACE, font(44, bold=True))
    center(d, 300, 88, now.strftime(f"%Y年%m月%d日 星期{WEEK[now.weekday()]}"), font(28))
    d.line([(40, 140), (560, 140)], fill=0, width=3)

    center(d, 300, 158, f"{cur['temperature_2m']:.0f}°", font(150, bold=True))
    center(d, 300, 330, WMO.get(cur["weather_code"], ""), font(48, bold=True))
    center(
        d, 300, 396,
        f"体感 {cur['apparent_temperature']:.0f}°  湿度 {cur['relative_humidity_2m']:.0f}%  "
        f"风速 {cur['wind_speed_10m']:.0f} km/h",
        font(26),
    )
    center(
        d, 300, 436,
        f"今日 {daily['temperature_2m_min'][0]:.0f}° ~ {daily['temperature_2m_max'][0]:.0f}°"
        f"  降水概率 {daily['precipitation_probability_max'][0] or 0:.0f}%",
        font(28),
    )
    d.line([(40, 486), (560, 486)], fill=0, width=3)

    y = 506
    for i in range(1, 7):
        day = datetime.fromisoformat(daily["time"][i])
        label = "明天" if i == 1 else f"周{WEEK[day.weekday()]}"
        d.text((48, y), label, font=font(28), fill=0)
        d.text((150, y), WMO.get(daily["weather_code"][i], ""), font=font(28), fill=0)
        temp = f"{daily['temperature_2m_min'][i]:.0f}° ~ {daily['temperature_2m_max'][i]:.0f}°"
        d.text((560 - d.textlength(temp, font=font(28)), y), temp, font=font(28), fill=0)
        y += 42

    center(d, 300, 762, f"更新于 {now.strftime('%H:%M')} · Open-Meteo", font(20), fill=90)

    os.makedirs("public", exist_ok=True)
    img.save("public/weather.png")
    print("wrote public/weather.png")


if __name__ == "__main__":
    main()

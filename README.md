<p align="center">
  <img src="assets/banner.png" alt="F1 中文赛历横幅" width="100%" />
</p>

<p align="center">
  <a href="https://calendar.formula1.com/"><img alt="F1" src="https://img.shields.io/badge/F1-E10600?style=plastic&logo=f1&logoColor=white"></a>
  <a href="https://conflux-336.github.io/F1Calendar/"><img alt="GitHub Pages" src="https://img.shields.io/github/deployments/Conflux-336/F1Calendar/github-pages?style=plastic&label=GitHub%20Pages&logo=githubpages&logoColor=white"></a>
  <a href="https://conflux-336.github.io/F1Calendar/calendar.ics"><img alt="ICS" src="https://img.shields.io/badge/ICS-完整版订阅-111827?style=plastic"></a>
  <img alt="赛季" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FConflux-336%2FF1Calendar%2Fmain%2Fschedule.json&query=seasons%5B0%5D&label=%E8%B5%9B%E5%AD%A3&style=flat&color=1f2937&labelColor=15151e&logo=f1&logoColor=white">
  <img alt="语言" src="https://img.shields.io/badge/语言-中文-b91c1c?style=plastic">
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/github/license/Conflux-336/F1Calendar?style=plastic"></a>
</p>

<p align="center">
  <img alt="HTML5" src="https://img.shields.io/badge/HTML5-E34F26.svg?style=flat&logo=html5&logoColor=white">
  <img alt="CSS3" src="https://img.shields.io/badge/CSS3-1572B6.svg?style=flat&logo=css3&logoColor=white">
  <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-323330.svg?style=flat&logo=javascript&logoColor=F7DF1E">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=flat&logo=Python&logoColor=ffffff">
  <a href="https://github.com/Conflux-336/F1Calendar/actions/workflows/update.yml"><img alt="Pit Crew" src="https://img.shields.io/github/actions/workflow/status/Conflux-336/F1Calendar/update.yml?style=flat&label=Pit%20Crew&labelColor=15151e&color=E10600&logo=f1&logoColor=white"></a>
</p>

<p align="center">
  <a href="https://calendar.formula1.com/"><img alt="数据来源" src="https://img.shields.io/badge/数据来源-F1%20官方赛历-e10600?style=flat&labelColor=15151e&logo=f1&logoColor=white"></a>
  <img alt="更新" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FConflux-336%2FF1Calendar%2Fmain%2Fschedule.json&query=updated&label=%E6%9B%B4%E6%96%B0&style=flat&color=374151&labelColor=15151e&logo=f1&logoColor=white">
  <img alt="场次" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FConflux-336%2FF1Calendar%2Fmain%2Fschedule.json&query=eventCount&label=%E5%9C%BA%E6%AC%A1&style=flat&color=374151&labelColor=15151e&logo=f1&logoColor=white">
  <img alt="时区" src="https://img.shields.io/badge/时间戳-UTC%20自动换算-374151?style=flat&labelColor=15151e&logo=f1&logoColor=white">
</p>

<p align="center">
  <img alt="揭幕战" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FConflux-336%2FF1Calendar%2Fmain%2Fschedule.json&query=weekends%5B1%5D.name&label=%E6%8F%AD%E5%B9%95%E6%88%98&style=flat&color=E10600&labelColor=15151e&logo=f1&logoColor=white">
  <img alt="收官战" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FConflux-336%2FF1Calendar%2Fmain%2Fschedule.json&query=weekends%5B24%5D.name&label=%E6%94%B6%E5%AE%98%E6%88%98&style=flat&color=E10600&labelColor=15151e&logo=f1&logoColor=white">
  <img alt="首站赛道" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FConflux-336%2FF1Calendar%2Fmain%2Fschedule.json&query=weekends%5B1%5D.circuit&label=%E9%A6%96%E7%AB%99%E8%B5%9B%E9%81%93&style=flat&color=E10600&labelColor=15151e&logo=f1&logoColor=white">
  <img alt="Lights Out" src="https://img.shields.io/badge/Lights%20Out-AND%20AWAY%20WE%20GO!-E10600?style=flat&labelColor=15151e&logo=f1&logoColor=white">
</p>

# F1 中文赛历

根据 [F1 官方赛历](https://calendar.formula1.com/) 生成的中文日历订阅。做法类似 [ChinaCalendar](https://github.com/YangH9/ChinaCalendar)：发布 `.ics` 文件，用系统日历订阅即可。

官方日历目前是英文标题，例如 `FORMULA 1 HEINEKEN CHINESE GRAND PRIX 2027 - Race`。本项目会把它转成：

- `「F1 第5站 中国大奖赛」正赛`
- 详情里写北京时间、当地时间、赛道和分站信息
- 时间戳仍使用官方 UTC，手机日历会自动换算成你所在时区

站点：<https://conflux-336.github.io/F1Calendar/>

## 订阅链接

- 完整版：<https://conflux-336.github.io/F1Calendar/calendar.ics>
- 正赛与排位：<https://conflux-336.github.io/F1Calendar/cal_weekend.ics>
- 仅正赛：<https://conflux-336.github.io/F1Calendar/cal_race.ics>
- 练习赛：<https://conflux-336.github.io/F1Calendar/cal_practice.ics>

本地预览：

```bash
python3 generate.py
python3 -m http.server 8765
```

然后打开 <http://127.0.0.1:8765/>。

## 更新赛程

```bash
python3 generate.py
```

脚本会下载官方 ICS：

`https://ics.ecal.com/ecal-sub/69d8226d9b63a5000231074a/Formula%201.ics`

这是 [calendar.formula1.com](https://calendar.formula1.com/) 背后的官方订阅源。仓库里的 GitHub Action 可以每天自动刷新。

## 说明

- 非官方项目，只做中文转写和订阅托管
- 官方尚未公布具体时刻的场次会标记为待定
- 赛程变动以 F1 官方发布为准

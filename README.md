# Kindle 天气屏（KT2 / Kindle 7）

GitHub Actions 每小时渲染一张 600×800 灰度天气 PNG，发布到 GitHub Pages，
越狱 Kindle 定时拉取作为屏保显示。也可本地 Docker 运行：docker compose up -d --build，
图片在 http://<局域网IP>:8080/weather.png。

Kindle 端用 daily-kindle-screensaver-client 扩展定时拉图：
https://github.com/ZhxChen/daily-kindle-screensaver
config.sh 里 IMAGE_URI 填图片地址，UPDATE_TIMES 填刷新时刻，SCHEDULE_TZ="CST-8"。

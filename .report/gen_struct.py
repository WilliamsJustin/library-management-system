# -*- coding: utf-8 -*-
"""结构类插图：功能结构图、总体架构图、部署拓扑图。"""
import os
from svgkit import box, rbox, line, label, save, diamond

OUT = os.path.dirname(os.path.abspath(__file__))


def fig_func_tree():
    cols = [
        ("公共前台", ["馆藏检索与筛选", "图书详情与收藏", "本馆概况", "读者服务", "读者活动", "公告浏览", "自助注册"]),
        ("读者后台", ["自助借阅", "我的借阅(续借/归还)", "我的收藏", "我的罚款", "在线缴纳罚款", "通知与到期提醒"]),
        ("管理后台", ["图书编目与副本", "Excel 导入导出", "读者与停借管理", "借阅流通(代借/代还)", "逾期罚款管理", "公告/活动/咨询"]),
        ("安全与基础", ["登录认证", "会话超时控制", "角色权限校验", "数据概览统计", "接口文档"]),
    ]
    maxn = max(len(c[1]) for c in cols)
    step, ih = 44, 32
    top_item = 178
    H = top_item + (maxn - 1) * step + ih + 24
    cw, gap = 244, 16
    total = len(cols) * cw + (len(cols) - 1) * gap
    W = total + 60
    x0 = 30
    b = []
    root_w = 250
    b.append(box((W - root_w) / 2, 18, root_w, 46, "学校图书借阅系统", fs=18, bold=True, fill="#dce9f7"))
    rail = 92
    b.append(line([(W / 2, 64), (W / 2, rail)], arrow=False))
    centers = []
    for i, (title, items) in enumerate(cols):
        cx = x0 + i * (cw + gap) + cw / 2
        centers.append(cx)
        x = cx - cw / 2
        b.append(box(x, 104, cw, 44, title, fs=16, bold=True, fill="#e8f0fa"))
        spine = x + 14
        y = top_item
        b.append(line([(spine, 148), (spine, y + ih / 2)], arrow=False))
        for it in items:
            b.append(line([(spine, y + ih / 2), (x + 34, y + ih / 2)], arrow=False))
            b.append(box(x + 34, y, cw - 46, ih, it, fs=13.5, fill="#fbfbfc", rx=3))
            y += step
    b.append(line([(centers[0], rail), (centers[-1], rail)], arrow=False))
    for cx in centers:
        b.append(line([(cx, rail), (cx, 104)], arrow=False))
    save(OUT, "fig3-1", "\n".join(b), W, H)


def fig_arch():
    W = 1020
    b = []
    x, w = 66, W - 132

    def bar(y, text, fill):
        return box(x, y, w, 40, text, fs=15, bold=True, fill=fill)

    y = 22
    b.append(bar(y, "表现层（浏览器 / Vue 3 单页应用）", "#dce9f7")); y += 40
    pw = (w - 40) / 3
    for i, t in enumerate(["公共前台\n馆藏检索 / 图书详情 / 本馆概况", "读者后台\n借阅 / 续借 / 收藏 / 罚款 / 通知", "管理后台\n编目 / 读者 / 流通 / 罚款 / 内容"]):
        b.append(box(x + 10 + i * (pw + 10), y + 8, pw, 68, t, fs=13, fill="#ffffff"))
    y += 84

    b.append(bar(y, "接口层（Spring MVC + Spring Security 6）", "#e3eef7")); y += 40
    pw2 = (w - 50) / 4
    for i, t in enumerate(["RESTful 接口\n13 个 Controller", "会话鉴权\nLIBRARY_SESSION 凭证", "统一异常处理\n{code, message}", "Knife4j 文档\n/doc.html"]):
        b.append(box(x + 10 + i * (pw2 + 10), y + 8, pw2, 62, t, fs=12.5, fill="#ffffff"))
    y += 78

    b.append(bar(y, "业务层（Service + 规则引擎 + 定时任务）", "#e6f1e6")); y += 40
    pw3 = (w - 60) / 5
    for i, t in enumerate(["AuthService\n登录 / 注册 / 改密", "BookService\n书目与副本", "LoanService\n借 / 还 / 续借", "PenaltyService\n逾期结算", "ReaderService\n读者管理"]):
        b.append(box(x + 10 + i * (pw3 + 10), y + 8, pw3, 62, t, fs=12, fill="#ffffff"))
    y += 78
    b.append(box(x + 10, y, w - 20, 40,
                 "CirculationPolicy 借阅规则引擎（借期 / 上限 / 续借 / 罚款单价）　·　OverdueTask 逾期结算与到期提醒（30 秒轮询）",
                 fs=12.5, fill="#f4faf4"))
    y += 48

    b.append(bar(y, "持久层（MyBatis-Plus Mapper）", "#f7f0e0")); y += 40
    b.append(box(x + 10, y + 8, w - 20, 44,
                 "BookMapper · BookCopyMapper · ReaderMapper · LoanMapper · PenaltyMapper · FavoriteMapper · NotificationMapper 等 12 个 Mapper",
                 fs=12.5, fill="#ffffff"))
    y += 60

    b.append(bar(y, "数据层（MySQL 8 / Redis 7）", "#f2e6ea")); y += 40
    b.append(box(x + 10, y + 8, (w - 30) / 2, 52, "MySQL 8.0  school_library（12 张表）\n乐观锁 + 外键约束 + 复合索引", fs=12.5, fill="#ffffff"))
    b.append(box(x + 20 + (w - 30) / 2, y + 8, (w - 30) / 2, 52, "Redis 7  会话存储\n30 分钟空闲过期，不作持久化", fs=12.5, fill="#ffffff"))
    y += 68

    H = y + 16
    # 左侧依赖方向箭头
    b.append(line([(34, 60), (34, H - 54)], arrow=True, color="#9aa5b1", w=1.6, marker="g"))
    b.append(f'<text x="24" y="{(60 + H - 54) / 2}" font-family="SimSun" font-size="12.5" fill="#6b7480" text-anchor="middle" transform="rotate(-90 24 {(60 + H - 54) / 2})">依赖方向</text>')
    save(OUT, "fig3-3", "\n".join(b), W, H)


def fig_deploy():
    W, H = 980, 540
    b = []
    b.append(box(30, 78, 158, 84, "浏览器\n（桌面 / 移动）", fs=14, fill="#eef3f9"))
    b.append(f'<rect x="222" y="28" width="728" height="484" rx="10" fill="#fcfcfd" stroke="#8b939c" stroke-width="1.4" stroke-dasharray="8,5"/>')
    b.append(label(586, 54, "Docker 主机（docker compose 单机部署）", fs=14, color="#4a5560"))
    b.append(box(248, 76, 296, 92, "frontend 容器\nNginx :80\nVue 静态资源 + /api 反向代理", fs=13, fill="#e8f0fa"))
    b.append(box(248, 218, 296, 92, "app 容器\nSpring Boot 3 :8080\n会话认证 + 业务逻辑", fs=13, fill="#e6f1e6"))
    b.append(box(248, 362, 296, 92, "启动编排\n等待 mysql / redis\nhealthcheck 通过后启动", fs=13, fill="#ffffff"))
    b.append(box(628, 196, 296, 88, "mysql 容器\nMySQL 8.0.36 :3306\n数据卷 mysql_data", fs=13, fill="#f7f0e0"))
    b.append(box(628, 330, 296, 88, "redis 容器\nRedis 7-alpine :6379\n仅会话，关闭 RDB/AOF", fs=13, fill="#f2e6ea"))
    b.append(line([(188, 120), (248, 120)]))
    b.append(label(218, 110, "HTTP", fs=11))
    b.append(line([(396, 168), (396, 218)]))
    b.append(label(432, 197, "/api 反向代理", fs=11))
    b.append(line([(396, 310), (396, 362)]))
    b.append(label(438, 340, "健康依赖", fs=11))
    b.append(line([(544, 250), (628, 240)]))
    b.append(label(586, 236, "3306", fs=11))
    b.append(line([(544, 282), (628, 374)]))
    b.append(label(590, 348, "6379", fs=11))
    save(OUT, "fig3-4", "\n".join(b), W, H)


if __name__ == "__main__":
    fig_func_tree()
    fig_arch()
    fig_deploy()

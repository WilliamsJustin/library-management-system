# -*- coding: utf-8 -*-
"""报告插图生成：手写 SVG，保证中文与线宽可控。"""
import os, html

OUT = os.path.dirname(os.path.abspath(__file__))
FONT = "'Microsoft YaHei','SimHei',sans-serif"
SERIF = "'SimSun',serif"

def esc(s):
    return html.escape(str(s), quote=True)

def head(w, h):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
<marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
<path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker>
<marker id="ao" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
<path d="M0,0 L12,6 L0,12 z" fill="#fff" stroke="#333" stroke-width="1.2"/></marker>
</defs>
<rect width="100%" height="100%" fill="#ffffff"/>
'''

def box(x, y, w, h, text, fs=14, fill="#f5f6f8", stroke="#333", rx=5, bold=False, color="#1a1a1a", lh=None):
    """单行/多行文本框，text 用 \\n 分行"""
    lines = text.split("\n")
    fw = "bold" if bold else "normal"
    cy = y + h/2
    lh = lh or fs + 6
    start = cy - (len(lines)-1)*lh/2 + fs*0.36
    t = ""
    for i, ln in enumerate(lines):
        t += f'<text x="{x+w/2}" y="{start+i*lh}" font-family="{FONT}" font-size="{fs}" font-weight="{fw}" fill="{color}" text-anchor="middle">{esc(ln)}</text>'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" ry="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>{t}'

def rbox(x, y, w, h, text, fs=14, fill="#eef3f9"):
    return box(x, y, w, h, text, fs=fs, fill=fill, rx=h/2)

def diamond(cx, cy, w, h, text, fs=13, fill="#fff6e6"):
    pts = f"{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}"
    lines = text.split("\n")
    lh = fs + 5
    start = cy - (len(lines)-1)*lh/2 + fs*0.36
    t = ""
    for i, ln in enumerate(lines):
        t += f'<text x="{cx}" y="{start+i*lh}" font-family="{FONT}" font-size="{fs}" fill="#1a1a1a" text-anchor="middle">{esc(ln)}</text>'
    return f'<polygon points="{pts}" fill="{fill}" stroke="#333" stroke-width="1.4"/>{t}'

def line(pts, arrow=True, dash=None, color="#333", w=1.4):
    d = " ".join(f"{p[0]},{p[1]}" for p in pts)
    m = ' marker-end="url(#a)"' if arrow else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{w}"{da}{m}/>'

def label(x, y, text, fs=12, anchor="middle", color="#333", bg=True):
    w = len(text)*fs*0.55
    r = ""
    if bg:
        dx = {"middle": w/2, "start": -4, "end": w+4}[anchor]
        r = f'<rect x="{x-dx}" y="{y-fs}" width="{w+8}" height="{fs+6}" fill="#fff" opacity="0.92"/>'
    return r + f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{fs}" fill="{color}" text-anchor="{anchor}">{esc(text)}</text>'

def save(name, body, w, h):
    p = os.path.join(OUT, name + ".html")
    with open(p, "w", encoding="utf-8") as f:
        f.write(f'<html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0;background:#fff;}}</style></head><body>')
        f.write(head(w, h) + body + "</svg></body></html>")
    print("wrote", p, w, h)


# ---------------- 图3-1 系统功能结构图 ----------------
def fig_func_tree():
    W, H = 1100, 660
    b = []
    root_w = 240
    b.append(box((W-root_w)/2, 18, root_w, 46, "学校图书借阅系统", fs=17, bold=True, fill="#dfe9f5"))
    cols = [
        ("公共前台", ["馆藏检索与筛选", "图书详情与收藏", "本馆概况", "读者服务/活动", "公告浏览", "自助注册"]),
        ("读者后台", ["自助借阅", "我的借阅(续借/归还)", "我的收藏", "我的罚款", "在线缴纳罚款", "通知与到期提醒"]),
        ("管理后台", ["图书编目/副本", "Excel 导入导出", "读者与停借管理", "借阅流通(代借/代还)", "逾期罚款管理", "公告/活动/咨询"]),
        ("安全与基础", ["登录认证", "会话超时控制", "角色权限校验", "数据概览统计", "接口文档"]),
    ]
    n = len(cols)
    cw, gap = 240, 18
    total = n*cw + (n-1)*gap
    x0 = (W - total)/2
    spine_y = 106
    centers = []
    for i, (title, items) in enumerate(cols):
        cx = x0 + i*(cw+gap) + cw/2
        centers.append(cx)
        x = cx - cw/2
        b.append(box(x, 62, cw, 42, title, fs=15, bold=True, fill="#e8f0fa"))
        # 竖线
        spine = x + 16
        y_item = 138
        b.append(line([(cx, 104), (cx, spine_y)], arrow=False))
        lastx = None
        for it in items:
            b.append(line([(spine, spine_y), (spine, y_item+13), (x+32, y_item+13)], arrow=False))
            b.append(box(x+32, y_item, cw-46, 32, it, fs=13, fill="#fbfbfc", rx=3))
            y_item += 44
        b.append(line([(spine, spine_y), (spine, y_item-44+13)], arrow=False))
    # 顶部横梁
    b.append(line([(centers[0], spine_y), (centers[-1], spine_y)], arrow=False))
    save("fig3-1", "\n".join(b), W, H)


# ---------------- 图3-3 系统总体架构图 ----------------
def fig_arch():
    W, H = 1040, 780
    b = []
    x, w = 60, W-120
    layers = [
        ("表现层（浏览器 / Vue 3 单页应用）", "#dce8f7", None),
        ("接口层（Spring MVC + Spring Security 6）", "#e3eef7", None),
        ("业务层（Service + 规则引擎 + 定时任务）", "#e6f1e6", None),
        ("持久层（MyBatis-Plus Mapper）", "#f7f0e0", None),
        ("数据层（MySQL 8 / Redis 7）", "#f2e6ea", None),
    ]
    y = 24
    # 表现层
    b.append(box(x, y, w, 42, layers[0][0], fs=15, bold=True, fill="#dce8f7"))
    y += 42
    pw = (w-40)/3
    for i, t in enumerate(["公共前台\n馆藏检索 / 图书详情 / 概况 / 公告", "读者后台\n借阅 / 续借 / 收藏 / 罚款 / 通知", "管理后台\n编目 / 读者 / 流通 / 罚款 / 内容"]):
        b.append(box(x+10+i*(pw+10), y+8, pw, 72, t, fs=13, fill="#ffffff"))
    y += 88
    b.append(line([(W/2, y-80), (W/2, y)], arrow=True, dash="5,4", w=1.2))
    y += 8
    b.append(box(x, y, w, 42, layers[1][0], fs=15, bold=True, fill="#e3eef7"))
    y += 42
    pw2 = (w-50)/4
    for i, t in enumerate(["RESTful 接口\n13 个 Controller", "会话鉴权\nLIBRARY_SESSION Cookie", "统一异常处理\n{code,message}", "Knife4j 接口文档\n/doc.html"]):
        b.append(box(x+10+i*(pw2+10), y+8, pw2, 66, t, fs=12.5, fill="#ffffff"))
    y += 82
    b.append(line([(W/2, y-90), (W/2, y)], arrow=True, dash="5,4", w=1.2))
    y += 8
    b.append(box(x, y, w, 42, layers[2][0], fs=15, bold=True, fill="#e6f1e6"))
    y += 42
    pw3 = (w-60)/5
    for i, t in enumerate(["AuthService\n登录/注册/改密", "BookService\n书目与副本", "LoanService\n借还续借", "PenaltyService\n罚款结算", "ReaderService\n读者管理"]):
        b.append(box(x+10+i*(pw3+10), y+8, pw3, 66, t, fs=12, fill="#ffffff"))
    y += 82
    b.append(box(x, y, w, 38, "CirculationPolicy 借阅规则引擎（借期/上限/续借/罚款单价）  ·  OverdueTask 逾期结算与到期提醒（30s 轮询）",
                 fs=12.5, fill="#f3f9f3"))
    y += 46
    b.append(line([(W/2, y-54), (W/2, y)], arrow=True, dash="5,4", w=1.2))
    y += 8
    b.append(box(x, y, w, 42, layers[3][0], fs=15, bold=True, fill="#f7f0e0"))
    y += 42
    b.append(box(x+10, y+8, w-20, 48, "BookMapper · BookCopyMapper · ReaderMapper · LoanMapper · PenaltyMapper · FavoriteMapper · NotificationMapper 等 12 个 Mapper", fs=12.5, fill="#ffffff"))
    y += 64
    b.append(line([(W/2, y-72), (W/2, y)], arrow=True, dash="5,4", w=1.2))
    y += 8
    b.append(box(x, y, w, 42, layers[4][0], fs=15, bold=True, fill="#f2e6ea"))
    y += 42
    b.append(box(x+10, y+8, (w-30)/2, 54, "MySQL 8.0（school_library，12 张表）\n乐观锁 + 外键 + 复合索引", fs=12.5, fill="#ffffff"))
    b.append(box(x+20+(w-30)/2, y+8, (w-30)/2, 54, "Redis 7（会话存储）\n30 分钟空闲过期，只存会话不落盘", fs=12.5, fill="#ffffff"))
    save("fig3-3", "\n".join(b), W, H+60)


# ---------------- 图3-4 部署拓扑图 ----------------
def fig_deploy():
    W, H = 1000, 560
    b = []
    # 客户端
    b.append(box(40, 210, 150, 88, "浏览器\n(桌面 / 移动)", fs=14, fill="#eef3f9"))
    # Docker 主机
    b.append(f'<rect x="230" y="30" width="730" height="490" rx="10" fill="#fcfcfd" stroke="#888" stroke-width="1.4" stroke-dasharray="7,5"/>')
    b.append(label(595, 56, "Docker 主机（docker compose 单机部署）", fs=14, color="#555"))
    b.append(box(258, 78, 300, 96, "frontend 容器\nNginx :80\nVue 静态资源 + /api 反向代理", fs=13, fill="#e8f0fa"))
    b.append(box(258, 226, 300, 96, "app 容器\nSpring Boot 3 :8080\n会话认证 + 业务逻辑", fs=13, fill="#e6f1e6"))
    b.append(box(258, 374, 300, 100, "健康检查\n依赖 mysql / redis\nhealthy 后才启动 app", fs=13, fill="#ffffff"))
    b.append(box(640, 200, 296, 88, "mysql 容器\nMySQL 8.0.36 :3306\n数据卷 mysql_data", fs=13, fill="#f7f0e0"))
    b.append(box(640, 340, 296, 88, "redis 容器\nRedis 7-alpine :6379\n仅会话，关闭 RDB/AOF", fs=13, fill="#f2e6ea"))
    # 连线
    b.append(line([(190, 254), (258, 254)]))
    b.append(label(224, 244, "HTTP", fs=11))
    b.append(line([(408, 174), (408, 226)]))
    b.append(label(432, 204, "/api 反代", fs=11))
    b.append(line([(408, 322), (408, 374)]))
    b.append(label(446, 352, "健康依赖", fs=11))
    b.append(line([(558, 262), (640, 244)]))
    b.append(label(599, 240, "3306", fs=11))
    b.append(line([(558, 290), (640, 380)]))
    b.append(label(599, 348, "6379", fs=11))
    save("fig3-4", "\n".join(b), W, H)


if __name__ == "__main__":
    fig_func_tree()
    fig_arch()
    fig_deploy()

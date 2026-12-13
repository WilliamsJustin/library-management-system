# -*- coding: utf-8 -*-
"""流程类插图：借阅业务流程、登录认证流程、逾期结算流程、借阅状态机。"""
import os
from svgkit import box, rbox, line, label, save, diamond

OUT = os.path.dirname(os.path.abspath(__file__))


def fig_borrow_flow():
    W, H = 920, 990
    b = []
    L, LW = 250, 240      # 左列中心 / 宽
    R, RW = 736, 220      # 右列中心 / 宽
    b.append(rbox(L - 70, 24, 140, 40, "开始", fs=14, fill="#e8f0fa"))
    b.append(box(L - LW / 2, 84, LW, 44, "检索馆藏图书（关键词 / 字段 / 分类）", fs=13))
    b.append(box(L - LW / 2, 148, LW, 44, "查看图书详情，选择在架副本", fs=13))
    b.append(box(L - LW / 2, 212, LW, 44, "提交借阅申请", fs=13))
    b.append(line([(L, 64), (L, 84)]))
    b.append(line([(L, 128), (L, 148)]))
    b.append(line([(L, 192), (L, 212)]))
    b.append(line([(L, 256), (L, 274)]))
    b.append(diamond(L, 312, 214, 76, "借前校验通过？", fs=13))
    # 校验失败分支
    b.append(box(8, 276, 176, 72, "提示失败原因\n停借 / 超上限 / 副本已借出", fs=12.5, fill="#fdeeee"))
    b.append(line([(L - 107, 312), (184, 312)]))
    b.append(label(196, 304, "否", fs=12))
    b.append(line([(96, 276), (96, 170), (L - LW / 2, 170)], arrow=True))
    # 通过分支
    b.append(label(L + 22, 368, "是", fs=12))
    b.append(line([(L, 350), (L, 372)]))
    b.append(box(L - LW / 2, 372, LW, 44, "生成借阅记录\n应还时间 = 借出时刻 + 10 分钟", fs=12.5, fill="#f4faf4"))
    b.append(line([(L, 416), (L, 436)]))
    b.append(box(L - LW / 2, 436, LW, 40, "副本状态置为「已借出」", fs=13))
    b.append(line([(L, 476), (L, 490)]))
    b.append(box(L - LW / 2, 490, LW, 40, "写入借阅成功站内通知", fs=13))
    b.append(line([(L, 530), (L, 544)]))
    b.append(diamond(L, 582, 220, 76, "是否在应还时间前归还？", fs=12.5))
    # 逾期分支 → 右列（与菱形同高，逐级向下）
    b.append(line([(L + 110, 582), (R - RW / 2, 582)]))
    b.append(label(400, 572, "否（逾期）", fs=12))
    b.append(box(R - RW / 2, 560, RW, 44, "标记逾期，按分钟累计罚款", fs=12.5, fill="#fdf6ec"))
    b.append(box(R - RW / 2, 620, RW, 40, "读者状态置为停借", fs=13, fill="#fdf6ec"))
    b.append(box(R - RW / 2, 676, RW, 40, "在线缴纳罚款", fs=13, fill="#fdf6ec"))
    b.append(box(R - RW / 2, 732, RW, 40, "缴清后恢复借阅资格", fs=13, fill="#fdf6ec"))
    b.append(line([(R, 604), (R, 620)]))
    b.append(line([(R, 660), (R, 676)]))
    b.append(line([(R, 716), (R, 732)]))
    # 两条汇合到「归还图书」
    b.append(label(L + 26, 660, "是（未逾期）", fs=12))
    b.append(line([(L, 620), (L, 800)]))
    b.append(line([(R, 772), (R, 782), (600, 782), (600, 800)]))
    b.append(box(240, 800, 420, 44, "归还图书（读者自助归还 / 管理员代还）", fs=13.5, fill="#e8f0fa"))
    b.append(line([(450, 844), (450, 862)]))
    b.append(box(300, 862, 300, 40, "副本状态回「在架」，借阅置为已归还", fs=12.5))
    b.append(line([(450, 902), (450, 920)]))
    b.append(rbox(380, 920, 140, 40, "结束", fs=14, fill="#e8f0fa"))
    save(OUT, "fig2-1", "\n".join(b), W, H)


def fig_login_flow():
    W, H = 860, 800
    b = []
    L, LW = 290, 250
    R, RW = 660, 210
    b.append(rbox(L - 70, 24, 140, 40, "开始", fs=14, fill="#e8f0fa"))
    b.append(line([(L, 64), (L, 84)]))
    b.append(box(L - LW / 2, 84, LW, 44, "输入登录账号与密码", fs=13.5))
    b.append(line([(L, 128), (L, 146)]))
    b.append(diamond(L, 184, 200, 74, "前端非空校验通过？", fs=12.5))
    b.append(box(R - RW / 2, 150, RW, 68, "提示「请输入账号和密码」", fs=12.5, fill="#fdeeee"))
    b.append(line([(L + 100, 184), (R - RW / 2, 184)]))
    b.append(label(508, 174, "否", fs=12))
    b.append(line([(R, 150), (R, 106), (L + LW / 2, 106)]))
    b.append(label(L + 40, 268, "是", fs=12))
    b.append(line([(L, 222), (L, 244)]))
    b.append(box(L - LW / 2, 244, LW, 44, "POST /api/auth/login", fs=13))
    b.append(line([(L, 288), (L, 306)]))
    b.append(diamond(L, 344, 210, 74, "账号是否存在？", fs=12.5))
    b.append(box(R - RW / 2, 310, RW, 68, "返回 401\n「账号或密码错误」", fs=12.5, fill="#fdeeee"))
    b.append(line([(L + 105, 344), (R - RW / 2, 344)]))
    b.append(label(508, 334, "否", fs=12))
    b.append(label(L + 24, 428, "是", fs=12))
    b.append(line([(L, 382), (L, 404)]))
    b.append(diamond(L, 442, 210, 74, "BCrypt 密码校验通过？", fs=12))
    b.append(box(R - RW / 2, 408, RW, 68, "返回 401\n「账号或密码错误」", fs=12.5, fill="#fdeeee"))
    b.append(line([(L + 105, 442), (R - RW / 2, 442)]))
    b.append(label(508, 432, "否", fs=12))
    b.append(label(L + 24, 526, "是", fs=12))
    b.append(line([(L, 480), (L, 502)]))
    b.append(box(L - LW / 2, 502, LW, 48, "创建服务端会话\n写入 Redis（30 分钟空闲过期）", fs=12.5, fill="#f4faf4"))
    b.append(line([(L, 550), (L, 568)]))
    b.append(box(L - LW / 2, 568, LW, 44, "写入 SecurityContext，返回角色", fs=13))
    b.append(line([(L, 612), (L, 630)]))
    b.append(diamond(L, 668, 210, 74, "角色为 ADMIN？", fs=12.5))
    b.append(line([(L, 706), (L, 726)]))
    b.append(label(L - 22, 722, "否", fs=12))
    b.append(box(L - 120, 726, 240, 44, "进入读者后台 /reader", fs=13, fill="#e8f0fa"))
    b.append(line([(L + 105, 668), (R - RW / 2, 668)]))
    b.append(label(540, 658, "是", fs=12))
    b.append(box(R - RW / 2, 646, RW, 44, "进入管理后台 /admin", fs=13, fill="#e8f0fa"))
    save(OUT, "fig4-1", "\n".join(b), W, H)


def fig_overdue_flow():
    W, H = 880, 900
    b = []
    C, CW = 300, 300
    R, RW = 690, 230
    b.append(rbox(C - 90, 22, 180, 40, "定时任务触发（每 30 秒）", fs=13, fill="#e8f0fa"))
    b.append(line([(C, 62), (C, 80)]))
    b.append(box(C - CW / 2, 80, CW, 46, "查询 status ∈ {ACTIVE, OVERDUE}\n且 due_date < 当前时间的借阅记录", fs=12.5))
    b.append(line([(C, 126), (C, 146)]))
    b.append(box(C - CW / 2, 146, CW, 40, "逐条遍历借阅记录", fs=13))
    b.append(line([(C, 186), (C, 204)]))
    b.append(diamond(C, 242, 220, 74, "当前状态为 ACTIVE？", fs=12))
    b.append(box(R - RW / 2, 208, RW, 68, "将借阅状态置为 OVERDUE", fs=12.5, fill="#fdf6ec"))
    b.append(line([(C + 110, 242), (R - RW / 2, 242)]))
    b.append(label(530, 232, "是", fs=12))
    b.append(line([(R, 276), (R, 300), (C + 60, 300), (C + 60, 320)], arrow=True))
    b.append(line([(C, 279), (C, 306)]))
    b.append(label(C + 24, 300, "否", fs=12))
    b.append(box(C - CW / 2, 320, CW, 46, "计算逾期分钟数\n不足 1 分钟按 1 分钟，封顶 1440 分钟", fs=12.5))
    b.append(line([(C, 366), (C, 384)]))
    b.append(box(C - CW / 2, 384, CW, 44, "罚款金额 = 0.10 元/分钟 × 逾期分钟数\n四舍五入保留 2 位小数", fs=12.5))
    b.append(line([(C, 428), (C, 446)]))
    b.append(diamond(C, 484, 220, 74, "该借阅已有罚单？", fs=12.5))
    b.append(box(R - RW / 2, 450, RW, 68, "若为 UNPAID 且金额增大\n则更新金额（同一罚单不重复建）", fs=12, fill="#fdf6ec"))
    b.append(line([(C + 110, 484), (R - RW / 2, 484)]))
    b.append(label(530, 474, "是", fs=12))
    b.append(label(C + 24, 570, "否", fs=12))
    b.append(line([(C, 521), (C, 546)]))
    b.append(box(C - CW / 2, 546, CW, 62, "新建 UNPAID 罚单\n读者状态置为 RESTRICTED\n写入逾期通知", fs=12.5, fill="#fdeeee"))
    b.append(line([(C, 608), (C, 628)]))
    b.append(box(C - CW / 2, 628, CW, 40, "逾期结算完成", fs=13, fill="#f2f6f9"))
    # 第二阶段：到期提醒
    b.append(line([(C, 668), (C, 690)], dash="6,4"))
    b.append(box(150, 690, 500, 34, "② 到期提醒：查询 ACTIVE 且未提醒、due_date ≤ now + 5 分钟的借阅", fs=12.5, fill="#f4faf4"))
    b.append(line([(400, 724), (400, 744)]))
    b.append(box(150, 744, 500, 40, "写入 REMINDER 类型站内消息（含剩余分钟数）", fs=12.5, fill="#f4faf4"))
    b.append(line([(400, 784), (400, 804)]))
    b.append(box(150, 804, 500, 40, "置 due_reminder_sent = true，保证只提醒一次", fs=12.5, fill="#f4faf4"))
    b.append(line([(400, 844), (400, 862)]))
    b.append(rbox(330, 862, 140, 36, "结束", fs=13, fill="#e8f0fa"))
    save(OUT, "fig4-3", "\n".join(b), W, H)


def fig_state():
    W, H = 1010, 380
    b = []
    y0, bh = 150, 66
    # 初始伪状态
    b.append(f'<circle cx="58" cy="{y0 + bh/2}" r="11" fill="#333"/>')
    b.append(line([(69, y0 + bh / 2), (150, y0 + bh / 2)]))
    b.append(box(150, y0, 170, bh, "在借 ACTIVE", fs=15, bold=True, fill="#e8f0fa"))
    b.append(line([(320, y0 + bh / 2), (430, y0 + bh / 2)]))
    b.append(box(430, y0, 190, bh, "逾期 OVERDUE", fs=15, bold=True, fill="#fdf6ec"))
    b.append(line([(620, y0 + bh / 2), (720, y0 + bh / 2)]))
    b.append(box(720, y0, 170, bh, "已归还 RETURNED", fs=15, bold=True, fill="#f0f2f5"))
    b.append(line([(890, y0 + bh / 2), (938, y0 + bh / 2)]))
    b.append(f'<circle cx="952" cy="{y0 + bh/2}" r="12" fill="#fff" stroke="#333" stroke-width="1.6"/><circle cx="952" cy="{y0 + bh/2}" r="6" fill="#333"/>')
    b.append(label(375, y0 - 12, "到期未还（30 秒轮询扫描）", fs=12.5))
    b.append(label(670, y0 - 12, "归还（先结算罚款）", fs=12.5))
    # ACTIVE → RETURNED 的未逾期归还（上方弧线）
    b.append(f'<path d="M 235,{y0} C 235,{y0-110} 805,{y0-110} 805,{y0}" fill="none" stroke="#333" stroke-width="1.4" marker-end="url(#a)"/>')
    b.append(label(520, y0 - 108, "归还（未逾期）", fs=12.5))
    # OVERDUE 自环
    b.append(f'<path d="M 495,{y0+bh} C 495,{y0+bh+80} 555,{y0+bh+80} 555,{y0+bh}" fill="none" stroke="#333" stroke-width="1.4" marker-end="url(#a)"/>')
    b.append(label(525, y0 + bh + 96, "每轮重算罚款金额（封顶 144 元）", fs=12.5))
    # 续借说明
    b.append(label(235, y0 + bh + 48, "续借 ≤1 次：due_date 顺延，重置提醒标记", fs=12, color="#555", bg=False))
    save(OUT, "fig4-5", "\n".join(b), W, H)


if __name__ == "__main__":
    fig_borrow_flow()
    fig_login_flow()
    fig_overdue_flow()
    fig_state()


def fig_borrow_system():
    """自助借阅的系统处理流程：五步校验链 + 乐观锁冲突分支。"""
    W, H = 860, 1000
    b = []
    C, CW = 300, 300
    R, RW = 700, 240
    b.append(rbox(C - 70, 24, 140, 38, "开始", fs=13.5, fill="#e8f0fa"))
    b.append(line([(C, 62), (C, 80)]))
    b.append(box(C - CW / 2, 80, CW, 42, "接收借阅申请（副本编号 / 条形码）", fs=13))
    b.append(line([(C, 122), (C, 124)]))

    checks = [
        ("读者状态为「正常」？", "400  读者停借，不可借阅"),
        ("读者无未缴罚款？", "400  请先缴纳罚款"),
        ("在借数量未达上限？", "400  超出可借上限（5 / 10 本）"),
        ("副本状态为「在库」？", "409  副本已被借出"),
        ("所属书目未下架？", "409  图书已下架"),
    ]
    ys = [160, 260, 360, 460, 560]
    for (q, fail), cy in zip(checks, ys):
        b.append(diamond(C, cy, 250, 72, q, fs=12.5))
        b.append(line([(C + 125, cy), (R - RW / 2, cy)]))
        b.append(label(C + 152, cy - 10, "否", fs=11.5))
        b.append(box(R - RW / 2, cy - 24, RW, 48, fail, fs=11.5, fill="#fdeeee"))
        b.append(line([(C, cy + 36), (C, cy + 64)], arrow=(cy == ys[-1])))
    b.append(label(C + 22, 628, "是", fs=11.5))

    b.append(box(C - CW / 2, 62 + 554, CW, 46, "写入借阅记录\n应还时间 = 借出时刻 + 10 分钟", fs=12.5, fill="#f4faf4"))
    y = 62 + 554 + 46
    b.append(line([(C, y), (C, y + 24)]))
    y += 24
    b.append(box(C - CW / 2, y, CW, 44, "更新副本状态：在库 → 已借出\n（带 version 条件的乐观锁更新）", fs=12.5))
    y += 44
    b.append(line([(C, y), (C, y + 26)]))
    y += 26
    b.append(diamond(C, y + 36, 250, 74, "更新影响行数 > 0？", fs=12.5))
    b.append(line([(C + 125, y + 36), (R - RW / 2, y + 36)]))
    b.append(label(C + 152, y + 26, "否", fs=11.5))
    b.append(box(R - RW / 2, y + 12, RW, 48, "409  副本刚被占用，事务回滚", fs=11.5, fill="#fdeeee"))
    b.append(line([(C, y + 73), (C, y + 100)]))
    b.append(label(C + 22, y + 92, "是", fs=11.5))
    y += 100
    b.append(box(C - CW / 2, y, CW, 40, "写入借阅成功站内通知", fs=13, fill="#f4faf4"))
    y += 40
    b.append(line([(C, y), (C, y + 22)]))
    y += 22
    b.append(rbox(C - 80, y, 160, 38, "返回借阅详情，结束", fs=12.5, fill="#e8f0fa"))
    save(OUT, "fig4-2", "\n".join(b), W, y + 38 + 20)

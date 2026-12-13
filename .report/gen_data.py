# -*- coding: utf-8 -*-
"""数据类插图：全局 E-R 图、核心类图。"""
import os
from svgkit import box, line, label, save, FONT, esc

OUT = os.path.dirname(os.path.abspath(__file__))


def table(x, y, w, title, cn, attrs, hdr_h=30, rh=19, fs=12):
    """E-R 实体：标题栏 + 属性行"""
    h = hdr_h + len(attrs) * rh + 8
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#ffffff" stroke="#333" stroke-width="1.4"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{hdr_h}" rx="4" fill="#e2ecf7" stroke="#333" stroke-width="1.4"/>',
         f'<rect x="{x}" y="{y+hdr_h-4}" width="{w}" height="4" fill="#e2ecf7"/>',
         f'<text x="{x+w/2}" y="{y+20}" font-family="{FONT}" font-size="13.5" font-weight="bold" fill="#1a1a1a" text-anchor="middle">{esc(title)}　{esc(cn)}</text>']
    for i, a in enumerate(attrs):
        yy = y + hdr_h + 14 + i * rh
        under = ' text-decoration="underline"' if a.startswith("PK") else ""
        s.append(f'<text x="{x+12}" y="{yy}" font-family="{FONT}" font-size="{fs}" fill="#1a1a1a"{under}>{esc(a)}</text>')
    return "\n".join(s), h


def uml(x, y, w, name, cn, attrs, meths, fs=11.5, rh=17):
    hdr = 46 if cn else 32
    h = hdr + len(attrs) * rh + 8 + (len(meths) * rh + 6 if meths else 0) + 4
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#ffffff" stroke="#333" stroke-width="1.4"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{hdr}" rx="3" fill="#e2ecf7" stroke="#333" stroke-width="1.4"/>',
         f'<rect x="{x}" y="{y+hdr-4}" width="{w}" height="4" fill="#e2ecf7"/>']
    if cn:
        s.append(f'<text x="{x+w/2}" y="{y+19}" font-family="{FONT}" font-size="12" fill="#4a5560" text-anchor="middle">{esc(cn)}</text>')
        s.append(f'<text x="{x+w/2}" y="{y+38}" font-family="{FONT}" font-size="13.5" font-weight="bold" fill="#1a1a1a" text-anchor="middle">{esc(name)}</text>')
    else:
        s.append(f'<text x="{x+w/2}" y="{y+22}" font-family="{FONT}" font-size="13.5" font-weight="bold" fill="#1a1a1a" text-anchor="middle">{esc(name)}</text>')
    yy = y + hdr + 15
    for a in attrs:
        s.append(f'<text x="{x+10}" y="{yy}" font-family="{FONT}" font-size="{fs}" fill="#1a1a1a">{esc(a)}</text>')
        yy += rh
    if meths:
        yy += 4
        s.append(f'<line x1="{x}" y1="{yy-12}" x2="{x+w}" y2="{yy-12}" stroke="#999" stroke-width="1"/>')
        for m in meths:
            s.append(f'<text x="{x+10}" y="{yy}" font-family="{FONT}" font-size="{fs}" fill="#1a1a1a">{esc(m)}</text>')
            yy += rh
    return "\n".join(s), h


def fig_er():
    W, H = 920, 600
    b = []
    reader, hr = table(20, 40, 212, "reader", "读者",
                       ["PK id", "account", "password_hash", "name", "role", "type", "student_no", "status"])
    loan, hl = table(340, 40, 250, "loan", "借阅记录",
                     ["PK id", "FK copy_id", "FK reader_id", "borrowed_at", "due_date", "returned_at", "renewed_count", "due_reminder_sent", "status"])
    copy, hc = table(660, 40, 240, "book_copy", "馆藏副本",
                     ["PK id", "FK book_id", "barcode", "location", "status", "version"])
    pen, hp = table(340, 372, 250, "penalty", "罚款账单",
                    ["PK id", "FK loan_id", "FK reader_id", "amount", "status", "created_at", "paid_at"])
    book, hb = table(660, 340, 240, "book", "书目",
                     ["PK id", "isbn", "title", "author", "publisher", "category", "price", "status"])
    b += [reader, loan, copy, pen, book]
    # reader 1:N loan
    b.append(line([(232, 130), (340, 130)], arrow=False))
    b.append(label(286, 120, "1 : N", fs=12))
    b.append(label(286, 152, "借阅", fs=12))
    # loan N:1 book_copy
    b.append(line([(590, 130), (660, 130)], arrow=False))
    b.append(label(625, 120, "N : 1", fs=12))
    # book_copy N:1 book
    b.append(line([(780, 40 + hc), (780, 340)], arrow=False))
    b.append(label(812, 258, "N : 1", fs=12))
    # reader 1:N penalty
    b.append(line([(120, 40 + hr), (120, 400), (340, 400)], arrow=False))
    b.append(label(150, 392, "1 : N", fs=12, anchor="start"))
    # loan 1:0..1 penalty
    b.append(line([(430, 40 + hl), (368, 372)]))
    b.append(label(352, 330, "1 : 0..1", fs=12, anchor="end"))
    b.append(label(346, 356, "逾期产生", fs=12, anchor="end"))
    save(OUT, "fig3-2", "\n".join(b), W, H)


def fig_class():
    W, H = 1000, 740
    b = []
    rd, hrd = uml(20, 40, 230, "Reader", "读者实体",
                  ["- id : Long", "- account : String", "- passwordHash : String", "- name : String", "- role : UserRole",
                   "- type : ReaderType", "- status : ReaderStatus"],
                  ["+ isRestricted() : boolean", "+ canBorrow(limit) : boolean"])
    ln, hln = uml(360, 40, 260, "Loan", "借阅实体",
                  ["- id : Long", "- copyId : Long", "- readerId : Long", "- borrowedAt : LocalDateTime",
                   "- dueDate : LocalDateTime", "- returnedAt : LocalDateTime", "- renewedCount : int",
                   "- dueReminderSent : boolean", "- status : LoanStatus"],
                  ["+ isOverdue(now) : boolean", "+ minutesLeft(now) : long"])
    cp, hcp = uml(700, 40, 250, "BookCopy", "馆藏副本实体",
                  ["- id : Long", "- bookId : Long", "- barcode : String", "- location : String",
                   "- status : CopyStatus", "- version : Long"],
                  ["+ isAvailable() : boolean"])
    b += [rd, ln, cp]
    pn, hpn = uml(20, 392, 230, "Penalty", "罚款实体",
                  ["- id : Long", "- loanId : Long", "- readerId : Long", "- amount : BigDecimal", "- status : PenaltyStatus"],
                  ["+ isUnpaid() : boolean"])
    bk, hbk = uml(700, 392, 250, "Book", "书目实体",
                  ["- id : Long", "- isbn : String", "- title : String", "- author : String",
                   "- category : String", "- price : BigDecimal", "- status : BookStatus"],
                  ["+ isActive() : boolean"])
    pol, hpol = uml(360, 420, 260, "CirculationPolicy", "借阅规则引擎",
                    ["- loanMinutes : int", "- finePerMinute : BigDecimal", "- reminderMinutes : int", "- maxFineMinutes : int"],
                    ["+ maxBorrowCount(t) : int", "+ loanMinutes(t) : int", "+ maxFineAmount() : BigDecimal"])
    b += [pn, bk, pol]
    # 关联
    b.append(line([(250, 120), (360, 120)], arrow=False))
    b.append(label(305, 110, "1 : N", fs=12))
    b.append(label(305, 142, "借阅", fs=12))
    b.append(line([(620, 120), (700, 120)], arrow=False))
    b.append(label(660, 110, "N : 1", fs=12))
    b.append(label(660, 142, "借出", fs=12))
    b.append(line([(825, 40 + hcp), (825, 392)], arrow=False))
    b.append(label(852, 300, "N : 1", fs=12))
    b.append(line([(135, 40 + hrd), (135, 392)], arrow=False))
    b.append(label(162, 300, "1 : N", fs=12))
    b.append(line([(360, 40 + hln), (272, 392)]))
    b.append(label(268, 340, "1 : 0..1", fs=12, anchor="end"))
    b.append(line([(490, 40 + hln), (490, 420)], arrow=True, dash="6,4", color="#666"))
    b.append(label(548, 352, "«use»", fs=11.5, color="#555"))
    save(OUT, "fig4-4", "\n".join(b), W, H)


if __name__ == "__main__":
    fig_er()
    fig_class()

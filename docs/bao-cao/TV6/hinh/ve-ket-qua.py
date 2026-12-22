"""Render test summaries from the distributed text logs and F4 JSON."""

import json
import os
from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "minh-chung"
RESULTS = ROOT / "thi-nghiem/ket-qua"


def windows_font(name, size):
    candidate = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / name
    return ImageFont.truetype(str(candidate) if candidate.exists() else name, size)


def render(filename, title, source, lines):
    body = windows_font("consola.ttf", 24)
    heading = windows_font("segoeuib.ttf", 37)
    meta = windows_font("segoeui.ttf", 20)
    image = Image.new("RGB", (1440, 900), "#f4f7fa")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((70, 67, 1370, 833), 22, fill="white", outline="#cbd7e1", width=2)
    draw.text((115, 112), title, font=heading, fill="#182e48")
    draw.text((116, 170), source, font=meta, fill="#526783")
    draw.rounded_rectangle((113, 235, 1327, 762), 14, fill="#152236")
    display = [part for line in lines for part in (wrap(line, width=80, replace_whitespace=False) or [""])]
    for i, line in enumerate(display):
        draw.text((149, 275 + i * 37), line, font=body, fill="#eaf3ff")
    draw.text((116, 790), "SCW · TV6 · Minh chứng tổng hợp từ dữ liệu đã lưu", font=meta, fill="#526783")
    image.save(EVIDENCE / "anh" / filename)


def rows_from_log(filename):
    data = (EVIDENCE / "log" / filename).read_bytes()
    encoding = "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return data.decode(encoding).splitlines()


def f4_lines():
    def sample(name):
        return json.loads((RESULTS / f"tv6-2026-12-05-{name}.json").read_text(encoding="utf-8"))

    baseline, outage = sample("baseline"), sample("outage")
    lines = ["Lượt                  E2E     Mốc nhận   Hợp đồng mất   DLQ tăng", ""]
    for label, entry in (("Đối chứng", baseline), ("Dừng Execution", outage)):
        count = len(entry["importedMilestones"])
        expected = len(entry["expectedMilestones"])
        lines.append(f"{label:22}{entry['e2ePassed']}/10    {count}/{expected}        "
                     f"{entry['missingContracts']}              {entry['newDeadLetters']}")
    lines.extend([
        "", f"Trạng thái hợp đồng khi dừng Execution  {outage['contractState']}",
        f"Số tin chờ trong queue                 {outage['queuedWhileStopped']}",
        f"Thời gian phục hồi                     {outage['recoveryMs']:,} ms".replace(",", "."),
        f"Số lần xử lý gói lỗi                   {outage['invalidEventAttempts']}",
        f"UUID tin lỗi  {outage['invalidEventId']}",
    ])
    return lines


if __name__ == "__main__":
    audit_lines = [line for line in rows_from_log("audit-recheck-2026-12-09.log")
                   if line.startswith(("ℹ tests ", "ℹ pass ", "ℹ fail ", "ℹ skipped ", "service smoke passed"))]
    section_labels = iter(("Chassis và script", "Service Audit"))
    audit_summary = []
    for line in audit_lines:
        if line.startswith("ℹ tests "):
            audit_summary.append(next(section_labels))
        audit_summary.append(line.removeprefix("ℹ "))
    web_lines = [line for line in rows_from_log("web-recheck-2026-12-09.log")
                 if line.lstrip().startswith(("Test Files ", "Tests ", "Statements", "Branches", "Functions", "Lines "))]
    render("MS-5-1-test-audit.png", "Kiểm thử backend Audit",
           "09/12/2026 · Audit 4effb1c · Tóm tắt log chạy lại pnpm test",
           audit_summary)
    render("LT-e-3-test-va-do-phu-audit.png", "Kiểm thử và độ phủ Web Audit",
           "09/12/2026 · Web 545b0af · Tóm tắt log Vitest và V8",
           web_lines)
    render("MS-5-2-ket-qua-f4.png", "F4 · Dừng Execution trước chữ ký cuối",
           "05/12/2026 · Stack tv6-final · Đối chiếu hai tệp JSON nghiệm thu",
           f4_lines())

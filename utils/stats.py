"""Formatting helpers for user and admin statistics in Uzbek."""

import html
from django.utils import timezone

from utils.db_api.queries import AdminStatsDTO, UserStatsDTO


def format_user_stats(stats: UserStatsDTO) -> str:
    """Render user accuracy, per-topic breakdown, and last 5 attempts."""
    if stats.total_attempts == 0:
        return (
            "📊 <b>Mening statistikam</b>\n\n"
            "Siz hali birorta ham masala yechmagansiz.\n"
            "Mashq yoki test rejimini tanlab boshlang!"
        )

    accuracy = (stats.correct_count / stats.total_attempts) * 100
    lines: list[str] = [
        "📊 <b>Mening statistikam</b>",
        "",
        f"• Jami urinishlar: <b>{stats.total_attempts}</b>",
        f"• To'g'ri javoblar: <b>{stats.correct_count}</b>",
        f"• Umumiy aniqlik: <b>{accuracy:.1f}%</b>",
    ]

    if stats.topic_stats:
        lines.append("")
        lines.append("📚 <b>Mavzular bo'yicha aniqlik:</b>")
        for ts in stats.topic_stats:
            t_acc = (ts.correct / ts.total) * 100 if ts.total else 0.0
            lines.append(
                f"  • {html.escape(ts.topic_name)}: {ts.correct}/{ts.total} ({t_acc:.1f}%)"
            )

    if stats.recent_attempts:
        lines.append("")
        lines.append("🕒 <b>Oxirgi 5 ta urinish:</b>")
        for item in stats.recent_attempts:
            icon = "✅" if item.is_correct else "❌"
            snippet = item.problem_text.replace("\n", " ").strip()
            if len(snippet) > 45:
                snippet = snippet[:42] + "..."
            local_dt = timezone.localtime(item.created_at)
            date_str = local_dt.strftime("%d.%m %H:%M")
            lines.append(
                f"  {icon} <i>{html.escape(snippet)}</i>\n"
                f"     Javob: <code>{html.escape(item.given_answer)}</code> | {date_str}"
            )

    return "\n".join(lines)


def format_admin_stats(stats: AdminStatsDTO) -> str:
    """Render bot-wide statistics for admins in Uzbek."""
    return (
        "🛠 <b>Admin statistikasi</b>\n\n"
        f"• Jami foydalanuvchilar: <b>{stats.total_users}</b>\n"
        f"• Jami urinishlar: <b>{stats.total_attempts}</b>\n"
        f"• Oxirgi 7 kundagi faol foydalanuvchilar: <b>{stats.active_users_7d}</b>"
    )

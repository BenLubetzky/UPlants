package com.uplants.interactions.service

import com.uplants.interactions.models.DayCount
import java.time.LocalDate
import java.time.OffsetDateTime
import java.time.ZoneOffset

/** Statistics math for the author's dashboard, with no I/O, so it's easy to unit test. */

/** How many ratings gave 0, 1, ... 5 stars. */
fun ratingHistogram(stars: List<Int>): List<Int> {
    val counts = IntArray(6)
    stars.filter { it in 0..5 }.forEach { counts[it]++ }
    return counts.toList()
}

/** Views per day (UTC) for the last [days] days, oldest first, including days with 0. */
fun viewsByDay(viewedAt: List<String>, today: LocalDate, days: Int = STATS_DAYS): List<DayCount> {
    val perDay = viewedAt
        .mapNotNull { runCatching { OffsetDateTime.parse(it).withOffsetSameInstant(ZoneOffset.UTC).toLocalDate() }.getOrNull() }
        .groupingBy { it }
        .eachCount()
    return (days - 1 downTo 0).map { back ->
        val day = today.minusDays(back.toLong())
        DayCount(day.toString(), perDay[day] ?: 0)
    }
}

const val STATS_DAYS = 30

/** Same viewer within this window counts as one view. */
const val VIEW_DEDUP_MINUTES = 30L

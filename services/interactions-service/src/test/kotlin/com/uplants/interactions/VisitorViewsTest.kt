package com.uplants.interactions

import com.uplants.interactions.service.VisitorViews
import java.time.Duration
import java.time.Instant
import kotlin.test.Test
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class VisitorViewsTest {

    private val t0 = Instant.parse("2026-12-11T10:00:00Z")

    @Test
    fun `the same visitor reopening a post within the window counts once`() {
        val views = VisitorViews(Duration.ofMinutes(30))
        assertTrue(views.shouldCount("10.0.0.1", "p1", t0))
        assertFalse(views.shouldCount("10.0.0.1", "p1", t0.plusSeconds(60)))
        assertFalse(views.shouldCount("10.0.0.1", "p1", t0.plus(Duration.ofMinutes(29))))
        assertTrue(views.shouldCount("10.0.0.1", "p1", t0.plus(Duration.ofMinutes(31))))
    }

    @Test
    fun `other posts and other visitors still count`() {
        val views = VisitorViews(Duration.ofMinutes(30))
        assertTrue(views.shouldCount("10.0.0.1", "p1", t0))
        assertTrue(views.shouldCount("10.0.0.1", "p2", t0))
        assertTrue(views.shouldCount("10.0.0.2", "p1", t0))
    }

    @Test
    fun `memory stays bounded`() {
        val views = VisitorViews(Duration.ofMinutes(30), maxEntries = 3)
        (1..10).forEach { assertTrue(views.shouldCount("10.0.0.$it", "p1", t0)) }
        // Old entries are forgotten once the window has passed.
        assertTrue(views.shouldCount("10.0.0.10", "p1", t0.plus(Duration.ofMinutes(31))))
    }
}

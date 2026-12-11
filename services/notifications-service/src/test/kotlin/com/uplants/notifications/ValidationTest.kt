package com.uplants.notifications

import com.uplants.notifications.service.Checked
import com.uplants.notifications.service.NotificationQuery
import com.uplants.notifications.service.parseNotificationId
import com.uplants.notifications.service.parseQuery
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertIs
import kotlin.test.assertNull

class ValidationTest {

    @Test
    fun `query has sensible defaults`() {
        assertEquals(NotificationQuery(20, 0, unreadOnly = false, afterId = null), assertIs<Checked.Valid<NotificationQuery>>(parseQuery(null, null, null, null)).value)
        assertEquals(NotificationQuery(5, 10, unreadOnly = true, afterId = 42), assertIs<Checked.Valid<NotificationQuery>>(parseQuery("5", "10", "TRUE", "42")).value)
    }

    @Test
    fun `query values are checked`() {
        assertIs<Checked.Invalid>(parseQuery("0", null, null, null))
        assertIs<Checked.Invalid>(parseQuery("51", null, null, null))
        assertIs<Checked.Invalid>(parseQuery(null, "-1", null, null))
        assertIs<Checked.Invalid>(parseQuery(null, null, "yes", null))
        assertIs<Checked.Invalid>(parseQuery(null, null, null, "-3"))
    }

    @Test
    fun `notification ids are positive numbers`() {
        assertEquals(7L, parseNotificationId("7"))
        assertNull(parseNotificationId("0"))
        assertNull(parseNotificationId("abc"))
        assertNull(parseNotificationId(null))
    }
}

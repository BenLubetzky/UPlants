package com.uplants.app.data.notifications

import com.uplants.app.data.model.NotificationItem
import com.uplants.app.data.model.NotificationMessage
import com.uplants.app.data.model.NotificationPost
import com.uplants.app.data.model.UserSummary
import org.junit.Assert.assertEquals
import org.junit.Test

class NotificationTextTest {

    private val ana = UserSummary("u1", "ana.monstera", "Ana Ribeiro")
    private val rui = UserSummary("u2", "rui.horta")
    private val post = NotificationPost("p1", "New leaf", "photo")

    private fun item(id: Long, type: String, actor: UserSummary? = ana, post: NotificationPost? = null, body: String? = null) =
        NotificationItem(id, type, isRead = false, createdAt = "2026-12-11T10:00:00Z", actor = actor, post = post,
            message = body?.let { NotificationMessage("m$id", it) })

    @Test
    fun `texts name who did what`() {
        assertEquals("Ana Ribeiro liked your post", headline(item(1, "like", post = post)))
        assertEquals("New leaf", detail(item(1, "like", post = post)))
        assertEquals("rui.horta started following you", headline(item(2, "follow", actor = rui)))
        assertEquals("@rui.horta", detail(item(2, "follow", actor = rui)))
        assertEquals("Someone commented on your post", headline(item(3, "comment", actor = null, post = post)))
        assertEquals("New leaf · look!", detail(item(4, "share", post = post, body = "look!")))
    }

    @Test
    fun `each kind opens the right screen`() {
        assertEquals(DeepLink.Post("p1"), deepLink(item(1, "new_post", post = post)))
        assertEquals(DeepLink.Profile("u2"), deepLink(item(2, "follow", actor = rui)))
        assertEquals(DeepLink.Chat("u1", "Ana Ribeiro"), deepLink(item(3, "message", body = "hi")))
        assertEquals(DeepLink.Chat("u1", "Ana Ribeiro"), deepLink(item(4, "share", post = post)))
        assertEquals(null, deepLink(item(5, "follow", actor = null)))
    }

    @Test
    fun `messages from one person collapse and the total is capped`() {
        val items = listOf(
            item(10, "message", body = "third"),
            item(9, "message", body = "second"),
            item(8, "message", actor = rui, body = "hello"),
        ) + (1L..7L).map { item(it, "like", post = post) }
        val shown = toAppNotifications(items)
        assertEquals(MAX_SHOWN, shown.size)
        assertEquals("third", shown[0].text)
        assertEquals("hello", shown[1].text)
    }
}

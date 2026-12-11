package com.uplants.app.ui.notifications

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.uplants.app.appContainer
import com.uplants.app.data.model.NotificationItem
import com.uplants.app.data.notifications.NotificationsRepository
import com.uplants.app.ui.common.PagedState
import com.uplants.app.ui.common.Paginator
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

/** Notifications screen (requirement 21): everything notifications-service has for you, newest first. */
class NotificationsViewModel(private val notifications: NotificationsRepository) : ViewModel() {

    private val pager = Paginator<NotificationItem>(viewModelScope, key = { it.id }) { offset, limit ->
        notifications.page(limit, offset)
    }
    val uiState: StateFlow<PagedState<NotificationItem>> = pager.state

    init {
        pager.reload()
    }

    fun reload() = pager.reload()

    fun loadMore() = pager.loadMore()

    /** Tapped: mark it read (the screen then opens what it's about). */
    fun open(item: NotificationItem) {
        if (item.isRead) return
        markReadLocally { it.id == item.id }
        viewModelScope.launch { notifications.markRead(item.id) }
    }

    fun markAllRead() {
        markReadLocally { true }
        viewModelScope.launch { notifications.markAllRead() }
    }

    private fun markReadLocally(which: (NotificationItem) -> Boolean) =
        pager.updateItems { items -> items.map { if (which(it)) it.copy(isRead = true) else it } }

    companion object {
        val Factory = viewModelFactory { initializer { NotificationsViewModel(appContainer.notificationsRepository) } }
    }
}

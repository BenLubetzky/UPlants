package com.uplants.app.ui.notifications

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.DoneAll
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.uplants.app.R
import com.uplants.app.data.model.NotificationItem
import com.uplants.app.data.model.NotificationPost
import com.uplants.app.data.model.UserSummary
import com.uplants.app.data.notifications.DeepLink
import com.uplants.app.data.notifications.deepLink
import com.uplants.app.data.notifications.detail
import com.uplants.app.data.notifications.headline
import com.uplants.app.ui.common.EmptyBox
import com.uplants.app.ui.common.ErrorBox
import com.uplants.app.ui.common.LoadMoreWhenNearEnd
import com.uplants.app.ui.common.LoadingBox
import com.uplants.app.ui.common.PagedListFooter
import com.uplants.app.ui.common.PagedState
import com.uplants.app.ui.common.UserAvatar
import com.uplants.app.ui.common.relativeTime
import com.uplants.app.ui.theme.UPlantsTheme

/** The notifications list: opening one marks it as read and goes to what it is about. */
@Composable
fun NotificationsScreen(
    onBack: () -> Unit,
    onOpenLink: (DeepLink) -> Unit,
    viewModel: NotificationsViewModel = viewModel(factory = NotificationsViewModel.Factory),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    NotificationsContent(
        state = state,
        onBack = onBack,
        onOpen = { item ->
            viewModel.open(item)
            deepLink(item)?.let(onOpenLink)
        },
        onMarkAllRead = viewModel::markAllRead,
        onRetry = viewModel::reload,
        onLoadMore = viewModel::loadMore,
    )
}

/** Stateless notifications screen: unread ones are highlighted and have a dot; the top bar can mark all as read. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NotificationsContent(
    state: PagedState<NotificationItem>,
    onBack: () -> Unit,
    onOpen: (NotificationItem) -> Unit,
    onMarkAllRead: () -> Unit,
    onRetry: () -> Unit,
    onLoadMore: () -> Unit,
) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.notifications_title)) },
                navigationIcon = { IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Filled.ArrowBack, stringResource(R.string.back)) } },
                actions = {
                    if (state.items.any { !it.isRead }) {
                        IconButton(onClick = onMarkAllRead) { Icon(Icons.Filled.DoneAll, stringResource(R.string.notifications_mark_all_read)) }
                    }
                },
            )
        },
    ) { padding ->
        val modifier = Modifier.padding(padding)
        val error = state.error
        when {
            state.isLoading -> LoadingBox(modifier)
            error != null -> ErrorBox(error, onRetry, modifier)
            state.isEmpty -> EmptyBox(stringResource(R.string.notifications_empty), modifier)
            else -> {
                val listState = rememberLazyListState()
                LoadMoreWhenNearEnd(listState, onLoadMore)
                LazyColumn(modifier.fillMaxSize(), state = listState) {
                    items(state.items, key = { it.id }) { item ->
                        NotificationRow(item, onClick = { onOpen(item) })
                        HorizontalDivider()
                    }
                    item { PagedListFooter(state.isLoadingMore, state.loadMoreError, state.endReached, onLoadMore, endText = null) }
                }
            }
        }
    }
}

/** One notification: who did it, what, on which post or message, and when. */
@Composable
private fun NotificationRow(item: NotificationItem, onClick: () -> Unit) {
    val unread = !item.isRead
    Row(
        Modifier
            .fillMaxWidth()
            .background(if (unread) MaterialTheme.colorScheme.primaryContainer.copy(alpha = 0.35f) else MaterialTheme.colorScheme.surface)
            .clickable(onClick = onClick)
            .padding(horizontal = 16.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        UserAvatar(item.actor, size = 44.dp)
        Spacer(Modifier.width(12.dp))
        Column(Modifier.weight(1f)) {
            Text(
                headline(item),
                style = MaterialTheme.typography.bodyMedium,
                fontWeight = if (unread) FontWeight.SemiBold else null,
            )
            val detail = detail(item)
            if (detail.isNotBlank()) {
                Text(
                    detail,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            Text(relativeTime(item.createdAt), style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        if (unread) {
            Spacer(Modifier.width(8.dp))
            val unreadLabel = stringResource(R.string.notifications_unread)
            Box(
                Modifier
                    .size(10.dp)
                    .background(MaterialTheme.colorScheme.primary, CircleShape)
                    .semantics { contentDescription = unreadLabel },
            )
        }
    }
}

@Preview(showBackground = true)
@Composable
private fun NotificationsPreview() {
    val ana = UserSummary("u1", "ana.monstera", "Ana Ribeiro")
    val post = NotificationPost("p1", "New leaf on my monstera", "photo")
    UPlantsTheme {
        NotificationsContent(
            state = PagedState(
                items = listOf(
                    NotificationItem(3, "like", isRead = false, createdAt = "2026-12-11T10:00:00Z", actor = ana, post = post),
                    NotificationItem(2, "follow", isRead = false, createdAt = "2026-12-11T09:00:00Z", actor = ana),
                    NotificationItem(1, "comment", isRead = true, createdAt = "2026-12-10T09:00:00Z", actor = ana, post = post),
                ),
                endReached = true,
            ),
            onBack = {}, onOpen = {}, onMarkAllRead = {}, onRetry = {}, onLoadMore = {},
        )
    }
}

package com.maizehealth.assistant.presentation.assistant

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.Eco
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.foundation.background
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import com.maizehealth.assistant.ui.components.AiMessageBubble
import com.maizehealth.assistant.ui.components.FarmerMessageBubble
import com.maizehealth.assistant.ui.components.MaizeScreenBackground
import com.maizehealth.assistant.ui.components.TypingIndicatorBubble
import com.maizehealth.assistant.ui.theme.ChatInputBg
import com.maizehealth.assistant.ui.theme.MaizeGreen
import com.maizehealth.assistant.ui.theme.MaizeGreenDark
import com.maizehealth.assistant.ui.theme.MaizeGreenMuted
import com.maizehealth.assistant.ui.theme.TextOnGreen

private val quickPromptsEn = listOf(
    "What is Northern Leaf Blight?",
    "How do I treat maize rust?",
    "Best time to plant maize?",
    "Signs of healthy maize"
)

private val quickPromptsSw = listOf(
    "Ugonjwa wa majani ya kaskazini ni nini?",
    "Jinsi ya kutibu kutu ya mahindi?",
    "Wakati bora wa kupanda mahindi?",
    "Dalili za mahindi yenye afya"
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AiAssistantScreen(
    onBack: () -> Unit,
    viewModel: AiAssistantViewModel = hiltViewModel()
) {
    val uiState by viewModel.uiState.collectAsState()
    val listState = rememberLazyListState()
    val prompts = if (uiState.language == "sw") quickPromptsSw else quickPromptsEn

    LaunchedEffect(Unit) {
        viewModel.refreshWelcomeAfterScan()
    }

    LaunchedEffect(uiState.messages.size, uiState.isLoading) {
        val itemCount = uiState.messages.size + if (uiState.isLoading) 1 else 0
        if (itemCount > 0) {
            listState.animateScrollToItem(itemCount - 1)
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Box(
                            modifier = Modifier
                                .size(40.dp)
                                .clip(CircleShape)
                                .background(Brush.linearGradient(listOf(MaizeGreen, MaizeGreenDark))),
                            contentAlignment = Alignment.Center
                        ) {
                            Icon(Icons.Default.Eco, contentDescription = null, tint = TextOnGreen, modifier = Modifier.size(22.dp))
                        }
                        Spacer(modifier = Modifier.size(12.dp))
                        Column {
                            Text("Mahindai", color = TextOnGreen, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                            Text(
                                if (uiState.language == "sw") "Msaidizi wako wa kilimo" else "Your maize farming assistant",
                                color = TextOnGreen.copy(alpha = 0.75f),
                                style = MaterialTheme.typography.labelSmall
                            )
                        }
                    }
                },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back", tint = TextOnGreen)
                    }
                },
                actions = {
                    Row(modifier = Modifier.padding(end = 8.dp)) {
                        TextButtonLang("EN", uiState.language == "en") { viewModel.setLanguage("en") }
                        TextButtonLang("SW", uiState.language == "sw") { viewModel.setLanguage("sw") }
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaizeGreenDark)
            )
        }
    ) { padding ->
        MaizeScreenBackground(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .imePadding()
        ) {
            Column(modifier = Modifier.fillMaxSize()) {
                LazyColumn(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 12.dp),
                    state = listState,
                    verticalArrangement = Arrangement.spacedBy(14.dp)
                ) {
                    items(uiState.messages, key = { it.id }) { message ->
                        if (message.isFromUser) {
                            FarmerMessageBubble(message.content)
                        } else {
                            AiMessageBubble(message.content)
                        }
                    }
                    if (uiState.isLoading) {
                        item(key = "typing") {
                            TypingIndicatorBubble()
                        }
                    }
                }

                if (uiState.messages.size <= 1 && !uiState.isLoading) {
                    LazyRow(
                        modifier = Modifier.padding(horizontal = 16.dp, vertical = 4.dp),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        items(prompts) { prompt ->
                            Surface(
                                shape = RoundedCornerShape(20.dp),
                                color = MaterialTheme.colorScheme.surface,
                                shadowElevation = 2.dp,
                                modifier = Modifier.clickable { viewModel.sendPrompt(prompt) }
                            ) {
                                Text(
                                    prompt,
                                    modifier = Modifier.padding(horizontal = 14.dp, vertical = 8.dp),
                                    style = MaterialTheme.typography.labelMedium,
                                    color = MaizeGreenDark
                                )
                            }
                        }
                    }
                }

                Surface(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 12.dp, vertical = 10.dp)
                        .shadow(8.dp, RoundedCornerShape(28.dp), spotColor = MaizeGreen.copy(alpha = 0.1f)),
                    shape = RoundedCornerShape(28.dp),
                    color = MaterialTheme.colorScheme.surface,
                    tonalElevation = 2.dp
                ) {
                    Row(
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        OutlinedTextField(
                            value = uiState.inputText,
                            onValueChange = viewModel::onInputChange,
                            modifier = Modifier.weight(1f),
                            enabled = !uiState.isLoading,
                            placeholder = {
                                Text(
                                    if (uiState.language == "sw") "Uliza kuhusu mahindi yako…"
                                    else "Ask about your maize crop...",
                                    color = MaizeGreenDark.copy(alpha = 0.5f)
                                )
                            },
                            shape = RoundedCornerShape(24.dp),
                            colors = OutlinedTextFieldDefaults.colors(
                                focusedBorderColor = Color.Transparent,
                                unfocusedBorderColor = Color.Transparent,
                                focusedContainerColor = ChatInputBg,
                                unfocusedContainerColor = ChatInputBg.copy(alpha = 0.7f),
                                focusedTextColor = MaizeGreenDark,
                                unfocusedTextColor = MaizeGreenDark
                            ),
                            maxLines = 3
                        )
                        Spacer(modifier = Modifier.size(6.dp))
                        FloatingActionButton(
                            onClick = {
                                if (!uiState.isLoading) viewModel.sendMessage()
                            },
                            modifier = Modifier.size(48.dp),
                            containerColor = if (uiState.isLoading) MaizeGreen.copy(alpha = 0.45f) else MaizeGreen,
                            shape = CircleShape
                        ) {
                            Icon(
                                Icons.AutoMirrored.Filled.Send,
                                contentDescription = "Send",
                                tint = TextOnGreen,
                                modifier = Modifier.size(20.dp)
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun TextButtonLang(label: String, selected: Boolean, onClick: () -> Unit) {
    TextButton(onClick = onClick) {
        Text(
            label,
            color = if (selected) TextOnGreen else TextOnGreen.copy(alpha = 0.55f),
            modifier = Modifier
                .clip(CircleShape)
                .background(if (selected) MaizeGreen.copy(alpha = 0.35f) else Color.Transparent)
                .padding(horizontal = 10.dp, vertical = 4.dp)
        )
    }
}

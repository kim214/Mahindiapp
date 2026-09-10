package com.maizehealth.assistant.presentation.assistant

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.maizehealth.assistant.data.repository.MaizeRepository
import com.maizehealth.assistant.domain.model.ChatMessage
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class AiAssistantUiState(
    val messages: List<ChatMessage> = emptyList(),
    val inputText: String = "",
    val isLoading: Boolean = false,
    val language: String = "en",
)

@HiltViewModel
class AiAssistantViewModel @Inject constructor(
    private val repository: MaizeRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(AiAssistantUiState())
    val uiState: StateFlow<AiAssistantUiState> = _uiState.asStateFlow()

    init {
        setLanguage("en")
    }

    fun setLanguage(code: String) {
        val lang = if (code.lowercase() in listOf("sw", "kiswahili", "swahili")) "sw" else "en"
        _uiState.update {
            it.copy(
                language = lang,
                messages = listOf(welcomeMessage(lang)),
            )
        }
    }

    private fun welcomeMessage(lang: String): ChatMessage {
        val scan = repository.getLastScanResult()
        val content = if (scan != null && scan.diseaseName.isNotBlank()) {
            val pct = (scan.confidence * 100).toInt()
            if (lang == "sw") {
                "Habari! Mimi ni **Mahindai**, msaidizi wako wa kilimo cha mahindi. Uliza kuhusu magonjwa, wadudu, virutubisho, au jinsi ya kutumia programu."
            } else {
                "Hello! I'm **Mahindai**, your maize farming assistant. Ask about diseases, pests, nutrients, or how to use this app."
            }
        } else if (lang == "sw") {
            "Habari! Mimi ni **Mahindai**, msaidizi wako wa kilimo cha mahindi. Uliza kuhusu magonjwa, wadudu, virutubisho, au jinsi ya kutumia programu."
        } else {
            "Hello! I'm **Mahindai**, your maize farming assistant. Ask about diseases, pests, nutrients, or how to use this app."
        }
        return ChatMessage(
            id = "welcome",
            content = content,
            isFromUser = false,
            timestamp = "Now",
        )
    }

    fun refreshWelcomeAfterScan() {
        _uiState.update { it.copy(messages = listOf(welcomeMessage(it.language))) }
    }

    fun onInputChange(text: String) = _uiState.update { it.copy(inputText = text) }

    fun sendPrompt(text: String) {
        val trimmed = text.trim()
        if (trimmed.isEmpty()) return
        _uiState.update { it.copy(inputText = trimmed) }
        sendMessage()
    }

    fun sendMessage() {
        val text = _uiState.value.inputText.trim()
        if (text.isEmpty()) return

        val userMessage = ChatMessage(
            id = System.currentTimeMillis().toString(),
            content = text,
            isFromUser = true,
            timestamp = "Now"
        )

        _uiState.update {
            it.copy(messages = it.messages + userMessage, inputText = "", isLoading = true)
        }

        viewModelScope.launch {
            val response = repository.sendChatMessage(text, _uiState.value.language)
            _uiState.update {
                it.copy(messages = it.messages + response, isLoading = false)
            }
        }
    }
}

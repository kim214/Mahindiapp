package com.maizehealth.assistant.presentation.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.maizehealth.assistant.data.repository.MaizeRepository
import com.maizehealth.assistant.domain.model.FarmStatus
import com.maizehealth.assistant.domain.model.ScanHistoryItem
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class HomeUiState(
    val userName: String = "Nathan",
    val farmStatus: FarmStatus = FarmStatus(),
    val recentScans: List<ScanHistoryItem> = emptyList(),
    val isLoading: Boolean = true
)

@HiltViewModel
class HomeViewModel @Inject constructor(
    private val repository: MaizeRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(HomeUiState())
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()

    init {
        loadDashboard()
    }

    private fun loadDashboard() {
        viewModelScope.launch {
            val status = repository.getFarmStatus()
            val history = repository.getScanHistory()
            _uiState.update {
                it.copy(farmStatus = status, recentScans = history, isLoading = false)
            }
        }
    }
}

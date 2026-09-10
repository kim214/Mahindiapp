package com.maizehealth.assistant.presentation.scan

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.maizehealth.assistant.data.repository.MaizeRepository
import com.maizehealth.assistant.data.repository.ScanRejectedException
import com.maizehealth.assistant.domain.model.ScanResult
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class ScanUiState(
    val isAnalyzing: Boolean = false,
    val isComplete: Boolean = false,
    val analysisStep: Int = 0,
    val errorMessage: String? = null,
    val analysisSteps: List<String> = listOf(
        "Checking image...",
        "Detecting plant...",
        "Detecting disease...",
        "Detecting pests...",
        "Generating advice..."
    ),
    val scanResult: ScanResult? = null
)

@HiltViewModel
class ScanViewModel @Inject constructor(
    private val repository: MaizeRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(ScanUiState())
    val uiState: StateFlow<ScanUiState> = _uiState.asStateFlow()

    fun analyzeImage(imageBase64: String) {
        if (imageBase64.isBlank()) return
        viewModelScope.launch {
            _uiState.update {
                it.copy(isAnalyzing = true, isComplete = false, analysisStep = 0, errorMessage = null)
            }
            val steps = _uiState.value.analysisSteps.size
            repeat(steps) { step ->
                delay(400)
                _uiState.update { it.copy(analysisStep = step) }
            }
            try {
                val result = repository.analyzeScan(imageBase64 = imageBase64)
                _uiState.update {
                    it.copy(isAnalyzing = false, isComplete = true, scanResult = result, errorMessage = null)
                }
            } catch (e: ScanRejectedException) {
                _uiState.update {
                    it.copy(
                        isAnalyzing = false,
                        isComplete = false,
                        scanResult = null,
                        errorMessage = e.message ?: "This image does not look like a maize leaf.",
                    )
                }
            }
        }
    }

    /** @deprecated Use analyzeImage after camera capture */
    fun startScan() {
        viewModelScope.launch {
            _uiState.update { it.copy(isAnalyzing = true, analysisStep = 0) }
            val steps = _uiState.value.analysisSteps.size
            repeat(steps) { step ->
                delay(600)
                _uiState.update { it.copy(analysisStep = step) }
            }
            val result = repository.analyzeScan()
            _uiState.update { it.copy(isAnalyzing = false, isComplete = true, scanResult = result) }
        }
    }
}

@HiltViewModel
class ScanResultViewModel @Inject constructor(
    private val repository: MaizeRepository
) : ViewModel() {

    private val _scanResult = MutableStateFlow<ScanResult?>(repository.getLastScanResult())
    val scanResult: StateFlow<ScanResult?> = _scanResult.asStateFlow()

    init {
        if (_scanResult.value == null) {
            viewModelScope.launch {
                _scanResult.value = repository.analyzeScan()
            }
        }
    }
}

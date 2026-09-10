package com.maizehealth.assistant.presentation.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.maizehealth.assistant.data.repository.MaizeRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class AuthUiState(
    val name: String = "",
    val email: String = "",
    val phone: String = "",
    val password: String = "",
    val confirmPassword: String = "",
    val county: String = "",
    val farmSize: String = "",
    val farmerType: String = "",
    val language: String = "English",
    val isLoading: Boolean = false,
    val isLoggedIn: Boolean = false,
    val isRegistered: Boolean = false,
    val error: String? = null
)

@HiltViewModel
class AuthViewModel @Inject constructor(
    private val repository: MaizeRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(AuthUiState())
    val uiState: StateFlow<AuthUiState> = _uiState.asStateFlow()

    fun onNameChange(v: String) = _uiState.update { it.copy(name = v) }
    fun onEmailChange(v: String) = _uiState.update { it.copy(email = v) }
    fun onPhoneChange(v: String) = _uiState.update { it.copy(phone = v) }
    fun onPasswordChange(v: String) = _uiState.update { it.copy(password = v) }
    fun onConfirmPasswordChange(v: String) = _uiState.update { it.copy(confirmPassword = v) }
    fun onCountyChange(v: String) = _uiState.update { it.copy(county = v) }
    fun onFarmSizeChange(v: String) = _uiState.update { it.copy(farmSize = v) }
    fun onFarmerTypeChange(v: String) = _uiState.update { it.copy(farmerType = v) }
    fun onLanguageChange(v: String) = _uiState.update { it.copy(language = v) }

    fun login() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true) }
            repository.login(_uiState.value.email, _uiState.value.password)
            _uiState.update { it.copy(isLoading = false, isLoggedIn = true) }
        }
    }

    fun register() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true) }
            repository.register(_uiState.value.name, _uiState.value.email, _uiState.value.password)
            _uiState.update { it.copy(isLoading = false, isRegistered = true) }
        }
    }
}

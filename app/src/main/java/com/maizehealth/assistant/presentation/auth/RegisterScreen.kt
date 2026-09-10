package com.maizehealth.assistant.presentation.auth

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import com.maizehealth.assistant.ui.components.AuthScreenContainer
import com.maizehealth.assistant.ui.components.MaizeTextField
import com.maizehealth.assistant.ui.components.PrimaryButton
import com.maizehealth.assistant.ui.theme.MaizeGreen
import com.maizehealth.assistant.ui.theme.MaizeGreenDark
import com.maizehealth.assistant.ui.theme.TextOnGreen

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun RegisterScreen(
    onRegisterSuccess: () -> Unit,
    onLogin: () -> Unit,
    onBack: () -> Unit,
    viewModel: AuthViewModel = hiltViewModel()
) {
    val uiState by viewModel.uiState.collectAsState()

    if (uiState.isRegistered) {
        onRegisterSuccess()
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {},
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back")
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaizeGreenDark, navigationIconContentColor = TextOnGreen)
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
        ) {
            AuthScreenContainer(
                title = "Create account",
                subtitle = "Join thousands of smart maize farmers"
            ) {
                MaizeTextField(value = uiState.name, onValueChange = viewModel::onNameChange, label = "Full Name", placeholder = "John Kamau")
                Spacer(modifier = Modifier.height(16.dp))
                MaizeTextField(value = uiState.email, onValueChange = viewModel::onEmailChange, label = "Email", keyboardType = KeyboardType.Email)
                Spacer(modifier = Modifier.height(16.dp))
                MaizeTextField(value = uiState.phone, onValueChange = viewModel::onPhoneChange, label = "Phone Number", keyboardType = KeyboardType.Phone)
                Spacer(modifier = Modifier.height(16.dp))
                MaizeTextField(value = uiState.password, onValueChange = viewModel::onPasswordChange, label = "Password", isPassword = true)
                Spacer(modifier = Modifier.height(16.dp))
                MaizeTextField(
                    value = uiState.confirmPassword,
                    onValueChange = viewModel::onConfirmPasswordChange,
                    label = "Confirm Password",
                    isPassword = true,
                    imeAction = ImeAction.Done,
                    onImeAction = { viewModel.register() }
                )
                Spacer(modifier = Modifier.height(32.dp))
                PrimaryButton(text = "Create Account", onClick = viewModel::register, isLoading = uiState.isLoading)
                Spacer(modifier = Modifier.height(16.dp))
                TextButton(onClick = onLogin) {
                    Text("Already have an account? Sign in", color = MaizeGreenDark)
                }
            }
        }
    }
}

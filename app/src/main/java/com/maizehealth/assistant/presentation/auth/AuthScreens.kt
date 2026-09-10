package com.maizehealth.assistant.presentation.auth

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.MarkEmailRead
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.maizehealth.assistant.ui.components.AuthScreenContainer
import com.maizehealth.assistant.ui.components.MaizeTextField
import com.maizehealth.assistant.ui.components.PrimaryButton
import com.maizehealth.assistant.ui.theme.MaizeGreen
import com.maizehealth.assistant.ui.theme.MaizeGreenDark
import com.maizehealth.assistant.ui.theme.TextOnGreen
import androidx.hilt.navigation.compose.hiltViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ForgotPasswordScreen(onBack: () -> Unit) {
    var email by remember { mutableStateOf("") }
    var sent by remember { mutableStateOf(false) }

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
            modifier = Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            AuthScreenContainer(
                title = if (sent) "Check your email" else "Reset password",
                subtitle = if (sent) "We've sent a reset link to $email" else "Enter your email and we'll send a reset link"
            ) {
                if (!sent) {
                    MaizeTextField(value = email, onValueChange = { email = it }, label = "Email", placeholder = "farmer@example.com")
                    Spacer(modifier = Modifier.height(32.dp))
                    PrimaryButton(text = "Send Reset Link", onClick = { sent = true })
                } else {
                    Column(horizontalAlignment = Alignment.CenterHorizontally, modifier = Modifier.fillMaxWidth()) {
                        Icon(Icons.Default.MarkEmailRead, contentDescription = null, modifier = Modifier.size(80.dp), tint = MaizeGreen)
                        Spacer(modifier = Modifier.height(24.dp))
                        Text("Didn't receive it? Check spam or try again.", style = MaterialTheme.typography.bodyMedium, textAlign = TextAlign.Center, color = MaizeGreenDark)
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EmailVerificationScreen(onVerified: () -> Unit, onBack: () -> Unit) {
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
            modifier = Modifier.fillMaxSize().padding(padding).padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Spacer(modifier = Modifier.height(48.dp))
            Icon(Icons.Default.MarkEmailRead, contentDescription = null, modifier = Modifier.size(100.dp), tint = MaizeGreen)
            Spacer(modifier = Modifier.height(24.dp))
            Text("Verify your email", style = MaterialTheme.typography.headlineLarge, color = MaizeGreenDark)
            Spacer(modifier = Modifier.height(12.dp))
            Text(
                "We've sent a verification link to your email. Please verify to continue setting up your farm profile.",
                style = MaterialTheme.typography.bodyLarge,
                textAlign = TextAlign.Center,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            Spacer(modifier = Modifier.height(48.dp))
            PrimaryButton(text = "I've Verified My Email", onClick = onVerified)
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProfileSetupScreen(onComplete: () -> Unit, viewModel: AuthViewModel = hiltViewModel()) {
    val uiState by viewModel.uiState.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Farm Profile", color = TextOnGreen) },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaizeGreenDark, titleContentColor = TextOnGreen)
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(24.dp)
        ) {
            Text("Tell us about your farm", style = MaterialTheme.typography.headlineMedium, color = MaizeGreenDark)
            Text("This helps us personalize your experience", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.padding(top = 8.dp, bottom = 24.dp))

            MaizeTextField(value = uiState.county, onValueChange = viewModel::onCountyChange, label = "County", placeholder = "Nakuru")
            Spacer(modifier = Modifier.height(16.dp))
            MaizeTextField(value = uiState.farmSize, onValueChange = viewModel::onFarmSizeChange, label = "Farm Size", placeholder = "5 acres")
            Spacer(modifier = Modifier.height(16.dp))
            MaizeTextField(value = uiState.farmerType, onValueChange = viewModel::onFarmerTypeChange, label = "Type of Farmer", placeholder = "Smallholder")
            Spacer(modifier = Modifier.height(16.dp))
            MaizeTextField(value = uiState.language, onValueChange = viewModel::onLanguageChange, label = "Preferred Language", placeholder = "English")
            Spacer(modifier = Modifier.height(32.dp))
            PrimaryButton(text = "Complete Setup", onClick = onComplete)
        }
    }
}

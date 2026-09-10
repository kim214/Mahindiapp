package com.maizehealth.assistant.presentation.auth

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CameraAlt
import androidx.compose.material.icons.filled.Eco
import androidx.compose.material.icons.filled.Psychology
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.maizehealth.assistant.ui.components.GradientPrimaryButton
import com.maizehealth.assistant.ui.components.MaizeOutlinedButton
import com.maizehealth.assistant.ui.theme.MaizeGold
import com.maizehealth.assistant.ui.theme.MaizeGreen
import com.maizehealth.assistant.ui.theme.MaizeGreenDark
import com.maizehealth.assistant.ui.theme.MaizeGreenMuted
import com.maizehealth.assistant.ui.theme.TextOnGreen

@Composable
fun WelcomeScreen(
    onLogin: () -> Unit,
    onRegister: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(340.dp)
                .background(
                    Brush.verticalGradient(
                        colors = listOf(MaizeGreenDark, MaizeGreen, MaizeGreen.copy(alpha = 0.85f))
                    )
                ),
            contentAlignment = Alignment.Center
        ) {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Box(
                    modifier = Modifier
                        .size(100.dp)
                        .clip(CircleShape)
                        .background(MaizeGold.copy(alpha = 0.25f)),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(Icons.Default.Eco, contentDescription = null, modifier = Modifier.size(60.dp), tint = MaizeGold)
                }
                Spacer(modifier = Modifier.height(20.dp))
                Text(
                    "Maize Health",
                    style = MaterialTheme.typography.displayMedium,
                    color = TextOnGreen,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    "AI-Powered Crop Assistant",
                    style = MaterialTheme.typography.bodyLarge,
                    color = TextOnGreen.copy(alpha = 0.85f)
                )
            }
        }

        Column(
            modifier = Modifier.padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            Text(
                "Grow smarter with AI",
                style = MaterialTheme.typography.headlineMedium,
                fontWeight = FontWeight.Bold,
                color = MaizeGreenDark
            )
            Text(
                "Identify diseases, detect pests, and get expert recommendations — all from your phone.",
                style = MaterialTheme.typography.bodyLarge,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )

            Spacer(modifier = Modifier.height(8.dp))

            FeatureRow(Icons.Default.CameraAlt, "Instant Scan", "Point, shoot, and diagnose in seconds")
            FeatureRow(Icons.Default.Psychology, "AI Agronomist", "Chat with an expert trained on maize farming")
            FeatureRow(Icons.Default.Eco, "Field Monitoring", "Track health across all your fields")

            Spacer(modifier = Modifier.height(24.dp))

            GradientPrimaryButton(text = "Get Started", onClick = onRegister)
            MaizeOutlinedButton(text = "I already have an account", onClick = onLogin)
        }
    }
}

@Composable
private fun FeatureRow(icon: androidx.compose.ui.graphics.vector.ImageVector, title: String, desc: String) {
    androidx.compose.foundation.layout.Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.fillMaxWidth()
    ) {
        Box(
            modifier = Modifier
                .size(48.dp)
                .clip(CircleShape)
                .background(MaizeGreenMuted),
            contentAlignment = Alignment.Center
        ) {
            Icon(icon, contentDescription = title, tint = MaizeGreen, modifier = Modifier.size(24.dp))
        }
        Column(modifier = Modifier.padding(start = 16.dp)) {
            Text(title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
            Text(desc, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

package com.maizehealth.assistant.ui.components

import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Eco
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.maizehealth.assistant.domain.model.ScanStatus
import com.maizehealth.assistant.ui.theme.ChatBotBubbleBg
import com.maizehealth.assistant.ui.theme.ChatBotBubbleBorder
import com.maizehealth.assistant.ui.theme.DangerRed
import com.maizehealth.assistant.ui.theme.HealthyGreen
import com.maizehealth.assistant.ui.theme.MaizeGreen
import com.maizehealth.assistant.ui.theme.MaizeGreenDark
import com.maizehealth.assistant.ui.theme.MaizeGreenMuted
import com.maizehealth.assistant.ui.theme.TextMuted
import com.maizehealth.assistant.ui.theme.TextOnGreen
import com.maizehealth.assistant.ui.theme.TextPrimary
import com.maizehealth.assistant.ui.theme.TextSecondary
import com.maizehealth.assistant.ui.theme.WarningOrange

@Composable
fun ScanAnalysisLoader(
    currentStep: Int,
    steps: List<String>,
    forDarkBackground: Boolean = false
) {
    val activeText = if (forDarkBackground) TextOnGreen else MaizeGreenDark
    val doneText = if (forDarkBackground) TextOnGreen.copy(alpha = 0.65f) else TextSecondary
    val pendingText = if (forDarkBackground) TextOnGreen.copy(alpha = 0.35f) else TextMuted
    val pendingDot = if (forDarkBackground) TextOnGreen.copy(alpha = 0.25f) else DividerMuted

    Column(
        modifier = Modifier.fillMaxWidth(),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        val infiniteTransition = rememberInfiniteTransition(label = "scan")
        val rotation by infiniteTransition.animateFloat(
            initialValue = 0f,
            targetValue = 360f,
            animationSpec = infiniteRepeatable(tween(2000, easing = LinearEasing), RepeatMode.Restart),
            label = "rotation"
        )

        Box(
            modifier = Modifier
                .size(120.dp)
                .clip(CircleShape)
                .background(
                    Brush.radialGradient(
                        colors = listOf(
                            if (forDarkBackground) MaizeGreen.copy(alpha = 0.35f) else MaizeGreenMuted,
                            MaizeGreen.copy(alpha = 0.2f)
                        )
                    )
                ),
            contentAlignment = Alignment.Center
        ) {
            CircularProgressIndicator(
                modifier = Modifier.size(100.dp),
                color = if (forDarkBackground) MaizeGold else MaizeGreen,
                strokeWidth = 4.dp
            )
            Icon(
                Icons.Default.Eco,
                contentDescription = null,
                modifier = Modifier
                    .size(48.dp)
                    .rotate(rotation),
                tint = if (forDarkBackground) TextOnGreen else MaizeGreenDark
            )
        }

        Spacer(modifier = Modifier.height(32.dp))

        steps.forEachIndexed { index, step ->
            val isActive = index == currentStep
            val isDone = index < currentStep
            Row(
                modifier = Modifier
                    .fillMaxWidth(0.85f)
                    .padding(vertical = 6.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.Start
            ) {
                Box(
                    modifier = Modifier
                        .size(10.dp)
                        .clip(CircleShape)
                        .background(
                            when {
                                isDone -> HealthyGreen
                                isActive -> if (forDarkBackground) MaizeGold else MaizeGreen
                                else -> pendingDot
                            }
                        )
                )
                Spacer(modifier = Modifier.size(12.dp))
                Text(
                    step,
                    style = MaterialTheme.typography.bodyMedium,
                    color = when {
                        isActive -> activeText
                        isDone -> doneText
                        else -> pendingText
                    },
                    fontWeight = if (isActive) FontWeight.SemiBold else FontWeight.Normal
                )
            }
        }
    }
}

private val DividerMuted = Color(0xFFBDBDBD)

@Composable
fun AiMessageBubble(content: String, modifier: Modifier = Modifier) {
    Row(modifier = modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Start) {
        AiAvatar()
        Spacer(modifier = Modifier.size(10.dp))
        Box(
            modifier = Modifier
                .widthIn(max = 290.dp)
                .shadow(2.dp, RoundedCornerShape(4.dp, 20.dp, 20.dp, 20.dp), spotColor = MaizeGreen.copy(alpha = 0.08f))
                .clip(RoundedCornerShape(4.dp, 20.dp, 20.dp, 20.dp))
                .background(ChatBotBubbleBg)
                .border(1.dp, ChatBotBubbleBorder, RoundedCornerShape(4.dp, 20.dp, 20.dp, 20.dp))
                .padding(horizontal = 16.dp, vertical = 14.dp)
        ) {
            Text(
                content,
                style = MaterialTheme.typography.bodyMedium,
                color = TextPrimary,
                lineHeight = MaterialTheme.typography.bodyMedium.lineHeight
            )
        }
    }
}

@Composable
fun TypingIndicatorBubble(modifier: Modifier = Modifier) {
    Row(modifier = modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Start) {
        AiAvatar()
        Spacer(modifier = Modifier.size(10.dp))
        Box(
            modifier = Modifier
                .shadow(2.dp, RoundedCornerShape(4.dp, 20.dp, 20.dp, 20.dp))
                .clip(RoundedCornerShape(4.dp, 20.dp, 20.dp, 20.dp))
                .background(ChatBotBubbleBg)
                .border(1.dp, ChatBotBubbleBorder, RoundedCornerShape(4.dp, 20.dp, 20.dp, 20.dp))
                .padding(horizontal = 18.dp, vertical = 16.dp)
        ) {
            TypingDots()
        }
    }
}

@Composable
private fun AiAvatar() {
    Box(
        modifier = Modifier
            .size(38.dp)
            .shadow(4.dp, CircleShape, spotColor = MaizeGreen.copy(alpha = 0.2f))
            .clip(CircleShape)
            .background(Brush.linearGradient(listOf(MaizeGreen, MaizeGreenDark))),
        contentAlignment = Alignment.Center
    ) {
        Icon(Icons.Default.Eco, contentDescription = null, tint = TextOnGreen, modifier = Modifier.size(20.dp))
    }
}

@Composable
private fun TypingDots() {
    val infiniteTransition = rememberInfiniteTransition(label = "typing")
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
        repeat(3) { index ->
            val alpha by infiniteTransition.animateFloat(
                initialValue = 0.25f,
                targetValue = 1f,
                animationSpec = infiniteRepeatable(
                    animation = tween(600, delayMillis = index * 180, easing = LinearEasing),
                    repeatMode = RepeatMode.Reverse
                ),
                label = "dot$index"
            )
            Box(
                modifier = Modifier
                    .size(8.dp)
                    .clip(CircleShape)
                    .background(MaizeGreen.copy(alpha = alpha))
            )
        }
    }
}

@Composable
fun FarmerMessageBubble(content: String, modifier: Modifier = Modifier) {
    Row(
        modifier = modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.End
    ) {
        Box(
            modifier = Modifier
                .widthIn(max = 290.dp)
                .shadow(3.dp, RoundedCornerShape(20.dp, 4.dp, 20.dp, 20.dp), spotColor = MaizeGreen.copy(alpha = 0.15f))
                .clip(RoundedCornerShape(20.dp, 4.dp, 20.dp, 20.dp))
                .background(Brush.linearGradient(listOf(MaizeGreen, MaizeGreenDark)))
                .padding(horizontal = 16.dp, vertical = 14.dp)
        ) {
            Text(content, style = MaterialTheme.typography.bodyMedium, color = TextOnGreen)
        }
    }
}

@Composable
fun ScanHistoryItem(
    title: String,
    date: String,
    status: ScanStatus,
    fieldName: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    val (statusColor, statusLabel) = when (status) {
        ScanStatus.HEALTHY -> HealthyGreen to "Healthy"
        ScanStatus.DISEASE -> DangerRed to "Disease"
        ScanStatus.PEST -> WarningOrange to "Pest"
    }

    Row(
        modifier = modifier
            .fillMaxWidth()
            .shadow(4.dp, RoundedCornerShape(18.dp), spotColor = MaizeGreen.copy(alpha = 0.06f))
            .clip(RoundedCornerShape(18.dp))
            .clickable(onClick = onClick)
            .background(MaterialTheme.colorScheme.surface)
            .border(1.dp, ChatBotBubbleBorder, RoundedCornerShape(18.dp))
            .padding(16.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Box(
            modifier = Modifier
                .size(12.dp)
                .clip(CircleShape)
                .background(statusColor)
        )
        Spacer(modifier = Modifier.size(16.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold, color = TextPrimary)
            Text("$date · $fieldName", style = MaterialTheme.typography.bodySmall, color = TextMuted)
        }
        Box(
            modifier = Modifier
                .clip(RoundedCornerShape(8.dp))
                .background(statusColor.copy(alpha = 0.12f))
                .padding(horizontal = 10.dp, vertical = 4.dp)
        ) {
            Text(statusLabel, style = MaterialTheme.typography.labelSmall, color = statusColor, fontWeight = FontWeight.Medium)
        }
    }
}

@Composable
fun EmptyStateMessage(
    title: String,
    subtitle: String,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier.fillMaxWidth().padding(32.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Icon(Icons.Default.Eco, contentDescription = null, modifier = Modifier.size(64.dp), tint = MaizeGreen.copy(alpha = 0.4f))
        Spacer(modifier = Modifier.height(16.dp))
        Text(title, style = MaterialTheme.typography.titleLarge, textAlign = TextAlign.Center, color = TextPrimary)
        Spacer(modifier = Modifier.height(8.dp))
        Text(subtitle, style = MaterialTheme.typography.bodyMedium, color = TextMuted, textAlign = TextAlign.Center)
    }
}

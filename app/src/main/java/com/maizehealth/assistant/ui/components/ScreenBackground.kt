package com.maizehealth.assistant.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import com.maizehealth.assistant.ui.theme.AppBackgroundSoft
import com.maizehealth.assistant.ui.theme.MaizeGreenMuted

@Composable
fun MaizeScreenBackground(
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit
) {
    Box(
        modifier = modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(
                    colors = listOf(
                        MaizeGreenMuted.copy(alpha = 0.45f),
                        AppBackgroundSoft,
                        AppBackgroundSoft
                    )
                )
            )
    ) {
        content()
    }
}

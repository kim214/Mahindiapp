package com.maizehealth.assistant.ui.theme

import android.app.Activity
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.SideEffect
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat

private val LightColorScheme = lightColorScheme(
    primary = MaizeGreen,
    onPrimary = TextOnGreen,
    primaryContainer = MaizeGreenMuted,
    onPrimaryContainer = MaizeGreenDark,
    secondary = MaizeGold,
    onSecondary = TextPrimary,
    secondaryContainer = MaizeGoldLight,
    onSecondaryContainer = MaizeAmber,
    tertiary = MaizeGreenLight,
    background = SurfaceWhite,
    onBackground = TextPrimary,
    surface = SurfaceCard,
    onSurface = TextPrimary,
    surfaceVariant = MaizeGreenMuted,
    onSurfaceVariant = TextSecondary,
    error = DangerRed,
    outline = DividerLight
)

@Composable
fun MaizeHealthTheme(
    content: @Composable () -> Unit
) {
    val view = LocalView.current
    if (!view.isInEditMode) {
        SideEffect {
            val window = (view.context as Activity).window
            window.statusBarColor = MaizeGreenDark.toArgb()
            WindowCompat.getInsetsController(window, view).isAppearanceLightStatusBars = false
        }
    }

    MaterialTheme(
        colorScheme = LightColorScheme,
        typography = MaizeTypography,
        content = content
    )
}

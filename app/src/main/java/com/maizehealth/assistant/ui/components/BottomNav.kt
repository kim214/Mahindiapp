package com.maizehealth.assistant.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CameraAlt
import androidx.compose.material.icons.filled.History
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Insights
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.outlined.History
import androidx.compose.material.icons.outlined.Home
import androidx.compose.material.icons.outlined.Insights
import androidx.compose.material.icons.outlined.Person
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.FloatingActionButtonDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.dp
import com.maizehealth.assistant.ui.theme.MaizeGold
import com.maizehealth.assistant.ui.theme.MaizeGreen
import com.maizehealth.assistant.ui.theme.MaizeGreenDark
import com.maizehealth.assistant.ui.theme.MaizeGreenMuted
import com.maizehealth.assistant.ui.theme.NavInactive
import com.maizehealth.assistant.ui.theme.TextOnGreen

enum class BottomNavItem(
    val route: String,
    val label: String,
    val selectedIcon: ImageVector,
    val unselectedIcon: ImageVector
) {
    HOME("home", "Home", Icons.Filled.Home, Icons.Outlined.Home),
    SCAN("scan", "Scan", Icons.Filled.CameraAlt, Icons.Filled.CameraAlt),
    HISTORY("history", "History", Icons.Filled.History, Icons.Outlined.History),
    INSIGHTS("insights", "Insights", Icons.Filled.Insights, Icons.Outlined.Insights),
    PROFILE("profile", "Profile", Icons.Filled.Person, Icons.Outlined.Person)
}

@Composable
fun MaizeBottomBar(
    currentRoute: String,
    onNavigate: (String) -> Unit
) {
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 14.dp, vertical = 10.dp)
    ) {
        Surface(
            modifier = Modifier
                .fillMaxWidth()
                .align(Alignment.BottomCenter)
                .shadow(16.dp, RoundedCornerShape(28.dp), spotColor = MaizeGreen.copy(alpha = 0.18f)),
            shape = RoundedCornerShape(28.dp),
            color = MaterialTheme.colorScheme.surface,
            tonalElevation = 2.dp
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 6.dp, vertical = 10.dp)
                    .height(62.dp),
                horizontalArrangement = Arrangement.SpaceEvenly,
                verticalAlignment = Alignment.CenterVertically
            ) {
                SideNavItem(BottomNavItem.HOME, currentRoute, onNavigate)
                SideNavItem(BottomNavItem.HISTORY, currentRoute, onNavigate)
                Spacer(modifier = Modifier.width(68.dp))
                SideNavItem(BottomNavItem.INSIGHTS, currentRoute, onNavigate)
                SideNavItem(BottomNavItem.PROFILE, currentRoute, onNavigate)
            }
        }

        val scanSelected = currentRoute == BottomNavItem.SCAN.route
        FloatingActionButton(
            onClick = { onNavigate(BottomNavItem.SCAN.route) },
            modifier = Modifier
                .align(Alignment.TopCenter)
                .offset(y = (-22).dp)
                .size(68.dp)
                .shadow(12.dp, CircleShape, spotColor = MaizeGold.copy(alpha = 0.45f)),
            shape = CircleShape,
            containerColor = Color.Transparent,
            elevation = FloatingActionButtonDefaults.elevation(defaultElevation = 0.dp)
        ) {
            Box(
                modifier = Modifier
                    .size(68.dp)
                    .clip(CircleShape)
                    .background(
                        if (scanSelected) {
                            Brush.linearGradient(listOf(MaizeGreenDark, MaizeGreen))
                        } else {
                            Brush.linearGradient(listOf(MaizeGold, Color(0xFFFFB300)))
                        }
                    ),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    Icons.Default.CameraAlt,
                    contentDescription = "Scan",
                    tint = TextOnGreen,
                    modifier = Modifier.size(30.dp)
                )
            }
        }

        Text(
            "Scan",
            style = MaterialTheme.typography.labelSmall,
            color = if (scanSelected) MaizeGreen else NavInactive,
            modifier = Modifier
                .align(Alignment.BottomCenter)
                .offset(y = (-6).dp)
        )
    }
}

@Composable
private fun SideNavItem(
    item: BottomNavItem,
    currentRoute: String,
    onNavigate: (String) -> Unit
) {
    val selected = currentRoute == item.route
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier
            .clip(RoundedCornerShape(16.dp))
            .clickable(
                interactionSource = remember { MutableInteractionSource() },
                indication = ripple(bounded = true, radius = 24.dp),
                onClick = { onNavigate(item.route) }
            )
            .padding(horizontal = 12.dp, vertical = 6.dp)
    ) {
        Box(
            modifier = Modifier
                .size(if (selected) 40.dp else 36.dp)
                .clip(RoundedCornerShape(14.dp))
                .background(if (selected) MaizeGreenMuted else Color.Transparent),
            contentAlignment = Alignment.Center
        ) {
            Icon(
                if (selected) item.selectedIcon else item.unselectedIcon,
                contentDescription = item.label,
                tint = if (selected) MaizeGreen else NavInactive,
                modifier = Modifier.size(22.dp)
            )
        }
        Spacer(modifier = Modifier.height(2.dp))
        Text(
            item.label,
            style = MaterialTheme.typography.labelSmall,
            color = if (selected) MaizeGreen else NavInactive
        )
    }
}

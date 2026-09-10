package com.maizehealth.assistant.presentation.home



import androidx.compose.foundation.background

import androidx.compose.foundation.clickable

import androidx.compose.foundation.layout.Arrangement

import androidx.compose.foundation.layout.Box

import androidx.compose.foundation.layout.Column

import androidx.compose.foundation.layout.PaddingValues

import androidx.compose.foundation.layout.Row

import androidx.compose.foundation.layout.Spacer

import androidx.compose.foundation.layout.fillMaxSize

import androidx.compose.foundation.layout.fillMaxWidth

import androidx.compose.foundation.layout.height

import androidx.compose.foundation.layout.padding

import androidx.compose.foundation.layout.size

import androidx.compose.foundation.lazy.LazyRow

import androidx.compose.foundation.rememberScrollState

import androidx.compose.foundation.shape.RoundedCornerShape

import androidx.compose.foundation.verticalScroll

import androidx.compose.material.icons.Icons

import androidx.compose.material.icons.filled.Agriculture

import androidx.compose.material.icons.filled.Analytics

import androidx.compose.material.icons.filled.Notifications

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

import androidx.compose.ui.Alignment

import androidx.compose.ui.Modifier

import androidx.compose.ui.draw.clip

import androidx.compose.ui.graphics.Brush

import androidx.compose.ui.text.font.FontWeight

import androidx.compose.ui.unit.dp

import androidx.hilt.navigation.compose.hiltViewModel

import com.maizehealth.assistant.ui.components.EmptyStateMessage

import com.maizehealth.assistant.ui.components.FarmStatusCard

import com.maizehealth.assistant.ui.components.MahindaiPromoCard

import com.maizehealth.assistant.ui.components.QuickActionCard

import com.maizehealth.assistant.ui.components.ScanHeroCard

import com.maizehealth.assistant.ui.components.ScanHistoryItem

import com.maizehealth.assistant.ui.components.WeatherCard

import com.maizehealth.assistant.ui.theme.MaizeGold

import com.maizehealth.assistant.ui.theme.MaizeGreenDark

import com.maizehealth.assistant.ui.theme.MaizeGreenMuted

import com.maizehealth.assistant.ui.theme.TextOnGreen

import java.util.Calendar



@OptIn(ExperimentalMaterial3Api::class)

@Composable

fun HomeScreen(

    onScan: () -> Unit,

    onAiAssistant: () -> Unit,

    onFields: () -> Unit,

    onHistory: () -> Unit,

    viewModel: HomeViewModel = hiltViewModel()

) {

    val uiState by viewModel.uiState.collectAsState()

    val greeting = when (Calendar.getInstance().get(Calendar.HOUR_OF_DAY)) {

        in 0..11 -> "Good Morning"

        in 12..16 -> "Good Afternoon"

        else -> "Good Evening"

    }



    Scaffold(

        topBar = {

            TopAppBar(

                title = {

                    Column {

                        Text(greeting, style = MaterialTheme.typography.labelMedium, color = TextOnGreen.copy(alpha = 0.85f))

                        Text(uiState.userName, style = MaterialTheme.typography.titleLarge, color = TextOnGreen, fontWeight = FontWeight.Bold)

                    }

                },

                actions = {

                    IconButton(onClick = {}) {

                        Icon(Icons.Default.Notifications, contentDescription = "Notifications", tint = TextOnGreen)

                    }

                },

                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaizeGreenDark)

            )

        },

        containerColor = MaterialTheme.colorScheme.background

    ) { padding ->

        Column(

            modifier = Modifier

                .fillMaxSize()

                .padding(padding)

                .verticalScroll(rememberScrollState())

        ) {

            Box(

                modifier = Modifier

                    .fillMaxWidth()

                    .height(120.dp)

                    .background(

                        Brush.verticalGradient(

                            colors = listOf(MaizeGreenDark, MaizeGreenDark.copy(alpha = 0.85f), MaizeGreenMuted.copy(alpha = 0.4f))

                        )

                    )

            ) {

                Column(

                    modifier = Modifier

                        .align(Alignment.BottomStart)

                        .padding(horizontal = 20.dp, vertical = 16.dp)

                ) {

                    Text(

                        "Maize Health AI",

                        style = MaterialTheme.typography.labelLarge,

                        color = TextOnGreen.copy(alpha = 0.75f),

                        fontWeight = FontWeight.Medium

                    )

                    Text(

                        "Protect your crop with smart scans",

                        style = MaterialTheme.typography.headlineSmall,

                        color = TextOnGreen,

                        fontWeight = FontWeight.Bold

                    )

                }

            }



            Column(

                modifier = Modifier

                    .fillMaxWidth()

                    .clip(RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp))

                    .background(MaterialTheme.colorScheme.background)

                    .padding(horizontal = 20.dp)

            ) {

                Spacer(modifier = Modifier.height(20.dp))



                ScanHeroCard(onClick = onScan)



                Spacer(modifier = Modifier.height(16.dp))



                MahindaiPromoCard(onClick = onAiAssistant)



                Spacer(modifier = Modifier.height(20.dp))



                FarmStatusCard(

                    healthyPlants = uiState.farmStatus.healthyPlantsPercent,

                    diseases = uiState.farmStatus.diseaseAlerts,

                    pests = uiState.farmStatus.pestAlerts,

                    riskLevel = uiState.farmStatus.riskLevel

                )



                Spacer(modifier = Modifier.height(16.dp))



                WeatherCard(weather = uiState.farmStatus.weather)



                Spacer(modifier = Modifier.height(24.dp))



                Text(

                    "Quick Actions",

                    style = MaterialTheme.typography.titleMedium,

                    fontWeight = FontWeight.Bold,

                    color = MaizeGreenDark

                )

                Spacer(modifier = Modifier.height(12.dp))



                LazyRow(

                    horizontalArrangement = Arrangement.spacedBy(12.dp),

                    contentPadding = PaddingValues(end = 4.dp)

                ) {

                    item {

                        QuickActionCard(

                            "My Fields",

                            "Manage plots",

                            Icons.Default.Agriculture,

                            onFields,

                            Modifier.size(width = 148.dp, height = 128.dp)

                        )

                    }

                    item {

                        QuickActionCard(

                            "Reports",

                            "View history",

                            Icons.Default.Analytics,

                            onHistory,

                            Modifier.size(width = 148.dp, height = 128.dp),

                            MaizeGold

                        )

                    }

                }



                Spacer(modifier = Modifier.height(24.dp))



                Row(

                    modifier = Modifier.fillMaxWidth(),

                    horizontalArrangement = Arrangement.SpaceBetween,

                    verticalAlignment = Alignment.CenterVertically

                ) {

                    Text(

                        "Recent Scans",

                        style = MaterialTheme.typography.titleMedium,

                        fontWeight = FontWeight.Bold,

                        color = MaizeGreenDark

                    )

                    Text(

                        "See all",

                        style = MaterialTheme.typography.labelLarge,

                        color = MaizeGreenDark,

                        fontWeight = FontWeight.SemiBold,

                        modifier = Modifier

                            .clip(RoundedCornerShape(8.dp))

                            .clickable { onHistory() }

                            .padding(horizontal = 8.dp, vertical = 4.dp)

                    )

                }



                Spacer(modifier = Modifier.height(12.dp))



                if (uiState.recentScans.isEmpty()) {

                    EmptyStateMessage(

                        title = "No scans yet",

                        subtitle = "Tap Scan to diagnose your first maize leaf",

                        modifier = Modifier.padding(vertical = 8.dp)

                    )

                } else {

                    uiState.recentScans.take(3).forEach { scan ->

                        ScanHistoryItem(

                            title = scan.title,

                            date = scan.date,

                            status = scan.status,

                            fieldName = scan.fieldName,

                            onClick = onHistory,

                            modifier = Modifier.padding(bottom = 10.dp)

                        )

                    }

                }



                Spacer(modifier = Modifier.height(16.dp))

            }

        }

    }

}



package com.maizehealth.assistant.presentation.insights

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import com.maizehealth.assistant.domain.model.TrendPoint
import com.maizehealth.assistant.ui.theme.DangerRed
import com.maizehealth.assistant.ui.theme.HealthyGreen
import com.maizehealth.assistant.ui.theme.MaizeGold
import com.maizehealth.assistant.ui.theme.MaizeGreen
import com.maizehealth.assistant.ui.theme.MaizeGreenDark
import com.maizehealth.assistant.ui.theme.MaizeGreenMuted
import com.maizehealth.assistant.ui.theme.TextMuted
import com.maizehealth.assistant.ui.theme.TextOnGreen
import com.maizehealth.assistant.ui.theme.WarningOrange

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun InsightsScreen(viewModel: InsightsViewModel = hiltViewModel()) {
    val uiState by viewModel.uiState.collectAsState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Insights & Reports", color = TextOnGreen, fontWeight = FontWeight.Bold) },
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
                .padding(20.dp)
        ) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(20.dp),
                colors = CardDefaults.cardColors(containerColor = MaizeGreenMuted)
            ) {
                Column(modifier = Modifier.padding(20.dp)) {
                    Text("Estimated Yield", style = MaterialTheme.typography.labelLarge, color = MaizeGreenDark)
                    Text(
                        uiState.insights.estimatedYield,
                        style = MaterialTheme.typography.displayMedium,
                        fontWeight = FontWeight.Bold,
                        color = MaizeGreen
                    )
                }
            }

            Spacer(modifier = Modifier.height(20.dp))

            Text("Trends", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold, color = MaizeGreenDark)
            Spacer(modifier = Modifier.height(12.dp))

            TrendChart("Healthy Plants", uiState.insights.healthyTrend, HealthyGreen)
            Spacer(modifier = Modifier.height(16.dp))
            TrendChart("Disease Incidents", uiState.insights.diseaseTrend, DangerRed)
            Spacer(modifier = Modifier.height(16.dp))
            TrendChart("Pest Incidents", uiState.insights.pestTrend, WarningOrange)

            Spacer(modifier = Modifier.height(24.dp))

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(20.dp),
                elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
            ) {
                Column(modifier = Modifier.padding(20.dp)) {
                    Text("Monthly Report", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(uiState.insights.monthlyReport, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }

            Spacer(modifier = Modifier.height(24.dp))
        }
    }
}

@Composable
private fun TrendChart(title: String, data: List<TrendPoint>, color: Color) {
    val maxValue = data.maxOfOrNull { it.value } ?: 1f

    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(16.dp),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(title, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.SemiBold, color = MaizeGreenDark)
            Spacer(modifier = Modifier.height(16.dp))
            Row(
                modifier = Modifier.fillMaxWidth().height(120.dp),
                horizontalArrangement = Arrangement.SpaceEvenly,
                verticalAlignment = Alignment.Bottom
            ) {
                data.forEach { point ->
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Box(
                            modifier = Modifier
                                .clip(RoundedCornerShape(topStart = 6.dp, topEnd = 6.dp))
                                .background(color.copy(alpha = 0.8f))
                                .fillMaxWidth(0.08f)
                                .height((point.value / maxValue * 80).dp.coerceAtLeast(4.dp))
                        )
                        Spacer(modifier = Modifier.height(4.dp))
                        Text(point.label, style = MaterialTheme.typography.labelSmall, color = TextMuted)
                    }
                }
            }
        }
    }
}

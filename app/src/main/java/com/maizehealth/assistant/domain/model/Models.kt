package com.maizehealth.assistant.domain.model

data class User(
    val id: String = "",
    val name: String = "",
    val email: String = "",
    val phone: String = "",
    val county: String = "",
    val language: String = "English",
    val farmSize: String = "",
    val farmerType: String = ""
)

data class FarmStatus(
    val healthyPlantsPercent: Int = 0,
    val diseaseAlerts: Int = 0,
    val pestAlerts: Int = 0,
    val riskLevel: RiskLevel = RiskLevel.LOW,
    val weather: WeatherInfo = WeatherInfo()
)

enum class RiskLevel(val label: String) {
    LOW("Low"),
    MEDIUM("Medium"),
    HIGH("High")
}

data class WeatherInfo(
    val temperature: String = "--",
    val condition: String = "--",
    val humidity: String = "--",
    val icon: String = "sunny"
)

data class ScanResult(
    val id: String = "",
    val diseaseName: String = "",
    val confidence: Float = 0f,
    val severity: Severity = Severity.MILD,
    val affectedArea: String = "",
    val riskLevel: RiskLevel = RiskLevel.LOW,
    val imageUrl: String = "",
    val overview: String = "",
    val symptoms: List<String> = emptyList(),
    val causes: List<String> = emptyList(),
    val treatment: List<String> = emptyList(),
    val prevention: List<String> = emptyList(),
    val aiAdvice: String = "",
    val scannedAt: String = "",
    val fieldName: String = ""
)

enum class Severity(val label: String) {
    MILD("Mild"),
    MODERATE("Moderate"),
    SEVERE("Severe")
}

data class ScanHistoryItem(
    val id: String,
    val title: String,
    val date: String,
    val status: ScanStatus,
    val confidence: Float = 0f,
    val fieldName: String = ""
)

enum class ScanStatus {
    HEALTHY, DISEASE, PEST
}

data class FarmField(
    val id: String = "",
    val name: String = "",
    val acres: String = "",
    val gps: String = "",
    val plantingDate: String = "",
    val variety: String = "",
    val growthStage: String = "",
    val healthPercent: Int = 0
)

data class ChatMessage(
    val id: String = "",
    val content: String = "",
    val isFromUser: Boolean = false,
    val timestamp: String = "",
    val hasImage: Boolean = false
)

data class InsightData(
    val diseaseTrend: List<TrendPoint> = emptyList(),
    val pestTrend: List<TrendPoint> = emptyList(),
    val healthyTrend: List<TrendPoint> = emptyList(),
    val estimatedYield: String = "--",
    val monthlyReport: String = ""
)

data class TrendPoint(
    val label: String,
    val value: Float
)
